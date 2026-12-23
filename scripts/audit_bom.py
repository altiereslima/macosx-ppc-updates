"""Fase 3 — Auditoria de sobreposição entre pacotes pelos BOM.

Para cada par de pacotes locais da mesma geração (Sistema / Security Update /
Runtime), na ordem em que aparecem no catálogo (cronológica), compara os
caminhos de arquivos (type=file) listados nos BOM:

  * A ⊆ B  -> B traz todos os arquivos de A: indício de que B é cumulativo
             sobre A (A vira candidato a PULAR — SUBSTITUÍDO / PULAR — COMBO);
  * interseção parcial -> pacotes sobrepostos mas independentes;
  * checksums diferentes nos arquivos comuns indicam versões distintas do arquivo.

Nada é alterado nos catálogos: o relatório só SUGERE decisões, que devem ser
revisadas e aplicadas à mão (regra "evidência real acima de suposição").

Saídas: inventory/bom_overlap.csv e inventory/bom_audit.md
Uso:    python -I scripts/audit_bom.py [--versao 10.3]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from maclib import bom as bomlib  # noqa: E402
from maclib.common import (CROSSCHECK_JSON, INVENTORY, INVENTORY_JSON, ROOT,  # noqa: E402
                           load_all_catalogs, load_json)

CATS = ("Sistema", "Security Update", "Runtime")


def file_map(item: dict) -> dict[str, str]:
    """{caminho: checksum} de todos os BOM de um item do inventário."""
    files: dict[str, str] = {}
    for pkg in item.get("pacotes", []):
        for b in pkg.get("bom", []):
            if "tsv" not in b:
                continue
            for row in bomlib.read_tsv(ROOT / b["tsv"]):
                if row.get("type") == "file":
                    path = row["path"].removeprefix("./")
                    files[path] = row.get("checksum", "")
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--versao", help="limitar a uma geração, ex.: 10.3")
    args = ap.parse_args()

    inv = {i["sha256"]: i for i in load_json(INVENTORY_JSON, {"itens": []})["itens"]}
    sha_to_id = load_json(CROSSCHECK_JSON, {}).get("mapa_sha_id", {})
    id_to_sha = {v: k for k, v in sha_to_id.items()}
    catalogs = load_all_catalogs()

    rows, md = [], ["# Auditoria de sobreposição (BOM)", ""]
    for ver, data in catalogs.items():
        if args.versao and ver != args.versao:
            continue
        pkgs = []
        for p in data["pacotes"]:
            if p["categoria"] not in CATS or p["decisao"] == "EXCLUIR — SERVER":
                continue
            sha = p.get("sha256") or id_to_sha.get(p["id"])
            if sha and sha in inv:
                fm = file_map(inv[sha])
                if fm:
                    pkgs.append((p, fm))
        if len(pkgs) < 2:
            if pkgs or data["pacotes"]:
                md += [f"## {ver}", "", f"Pacotes locais com BOM: {len(pkgs)} — "
                       "é preciso pelo menos 2 para comparar.", ""]
            continue
        md += [f"## {data['meta'].get('os_version', ver)}", "",
               "| A (anterior) | B (posterior) | arq. A | arq. B | comuns | só em A | checksum ≠ | leitura |",
               "|---|---|---|---|---|---|---|---|"]
        for i, (pa, fa) in enumerate(pkgs):
            for pb, fb in pkgs[i + 1:]:
                common = fa.keys() & fb.keys()
                if not common:
                    continue
                only_a = fa.keys() - fb.keys()
                diff = sum(1 for k in common if fa[k] and fb[k] and fa[k] != fb[k])
                if not only_a:
                    leitura = (f"B contém todos os arquivos de A → {pa['id']} candidato a "
                               f"PULAR (substituido_por: {pb['id']})")
                elif not (fb.keys() - fa.keys()):
                    leitura = "A contém todos os arquivos de B (B é subconjunto — conferir ordem)"
                else:
                    leitura = "sobreposição parcial — tratar como independentes"
                rows.append({"versao": ver, "a": pa["id"], "b": pb["id"], "arquivos_a": len(fa),
                             "arquivos_b": len(fb), "comuns": len(common), "so_em_a": len(only_a),
                             "checksum_diferente": diff, "leitura": leitura,
                             "exemplos_so_em_a": " | ".join(sorted(only_a)[:10])})
                md.append(f"| {pa['id']} | {pb['id']} | {len(fa)} | {len(fb)} | {len(common)} | "
                          f"{len(only_a)} | {diff} | {leitura} |")
        md.append("")

    with (INVENTORY / "bom_overlap.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["versao", "a", "b", "arquivos_a", "arquivos_b", "comuns", "so_em_a",
                  "checksum_diferente", "leitura", "exemplos_so_em_a"]
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    md += ["---", "Leitura por caminho de arquivo: A ⊆ B é indício forte, não prova, de "
           "cumulatividade. Confirme no APPLE-SA/KB antes de mudar a coluna `decisao`."]
    (INVENTORY / "bom_audit.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{len(rows)} par(es) com sobreposição -> inventory/bom_overlap.csv, inventory/bom_audit.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
