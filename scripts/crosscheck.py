"""Fase 2 — Cruza os catálogos (catalog/*.yaml) com o inventário local.

  * casa cada pacote do catálogo com um arquivo local por sha256 (se já registrado)
    ou pelo nome exato de `arquivo_esperado` (sem diferenciar maiúsculas);
  * com --write: preenche arquivo_local/sha256 e promove status_auditoria para
    CONFIRMADO_ARQUIVO; arquivos locais com indícios de Server que não estão no
    catálogo entram como `EXCLUIR — SERVER` (quando a geração é identificável);
  * lista exatamente o que falta baixar (INSTALAR/CONDICIONAL sem arquivo local).

Saídas: inventory/crosscheck.json e inventory/faltantes.txt

Uso: python -I scripts/crosscheck.py [--write]
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from maclib.common import (CODENAME_SUFFIX, CROSSCHECK_JSON, INVENTORY, INVENTORY_JSON,  # noqa: E402
                           ROOT, VERSOES, load_all_catalogs, load_json, save_json, save_yaml)


def guess_version(item: dict) -> str | None:
    """Tenta deduzir a geração (10.x) de um arquivo local, sem supor demais."""
    name = item["arquivo"].lower()
    m = re.search(r"10\.([0-5])(?:\.\d+)?", name)
    if m:
        return f"10.{m.group(1)}"
    for suf, ver in CODENAME_SUFFIX.items():
        if re.search(rf"{suf}(?:\.|_|\b|$)", name):
            return ver
    cited = {v[:4] for p in item.get("pacotes", []) for v in p.get("versoes_citadas", [])}
    if len(cited) == 1:
        return cited.pop()
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--write", action="store_true", help="grava as atualizações nos YAML")
    args = ap.parse_args()

    inv = load_json(INVENTORY_JSON, {"itens": []})["itens"]
    catalogs = load_all_catalogs()
    by_sha = {i["sha256"]: i for i in inv}
    by_name: dict[str, list[dict]] = {}
    for i in inv:
        by_name.setdefault(i["arquivo"].lower(), []).append(i)

    matched_sha: dict[str, str] = {}
    report = {"gerado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "casados": [], "divergencias": [], "nao_catalogados": [],
              "server_adicionados": [], "faltantes": []}
    changed = set()

    for ver, data in catalogs.items():
        for p in data["pacotes"]:
            item = None
            if p.get("sha256") and p["sha256"] in by_sha:
                item = by_sha[p["sha256"]]
            elif p.get("arquivo_esperado"):
                cands = by_name.get(p["arquivo_esperado"].lower(), [])
                if len(cands) > 1:
                    report["divergencias"].append({
                        "id": p["id"], "problema": "mais de um arquivo local com o mesmo nome",
                        "arquivos": [c["arquivo_local"] for c in cands]})
                item = cands[0] if cands else None
            if p.get("sha256") and p["sha256"] not in by_sha and p.get("arquivo_local"):
                report["divergencias"].append({
                    "id": p["id"], "problema": "sha256 do catálogo não encontrado no inventário",
                    "arquivo_local": p["arquivo_local"]})
            if item is None:
                if p["decisao"] in ("INSTALAR", "CONDICIONAL") and not p.get("arquivo_local"):
                    report["faltantes"].append({
                        "versao": ver, "id": p["id"], "decisao": p["decisao"],
                        "nome_oficial": p["nome_oficial"],
                        "arquivo_esperado": p.get("arquivo_esperado"),
                        "fonte_url": p.get("fonte_url"), "link_status": p.get("link_status")})
                continue
            matched_sha[item["sha256"]] = p["id"]
            report["casados"].append({"id": p["id"], "arquivo_local": item["arquivo_local"],
                                      "sha256": item["sha256"]})
            if p.get("sha256") and p["sha256"] != item["sha256"]:
                report["divergencias"].append({
                    "id": p["id"], "problema": "sha256 diferente do registrado",
                    "catalogo": p["sha256"], "local": item["sha256"]})
                continue
            if item["server_indicios"] and p["decisao"] != "EXCLUIR — SERVER":
                report["divergencias"].append({
                    "id": p["id"], "problema": "arquivo local tem indícios de Server",
                    "indicios": item["server_indicios"]})
            new = {"arquivo_local": item["arquivo_local"], "sha256": item["sha256"]}
            if p["status_auditoria"] in ("PENDENTE", "CONFIRMADO_DOC"):
                new["status_auditoria"] = "CONFIRMADO_ARQUIVO"
            if any(p.get(k) != v for k, v in new.items()):
                p.update(new)
                changed.add(ver)

    for item in inv:
        if item["sha256"] in matched_sha:
            continue
        ver = guess_version(item)
        if item["server_indicios"]:
            rec = {"arquivo_local": item["arquivo_local"], "versao_deduzida": ver,
                   "indicios": item["server_indicios"]}
            if ver and args.write:
                data = catalogs[ver]
                pid = f"{ver}-server-{item['sha256'][:8]}"
                if not any(p["id"] == pid for p in data["pacotes"]):
                    data["pacotes"].append({
                        "id": pid, "os_version": data["meta"].get("os_version"),
                        "categoria": "Sistema", "nome_oficial": item["arquivo"],
                        "arquivo_esperado": item["arquivo"],
                        "arquivo_local": item["arquivo_local"], "sha256": item["sha256"],
                        "build_ou_versao": None, "pre_requisitos": [], "substituido_por": None,
                        "decisao": "EXCLUIR — SERVER", "ordem_rota_limpa": None,
                        "fonte_url": None, "link_status": None, "link_verificado_em": None,
                        "status_auditoria": "CONFIRMADO_ARQUIVO",
                        "notas": "Adicionado por crosscheck.py: " + "; ".join(item["server_indicios"][:3]),
                    })
                    changed.add(ver)
                    matched_sha[item["sha256"]] = pid
            report["server_adicionados"].append(rec)
        else:
            report["nao_catalogados"].append({"arquivo_local": item["arquivo_local"],
                                              "sha256": item["sha256"], "versao_deduzida": ver})

    report["mapa_sha_id"] = matched_sha
    save_json(CROSSCHECK_JSON, report)

    lines = ["# Faltantes (INSTALAR/CONDICIONAL sem arquivo local)",
             f"# gerado em {report['gerado_em']}", ""]
    for ver, codename in VERSOES:
        rows = [f for f in report["faltantes"] if f["versao"] == ver]
        if not rows:
            continue
        lines.append(f"## {ver} {codename} — {len(rows)} faltante(s)")
        for f in rows:
            url = f["fonte_url"] if f.get("link_status") in ("OK_200", "ARQUIVO_PRESERVACAO") \
                else "PENDENTE_BUSCA"
            lines.append(f"- [{f['decisao']}] {f['id']}: {f['nome_oficial']}"
                         f" | arquivo: {f['arquivo_esperado'] or '(nome a confirmar)'} | link: {url}")
        lines.append("")
    (INVENTORY / "faltantes.txt").write_text("\n".join(lines), encoding="utf-8")

    if args.write:
        for ver in sorted(changed):
            save_yaml(catalogs[ver]["_path"], catalogs[ver])
            print(f"gravado: {catalogs[ver]['_path'].relative_to(ROOT)}")

    print(f"casados: {len(report['casados'])} | faltantes: {len(report['faltantes'])} | "
          f"não catalogados: {len(report['nao_catalogados'])} | "
          f"server: {len(report['server_adicionados'])} | divergências: {len(report['divergencias'])}")
    for d in report["divergencias"]:
        print("  DIVERGÊNCIA:", d)
    for n in report["nao_catalogados"]:
        print("  não catalogado:", n["arquivo_local"], "(versão deduzida:", n["versao_deduzida"], ")")
    if not args.write and changed:
        print(f"(simulação) {len(changed)} catálogo(s) seriam atualizados; use --write")
    print(f"lista de faltantes -> {(INVENTORY / 'faltantes.txt').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
