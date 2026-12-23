"""Fase 1 — Inventário local de raw_downloads/.

Para cada arquivo (ou bundle .pkg/.mpkg) em raw_downloads/:
  * calcula SHA-256 e tamanho (com cache por tamanho+mtime);
  * identifica o tipo pelo conteúdo (UDIF .dmg, xar/flat pkg, MacBinary, StuffIt, BinHex, zip);
  * extrai (via 7-Zip) para work/extract/<chave>/ — os originais NUNCA são modificados;
  * dentro de cada .pkg/.mpkg encontrado, coleta Info.plist, Description.plist,
    InstallationCheck, VolumeCheck, Distribution, ReadMe e a listagem do Archive.bom;
  * sinaliza indícios de pacote Mac OS X Server.

Saídas:
  inventory/local_inventory.json   inventário completo
  inventory/local_inventory.csv    resumo tabular
  inventory/bom/<chave>__<pkg>.tsv listagens dos BOM
  inventory/meta/<chave>/...       cópias dos textos (scripts, plists, ReadMe) para revisão

Uso (rodar isolado, pois lê conteúdo não confiável):
  python -I scripts/scan_local.py [--raw DIR] [--no-extract] [--force]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import plistlib
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from maclib import bom as bomlib  # noqa: E402
from maclib.common import (INVENTORY, INVENTORY_JSON, RAW, ROOT, WORK,  # noqa: E402
                           load_json, looks_server, save_json)

EXTRACT = WORK / "extract"
BOM_DIR = INVENTORY / "bom"
META_DIR = INVENTORY / "meta"

PKG_SUFFIXES = (".pkg", ".mpkg")
NESTED_EXT = (".hfs", ".hfsx", ".img", ".dmg", ".iso", ".cdr", ".toast")
TEXT_LIMIT = 200_000  # bytes copiados por arquivo de texto
SCRIPT_NAMES = {"installationcheck", "volumecheck", "preflight", "postflight",
                "preinstall", "postinstall", "preupgrade", "postupgrade"}
README_RE = re.compile(r"^(readme|read ?me|welcome|license|leiame)\b.*\.(rtf|rtfd|txt|html?)$", re.I)
VERSION_RE = re.compile(r"\b10\.[0-5](?:\.\d{1,2})?\b")
BUILD_RE = re.compile(r"\b[4-9][A-Z]\d{1,4}[a-z]?\b")


# ---------------------------------------------------------------- utilidades
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_tree(path: Path) -> str:
    """Hash de manifesto para bundles-diretório: sha256 de 'relpath\\tsha256' ordenado."""
    lines = []
    for f in sorted(p for p in path.rglob("*") if p.is_file()):
        lines.append(f"{f.relative_to(path).as_posix()}\t{sha256_file(f)}")
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def detect_type(path: Path) -> str:
    if path.is_dir():
        return "bundle"
    size = path.stat().st_size
    with path.open("rb") as fh:
        head = fh.read(128)
        tail = b""
        if size >= 512:
            fh.seek(-512, os.SEEK_END)
            tail = fh.read(4)
    if tail == b"koly":
        return "udif"
    if head[:4] == b"xar!":
        return "xar"
    if head[:2] == b"PK":
        return "zip"
    if head[:4] in (b"SIT!",) or head[:8] == b"StuffIt ":
        return "stuffit"
    if b"(This file must be converted with BinHex" in head:
        return "binhex"
    # MacBinary: byte0 = 0, byte74 = 0, nome com 1..63 chars
    if len(head) >= 128 and head[0] == 0 and head[74] == 0 and 0 < head[1] < 64:
        return "macbinary"
    if size >= 1536:
        with path.open("rb") as fh:
            fh.seek(1024)
            sig = fh.read(2)
        if sig in (b"H+", b"HX"):
            return "hfs+"
        if sig == b"BD":
            return "hfs"
    ext = path.suffix.lower()
    if ext == ".smi":
        return "smi"  # self-mounting image (10.0/10.1); NDIF, 7-Zip não abre
    return "desconhecido"


def find_7z() -> str | None:
    for cand in (shutil.which("7z"), shutil.which("7za"),
                 r"C:\Program Files\7-Zip\7z.exe", r"C:\Program Files (x86)\7-Zip\7z.exe"):
        if cand and Path(cand).exists():
            return cand
    return None


def run_7z(sevenzip: str, archive: Path, outdir: Path) -> tuple[bool, str]:
    outdir.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [sevenzip, "x", "-y", "-bso0", "-bsp0", f"-o{outdir}", str(archive)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    msg = (proc.stderr or "").strip()
    # 0 = ok; 1 = aviso (ex.: forks de recurso não gravados); 2 = erro
    return proc.returncode in (0, 1), msg[-2000:]


def looks_nested(path: Path) -> bool:
    if path.suffix.lower() in NESTED_EXT:
        return True
    if re.fullmatch(r"\d+\.(hfs|hfsx|apple_hfs.*)", path.name, re.I):
        return True
    try:
        with path.open("rb") as fh:
            return fh.read(4) == b"xar!"
    except OSError:
        return False


def extract_recursive(sevenzip: str, src: Path, outdir: Path, log: list, depth: int = 0):
    ok, msg = run_7z(sevenzip, src, outdir)
    log.append({"arquivo": src.name, "destino": str(outdir.relative_to(ROOT)), "ok": ok,
                "mensagem": msg or None})
    if not ok or depth >= 3:
        return
    for f in list(outdir.rglob("*")):
        if f.is_file() and looks_nested(f) and not (f.parent / (f.name + ".x")).exists():
            extract_recursive(sevenzip, f, f.parent / (f.name + ".x"), log, depth + 1)


def read_text(path: Path) -> str:
    data = path.read_bytes()[:TEXT_LIMIT]
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace")
    if data[:8] == b"bplist00":
        try:
            return plistlib.dumps(plistlib.loads(path.read_bytes())).decode("utf-8", "replace")
        except Exception:
            return ""
    for enc in ("utf-8", "mac_roman"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1", "replace")


def strip_rtf(text: str) -> str:
    if not text.startswith("{\\rtf"):
        return text
    text = re.sub(r"\\'([0-9a-f]{2})", lambda m: bytes([int(m.group(1), 16)]).decode("mac_roman"), text)
    text = re.sub(r"\{\\\*[^{}]*\}", "", text)
    text = re.sub(r"\\(par|line)\b ?", "\n", text)
    text = re.sub(r"\\[a-zA-Z]+-?\d* ?", "", text)
    text = text.replace("{", "").replace("}", "")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def load_plist(path: Path) -> dict | None:
    try:
        with path.open("rb") as fh:
            obj = plistlib.load(fh)
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def plist_safe(obj):
    """Converte valores de plist para algo serializável em JSON."""
    if isinstance(obj, dict):
        return {str(k): plist_safe(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [plist_safe(v) for v in obj]
    if isinstance(obj, bytes):
        return f"<{len(obj)} bytes>"
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj


INFO_KEYS = ("CFBundleIdentifier", "CFBundleShortVersionString", "CFBundleVersion",
             "CFBundleGetInfoString", "CFBundleName", "IFMajorVersion", "IFMinorVersion",
             "IFPkgFlagRestartAction", "IFPkgFlagAuthorizationAction",
             "IFPkgFlagDefaultLocation", "IFPkgFlagRootVolumeOnly", "IFPkgFlagAllowBackRev",
             "IFPkgFlagComponentDirectory", "IFPkgFlagPackageList", "IFRequirementDicts")


def hints(text: str) -> tuple[list[str], list[str]]:
    return sorted(set(VERSION_RE.findall(text))), sorted(set(BUILD_RE.findall(text)))


# ---------------------------------------------------------- análise de pacote
def analyze_package(pkg: Path, key: str, base: Path) -> dict:
    rel = pkg.relative_to(base).as_posix()
    info = {"pacote": pkg.name, "caminho_interno": rel, "formato": None, "info_plist": None,
            "descricao": None, "info_legado": None, "scripts": {}, "strings": {},
            "distribution": None, "readme": [], "bom": [], "versoes_citadas": [],
            "builds_citados": [], "server_indicios": []}
    meta_out = META_DIR / key / re.sub(r"[^\w.\-]+", "_", rel)
    texts_for_hints = []

    def keep(src: Path, text: str):
        dst = meta_out / src.relative_to(pkg)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
        return dst.relative_to(ROOT).as_posix()

    contents = pkg / "Contents"
    flat = (pkg / "PackageInfo").exists() or (pkg / "Distribution").exists()
    info["formato"] = "flat (xar)" if flat else ("bundle" if contents.exists() else "bundle-legado")

    plist = load_plist(contents / "Info.plist") if contents.exists() else None
    if plist:
        info["info_plist"] = plist_safe({k: plist[k] for k in INFO_KEYS if k in plist})

    for f in sorted(pkg.rglob("*")):
        if not f.is_file():
            continue
        # arquivos de sub-pacotes (ex.: .mpkg/Contents/Packages/X.pkg) são analisados à parte
        inner = f.relative_to(pkg).parts[:-1]
        if any(part.lower().endswith(PKG_SUFFIXES) for part in inner) or \
                any((pkg.joinpath(*inner[:i + 1]) / "PackageInfo").exists()
                    for i in range(len(inner)) if pkg.joinpath(*inner[:i + 1]) != pkg):
            continue
        low = f.name.lower()
        try:
            if low == "description.plist" and info["descricao"] is None:
                d = load_plist(f) or {}
                info["descricao"] = plist_safe({k: d.get(k) for k in (
                    "IFPkgDescriptionTitle", "IFPkgDescriptionVersion",
                    "IFPkgDescriptionDescription") if k in d})
            elif low in SCRIPT_NAMES:
                t = read_text(f)
                info["scripts"][f.relative_to(pkg).as_posix()] = keep(f, t)
                texts_for_hints.append(t)
            elif low.endswith(".strings") and low.split(".")[0] in SCRIPT_NAMES:
                t = read_text(f)
                info["strings"][f.relative_to(pkg).as_posix()] = keep(f, t)
                texts_for_hints.append(t)
            elif low in ("distribution", "distribution.dist") or low.endswith(".dist"):
                t = read_text(f)
                info["distribution"] = keep(f, t)
                texts_for_hints.append(t)
                m = re.search(r"<title>(.*?)</title>", t, re.S)
                if m:
                    info["distribution_titulo"] = m.group(1).strip()
            elif low == "packageinfo":
                t = read_text(f)
                keep(f, t)
                m = re.search(r'identifier="([^"]+)".*?version="([^"]+)"', t, re.S)
                if m:
                    info["packageinfo"] = {"identifier": m.group(1), "version": m.group(2)}
            elif low.endswith(".info") and f.parent.name == "Resources":
                t = read_text(f)
                keep(f, t)
                kv = {}
                for line in t.splitlines():
                    parts = line.strip().split(None, 1)
                    if len(parts) == 2 and parts[0][0].isupper():
                        kv[parts[0]] = parts[1]
                info["info_legado"] = kv
                texts_for_hints.append(t)
            elif README_RE.match(f.name) and f.stat().st_size < TEXT_LIMIT * 5:
                t = strip_rtf(read_text(f))
                info["readme"].append({"arquivo": f.relative_to(pkg).as_posix(),
                                       "copia": keep(f.with_suffix(f.suffix + ".txt"), t),
                                       "trecho": t[:500]})
                texts_for_hints.append(t)
            elif low in ("archive.bom", "bom") or low.endswith(".bom"):
                entry = {"arquivo": f.relative_to(pkg).as_posix()}
                try:
                    entries = bomlib.read_bom(f)
                    safe = re.sub(r"[^\w.\-]+", "_", f"{rel}__{f.name}")
                    out = BOM_DIR / f"{key}__{safe}.tsv"
                    bomlib.write_tsv(entries, out)
                    entry.update({"tsv": out.relative_to(ROOT).as_posix(),
                                  "itens": len(entries),
                                  "arquivos": sum(1 for e in entries if e.type == "file")})
                except Exception as exc:  # BOM corrompido ou formato inesperado
                    entry["erro"] = str(exc)
                info["bom"].append(entry)
        except OSError as exc:
            info.setdefault("erros", []).append(f"{f.name}: {exc}")

    vers, builds = set(), set()
    for t in texts_for_hints:
        v, b = hints(t)
        vers.update(v)
        builds.update(b)
    info["versoes_citadas"] = sorted(vers)
    info["builds_citados"] = sorted(builds)
    ident = (info.get("info_plist") or {}).get("CFBundleIdentifier") or \
        (info.get("packageinfo") or {}).get("identifier")
    title = (info.get("descricao") or {}).get("IFPkgDescriptionTitle")
    info["server_indicios"] = looks_server(pkg.name, ident, title)
    if any(re.search(r"ServerVersion\.plist", t) for t in texts_for_hints):
        info["server_indicios"].append("script consulta ServerVersion.plist (pode ser só checagem)")
    return info


def find_packages(root: Path) -> list[Path]:
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        d = Path(dirpath)
        for name in list(dirnames):
            p = d / name
            if name.lower().endswith(PKG_SUFFIXES):
                found.append(p)
            elif (p / "PackageInfo").exists():  # componente de flat pkg extraído
                found.append(p)
        if (d / "Distribution").exists() and d not in found:
            found.append(d)
    return found


# ---------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--raw", type=Path, default=RAW)
    ap.add_argument("--no-extract", action="store_true", help="só hash/tipo, sem 7-Zip")
    ap.add_argument("--force", action="store_true", help="recalcula hash e reextrai tudo")
    args = ap.parse_args()

    raw = args.raw.resolve()
    if not raw.exists():
        print(f"pasta não encontrada: {raw}")
        return 1
    previous = {e["arquivo_local"]: e for e in load_json(INVENTORY_JSON, {}).get("itens", [])}
    sevenzip = None if args.no_extract else find_7z()
    if not args.no_extract and not sevenzip:
        print("AVISO: 7-Zip não encontrado; seguindo só com hash/tipo.")

    # itens de topo: arquivos + bundles .pkg/.mpkg (não desce dentro de bundles)
    items: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(raw):
        d = Path(dirpath)
        for name in list(dirnames):
            if name.lower().endswith(PKG_SUFFIXES):
                items.append(d / name)
                dirnames.remove(name)
        for name in filenames:
            if name.startswith(".") or name.lower() in ("thumbs.db", "desktop.ini"):
                continue
            items.append(d / name)

    inventory = []
    for path in sorted(items):
        try:
            rel = path.relative_to(ROOT).as_posix()
        except ValueError:
            rel = path.as_posix()
        st = path.stat()
        size = st.st_size if path.is_file() else sum(f.stat().st_size for f in path.rglob("*") if f.is_file())
        prev = previous.get(rel)
        if prev and not args.force and prev.get("tamanho") == size and prev.get("mtime") == st.st_mtime:
            sha = prev["sha256"]
        else:
            sha = sha256_tree(path) if path.is_dir() else sha256_file(path)
        key = sha[:16]
        tipo = detect_type(path)
        entry = {
            "arquivo": path.name, "arquivo_local": rel, "tamanho": size, "mtime": st.st_mtime,
            "sha256": sha, "hash_tipo": "manifesto" if path.is_dir() else "arquivo",
            "tipo": tipo, "chave": key, "extracao": [], "pacotes": [],
            "server_indicios": looks_server(path.name),
        }
        print(f"[{tipo:>11}] {path.name}  {size:,} bytes  sha256={sha[:16]}…")

        base = None
        if path.is_dir():
            base = path.parent
            entry["pacotes"].append(analyze_package(path, key, base))
        elif sevenzip and tipo in ("udif", "xar", "zip", "hfs+", "hfs", "macbinary", "stuffit"):
            out = EXTRACT / key
            if args.force and out.exists():
                shutil.rmtree(out)
            if not out.exists():
                extract_recursive(sevenzip, path, out, entry["extracao"])
            else:
                entry["extracao"].append({"arquivo": path.name, "destino": str(out.relative_to(ROOT)),
                                          "ok": True, "mensagem": "cache (já extraído)"})
            base = out
            for pkg in find_packages(out):
                entry["pacotes"].append(analyze_package(pkg, key, out))
        elif tipo == "smi":
            entry["observacao"] = ("Self-Mounting Image (NDIF/10.0–10.1): 7-Zip não abre; "
                                   "converter num Mac/emulador ou com ferramenta NDIF.")
        elif tipo == "binhex":
            entry["observacao"] = "BinHex: decodificar antes (ex.: StuffIt Expander em emulador)."

        for p in entry["pacotes"]:
            entry["server_indicios"].extend(p["server_indicios"])
        entry["server_indicios"] = sorted(set(entry["server_indicios"]))
        for p in entry["pacotes"]:
            print(f"    pkg: {p['caminho_interno']}  ({p['formato']}) "
                  f"bom={sum(b.get('arquivos', 0) for b in p['bom'])} arquivos "
                  f"versões={','.join(p['versoes_citadas'][:6])}")
        if entry["server_indicios"]:
            print("    !! indícios de SERVER:", "; ".join(entry["server_indicios"][:3]))
        inventory.append(entry)

    save_json(INVENTORY_JSON, {
        "gerado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "raw": str(raw), "sete_zip": sevenzip, "itens": inventory})

    with (INVENTORY / "local_inventory.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arquivo", "arquivo_local", "tamanho", "sha256", "tipo", "pacotes",
                    "titulo", "versoes_citadas", "builds_citados", "bom_arquivos", "server_indicios"])
        for e in inventory:
            pk = e["pacotes"]
            titles = {(p.get("descricao") or {}).get("IFPkgDescriptionTitle")
                      or p.get("distribution_titulo") for p in pk} - {None}
            w.writerow([e["arquivo"], e["arquivo_local"], e["tamanho"], e["sha256"], e["tipo"],
                        " | ".join(p["pacote"] for p in pk), " | ".join(sorted(titles)),
                        ",".join(sorted({v for p in pk for v in p["versoes_citadas"]})),
                        ",".join(sorted({b for p in pk for b in p["builds_citados"]})),
                        sum(b.get("arquivos", 0) for p in pk for b in p["bom"]),
                        " | ".join(e["server_indicios"])])
    print(f"\n{len(inventory)} item(ns) inventariado(s) -> {INVENTORY_JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
