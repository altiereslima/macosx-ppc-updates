"""Valida os links `fonte_url` dos catálogos e grava `link_status`.

  OK_200               resposta 200 de um host que não é espelho de preservação
  ARQUIVO_PRESERVACAO  resposta 200 de espelho de preservação (archive.org, ...)
  PENDENTE_BUSCA       sem URL, erro de rede ou status ≠ 200

Uso: python -I scripts/check_links.py [--versao 10.3] [--write]
Sem --write apenas mostra o resultado.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))

from maclib.common import PRESERVATION_HOSTS, ROOT, load_all_catalogs, save_yaml  # noqa: E402

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; link-audit/1.0)"}


def probe(url: str) -> tuple[str, str]:
    try:
        r = requests.head(url, allow_redirects=True, timeout=20, headers=HEADERS)
        if r.status_code in (403, 405, 501):  # alguns servidores não aceitam HEAD
            r = requests.get(url, allow_redirects=True, timeout=30, headers=HEADERS, stream=True)
            r.close()
    except requests.RequestException as exc:
        return "PENDENTE_BUSCA", f"erro: {exc.__class__.__name__}"
    if r.status_code != 200:
        return "PENDENTE_BUSCA", f"HTTP {r.status_code}"
    host = (urlparse(r.url).hostname or "").lower()
    if any(host == h or host.endswith("." + h) for h in PRESERVATION_HOSTS):
        return "ARQUIVO_PRESERVACAO", f"HTTP 200 ({host})"
    return "OK_200", f"HTTP 200 ({host})"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--versao")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    today = date.today().isoformat()
    for ver, data in load_all_catalogs().items():
        if args.versao and ver != args.versao:
            continue
        changed = False
        for p in data["pacotes"]:
            url = p.get("fonte_url")
            if not url:
                status, info = "PENDENTE_BUSCA", "sem URL"
            else:
                status, info = probe(url)
                print(f"{p['id']:<32} {status:<20} {info}  {url}")
            if p.get("link_status") != status or (url and p.get("link_verificado_em") != today):
                p["link_status"] = status
                p["link_verificado_em"] = today if url else None
                changed = True
        if changed and args.write:
            save_yaml(data["_path"], data)
            print(f"gravado: {data['_path'].relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
