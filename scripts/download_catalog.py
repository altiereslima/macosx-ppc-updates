#!/usr/bin/env python3
"""Baixa automaticamente os instaladores com URL direta válida a partir dos
catálogos YAML em E:\\MAC\\catalog\\ para E:\\MAC\\raw_downloads\\<versao>\\.

Características:
- Suporta download direto HTTP/HTTPS com retomada (.part) e barra de progresso.
- Recusa páginas HTML (text/html) para nunca salvar lixo como .dmg/.iso.
- Pula arquivos já presentes em raw_downloads/.
- Valida SHA-256 quando preenchido no YAML.
- Compatível tanto com YAML em formato lista quanto {meta, pacotes}.

Uso:
  python scripts/download_catalog.py --versao 10.3
  python scripts/download_catalog.py --versao 10.3 --decisao INSTALAR
  python scripts/download_catalog.py --versao 10.3 --dry-run
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOG_DIR = ROOT / "catalog"
RAW_DIR = ROOT / "raw_downloads"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MacOSX-PPC-Catalog/1.0"}

# Páginas conhecidas que exigem clique humano no navegador (não são links diretos)
NON_DIRECT_PATTERNS = (
    r"^https?://(www\.)?macintoshrepository\.org/\d+-",
    r"^https?://archive\.org/details/",
    r"^https?://support\.apple\.com/(kb/|[a-z]{2}-[a-z]{2}/)",
    r"^https?://muchsoft\.com/",
    r"^https?://savagetaylor\.com/",
)


def is_direct_download_url(url: str | None) -> bool:
    if not url or not str(url).startswith(("http://", "https://")):
        return False
    for pat in NON_DIRECT_PATTERNS:
        if re.search(pat, url, re.IGNORECASE):
            return False
    return True


def load_catalog_items(path: Path) -> list[dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("pacotes") or []
    return []


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dest: Path) -> tuple[bool, str]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")
    existing = part.stat().st_size if part.exists() else 0

    headers = dict(UA)
    if existing > 0:
        headers["Range"] = f"bytes={existing}-"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if "text/html" in ctype:
                return False, f"recusado (Content-Type={ctype}, página HTML e não arquivo binário)"

            status = getattr(resp, "status", 200)
            mode = "ab" if (existing > 0 and status == 206) else "wb"
            downloaded = existing if mode == "ab" else 0
            clen = resp.headers.get("Content-Length")
            total = (int(clen) + downloaded) if (clen and clen.isdigit()) else None

            with part.open(mode) as out:
                while True:
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
                    downloaded += len(chunk)
                    if total:
                        pct = downloaded * 100.0 / total
                        print(
                            f"\r  -> {downloaded / 1_048_576:6.1f} / {total / 1_048_576:6.1f} MiB ({pct:5.1f}%)",
                            end="",
                            flush=True,
                        )
                    else:
                        print(f"\r  -> {downloaded / 1_048_576:6.1f} MiB", end="", flush=True)
            print()
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code} {e.reason}"
    except Exception as e:
        return False, f"erro de rede: {e}"

    part.replace(dest)
    return True, f"OK ({dest.stat().st_size:,} bytes)"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--versao", help="Filtrar por geração (ex.: 10.3)")
    ap.add_argument(
        "--decisao",
        nargs="+",
        default=["INSTALAR", "CONDICIONAL"],
        help="Decisões a baixar (padrão: INSTALAR CONDICIONAL)",
    )
    ap.add_argument("--dry-run", action="store_true", help="Apenas listar o que seria baixado")
    args = ap.parse_args()

    wanted_decisions = set(args.decisao)
    yaml_files = sorted(CATALOG_DIR.glob("*.yaml"))
    if args.versao:
        yaml_files = [p for p in yaml_files if p.name.startswith(f"{args.versao}_")]

    if not yaml_files:
        print("Nenhum catálogo encontrado em", CATALOG_DIR)
        return 1

    ok_count = skip_count = pending_count = fail_count = 0

    for ypath in yaml_files:
        items = load_catalog_items(ypath)
        folder_name = ypath.stem  # ex.: 10.3_panther
        print(f"\n=== Catálogo: {ypath.name} ({len(items)} itens) ===")
        for rec in items:
            if rec.get("decisao") not in wanted_decisions:
                continue
            pid = rec.get("id", "?")
            fname = rec.get("arquivo_esperado") or f"{pid}.bin"
            url = rec.get("fonte_url")
            dest = RAW_DIR / folder_name / fname

            if dest.exists() and dest.stat().st_size > 0:
                print(f"[JÁ NO DISCO] {pid:<28} -> {dest.name}")
                skip_count += 1
                continue

            if not is_direct_download_url(url):
                print(f"[SEM DIRETO ] {pid:<28} -> {fname} (status: {rec.get('status_link') or rec.get('link_status') or 'PENDENTE'})")
                pending_count += 1
                continue

            if args.dry_run:
                print(f"[DRY-RUN    ] {pid:<28} -> {dest.name} <= {url}")
                ok_count += 1
                continue

            print(f"[BAIXANDO   ] {pid:<28} -> {dest.name}")
            ok, msg = download_file(url, dest)
            if not ok:
                print(f"  [FALHA] {msg}")
                fail_count += 1
                continue

            expected_sha = rec.get("sha256")
            if expected_sha:
                actual_sha = sha256_file(dest)
                if actual_sha.lower() != str(expected_sha).lower():
                    print(f"  [ALERTA SHA-256] esperado {expected_sha}, obtido {actual_sha}")
            print(f"  [SALVO] {msg}")
            ok_count += 1

    print(
        f"\nResumo: baixados={ok_count} | já no disco={skip_count} | "
        f"sem link direto={pending_count} | falhas={fail_count}"
    )
    return 0 if fail_count == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
