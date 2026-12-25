#!/usr/bin/env python3
"""Verifica mirrors diretos (Archive.org e sdfox7.com) e grava catalog/mirrors_verificados.json.

Os mirrors só servem para itens que a Apple já removeu: um link oficial Apple OK_200
(download.info.apple.com, swcdn.apple.com, appldnld.apple.com) NUNCA é substituído.

Para cada arquivo da tabela abaixo o script:
  1. confere que o item-alvo existe no catálogo e não tem link oficial Apple OK_200;
  2. lê os metadados do Archive.org (tamanho, SHA-1, MD5) quando a fonte é o Archive.org;
  3. faz HEAD (HTTP 200 + Content-Length + Content-Type, seguindo redirecionamentos só
     dentro do mesmo domínio) e dois GET parciais de 512 bytes (início: anti-HTML;
     fim: assinatura do .dmg), sem baixar o arquivo inteiro;
  4. compara o tamanho com os metadados, com o tamanho informado e com o do catálogo;
  5. compara o SHA-1 do Archive.org com o SHA-1 documentado (notas do YAML ou referência
     informada); divergência = recusado.

Uso:
  python scripts/verify_mirrors.py            # requer internet; grava o JSON
  python scripts/verify_mirrors.py --check    # verifica e mostra, sem gravar
"""
from __future__ import annotations

import argparse
import datetime as dt
import ipaddress
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_unified_catalog as buc  # noqa: E402

SAIDA = buc.MIRRORS_JSON
UA = "Mozilla/5.0 (compatible; BaixadorMacOSXPPC-verificador/1.0)"
PAUSA = 0.3  # segundos entre requisições (gentileza com os servidores)
SDFOX7_BASE = "http://sdfox7.com/macppc/"

# --------------------------------------------------------------------------------------
# Tabela de mirrors: arquivo -> item do catálogo (ou item novo). Notas explicam inferências.
# --------------------------------------------------------------------------------------
ARCHIVE = {
    "osx-panther-updates": {
        "os": "10.3",
        "arquivos": [
            ("AirPortSW42.dmg", "10.3-drv-airport-4.2", None),
            ("SecUpd2005-005Pan.dmg", "10.3-sec-2005-005", None),
            ("SecUpd2005-008Pan.dmg", "10.3-sec-2005-008", None),
            ("SecUpd2005-009Pan.dmg", "10.3-sec-2005-009", None),
            ("SecUpd2006-002Pan.dmg", "10.3-sec-2006-002", None),
            ("SecUpd2006-004Pan.dmg", "10.3-sec-2006-004", None),
            ("SecUpd2006-005Pan.dmg", "10.3-sec-2006-005", None),
            ("SecUpd2006-006Pan.dmg", "10.3-sec-2006-006", None),
            ("SecUpd2006-007Pan.dmg", "10.3-sec-2006-007", None),
            ("SecUpd2007-001Pan.dmg", "10.3-sec-2007-001",
             "Descrito na coleção como atualização do QuickTime 7.1.3."),
            ("SecUpd2007-002Pan.dmg", "10.3-sec-2007-002", None),
            ("SecUpd2007-003Pan.dmg", "10.3-sec-2007-003", None),
            ("SecUpd2007-005Pan.dmg", "10.3-sec-2007-005", None),
            ("SecUpd2007-006Pan.dmg", "10.3-sec-2007-006", None),
            ("SecUpd2007-007Pan.dmg", "10.3-sec-2007-007", None),
            ("JavaUpdateMacOSXv10.3.9.dmg", "10.3-rt-java-10.3.9-fix", None),
            # A coleção chama este arquivo de "Java 1.4.2 Update 2", mas esse é o Java142Update2
            # (27,27 MB). O Java 1.4.2 de fev/2004 tinha 29,4 MB; o 1.4.1 de nov/2003, 41 MB, como este.
            ("JavaPantherUpdate.dmg", "10.3-rt-java-1.4.1-u1",
             "A coleção o rotula como 'Java 1.4.2 Update 2'; pelo nome e tamanho é o Java 1.4.1 de nov/2003."),
            ("QuickTime745Panther.dmg", "10.3-app-qt-7.4.5", None),
            ("JavaSecurityUpdate4.dmg", "10.3-rt-java-security-update-4.0",
             "Descrito na coleção como 'Java update 4 (Java Security Update v1.3.1 and 1.4.2)'."),
        ],
        "pular": {"RemoteDesktopClient.dmg": "excluído a pedido (não usar este arquivo)"},
    },
    "osx-jaguar-updates": {
        "os": "10.2",
        "arquivos": [
            ("SecUpd2005-001Jag.dmg", "10.2-sec-2005-001",
             "Descrito como 'Security Update 2005-001 (Mac OS X 10.2.8 Client) 1.0'."),
            ("SecUpd2004-09-30Jag.dmg", "10.2-sec-2004-09-30",
             "Descrito como 'Security Update 2004-09-30 (Mac OS X 10.2.8 Client Server)': "
             "pacote único para Client e Server."),
            ("SecUpd2004-09-07Jag.dmg", "10.2-sec-2004-09-07",
             "Descrito como 'Security Update 2004-09-07 v.1.1 (10.2.8 Client)'."),
            ("SecUpd2004-02-23Jag.dmg", "10.2-sec-2004-02-23", None),
            ("SecurityUpd2003-12-19Jag.dmg", "10.2-sec-2003-12-19-a-2004-04-05",
             "Este arquivo cobre só o 2003-12-19 do item agregado (2003-12-19, 2004-01-26, "
             "2004-04-05), que é PULAR — SUBSTITUÍDO pelo 2004-05-03."),
            ("SecurityUpd2003-12-05Jag.dmg", "10.2-sec-2003-12-05", None),
            ("EthernetUpdateJag.dmg", {
                "id": "10.2-mirror-drv-ethernet-10.2.8", "os_codigo": "10.2",
                "categoria": "Drivers e Firmwares", "decisao": "CONDICIONAL",
                "nome_oficial": "Ethernet Driver for Mac OS X 10.2.8", "versao": "10.2.8",
                "relacionado_a": "10.2-sys-combo-10.2.8",
                "notas": "Item que não consta nos YAMLs nem na base do Willen; descrito na coleção "
                         "do Archive.org como 'Ethernet Driver for Mac OS X 10.2.8 — not a "
                         "security update'. Decisão CONDICIONAL por padrão (driver de hardware): "
                         "revisar na auditoria."},
             None),
        ],
        "pular": {},
    },
    "Macintosh_Garden_Apps_I_2016": {
        "os": "10.3",
        "arquivos": [
            ("iSync1.5.dmg", "10.3-app-isync-1.5", None),
        ],
        "pular": {},
    },
    "Macintosh_Garden_Apps_C_2020": {
        "os": "10.2",
        "arquivos": [
            ("CHUD_3.5.2.zip", "10.2-kb-app-chud-tools-3.5.2",
             "Pacote ZIP do CHUD Tools 3.5.2 preservado na coleção Macintosh Garden Apps C 2020."),
        ],
        "pular": {},
    },
    # docs/links_faltantes_muse_2026-12-24.md: Xcode Tools 1.5 (7K571), o último do Panther.
    "xcode_tools_1.5_cd.dmg": {
        "os": "10.3",
        "arquivos": [
            ("xcode_tools_1.5_cd.dmg.bin", "10.3-dev-xcode-1.5",
             "MacBinary com o XcodeTools1.5__CD.dmg dentro (o mesmo nome do arquivo do Willen)."),
        ],
        "pular": {},
    },
    "Macintosh_Garden_Apps_Q_2020": {
        "os": "10.1",
        "arquivos": [
            ("QuickTime755_Leopard.dmg", "10.5-app-qt-7.5.5", None),
            ("QuickTime720.dmg", "10.3-app-qt-7.2", None),
            ("QuickTime_Installer_712.dmg", "10.3-app-qt-7.1.2", None),
        ],
        "pular": {},
    },
    "i-pod-updater-2004-11-15": {
        "os": "10.3",
        "arquivos": [
            ("iPod_1.1.smi.hqx", "10.1-app-ipod-1.1", None),
            ("iPod Updater 2004-11-15.dmg", "10.3-app-ipod-2004-11-15", None),
        ],
        "pular": {},
    },
    "Complete_iTunes_Archive": {
        "os": "10.1",
        "arquivos": [
            ("iTunes for Mac/iTunes 2/iTunes 2.0.4 OS X.dmg", "10.1-app-itunes-2.0.4", None),
            ("iTunes for Mac/iTunes 3/iTunes 3.0.dmg", "10.1-app-itunes-3.0", None),
            # Rodada de 25/12/2026 (docs/acervo_rodada_2026-12-25.md).
            ("iTunes for Mac/iTunes 1/iTunea 1.1 OS X.bin", "10.0-app-itunes-1.1", None),
            ("iTunes for Mac/iTunes 1/iTunes 1.1.2 OS X.dmg", "10.0-app-itunes-1.1.2", None),
            ("iTunes for Mac/iTunes 2/iTunes 2.0.1 Mac OS X.smi", "10.1-app-itunes-2.0.1", None),
            ("iTunes for Mac/iTunes 2/iTunes 2.0.2 Mac OS X.smi", "10.1-app-itunes-2.0.2", None),
            ("iTunes for Mac/iTunes 2/iTunes 2.0.3 OS X.dmg", "10.1-app-itunes-2.0.3", None),
            ("iTunes for Mac/iTunes 3/iTunes 3.0.1.dmg", "10.1-app-itunes-3.0.1", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.0.1.dmg", "10.1-app-itunes-4.0.1", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.0.dmg", "10.1-app-itunes-4.0", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.1.dmg", "10.1-app-itunes-4.1", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.2.dmg", "10.1-app-itunes-4.2", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.5.dmg", "10.1-app-itunes-4.5", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.6.dmg", "10.1-app-itunes-4.6", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.7.1.dmg", "10.1-app-itunes-4.7.1", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.7.dmg", "10.1-app-itunes-4.7", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.8.dmg", "10.2-app-itunes-4.8", None),
            ("iTunes for Mac/iTunes 4/iTunes 4.9.dmg", "10.2-app-itunes-4.9", None),
            ("iTunes for Mac/iTunes 5/iTunes 5.0.1.dmg", "10.2-app-itunes-5.0.1", None),
            ("iTunes for Mac/iTunes 5/iTunes 5.0.dmg", "10.2-app-itunes-5.0", None),
            ("iTunes for Mac/iTunes 6/iTunes 6.0.1.dmg", "10.2-app-itunes-6.0.1", None),
            ("iTunes for Mac/iTunes 6/iTunes 6.0.2.dmg", "10.2-app-itunes-6.0.2", None),
            ("iTunes for Mac/iTunes 6/iTunes 6.0.3.dmg", "10.2-app-itunes-6.0.3", None),
            ("iTunes for Mac/iTunes 6/iTunes 6.0.4.dmg", "10.2-app-itunes-6.0.4", None),
            ("iTunes for Mac/iTunes 6/iTunes 6.0.dmg", "10.2-app-itunes-6.0", None),
        ],
        "pular": {},
    },
    # Etapa 2 (docs/HANDOFF_ETAPA2.md, seção 2.6): iWork '09 e Xcode para PowerPC.
    "Macintosh_Garden_Applications_2021_I": {
        "os": "10.5",
        "arquivos": [
            ("iWork9.0.5Update.dmg", "10.5-app-iwork-9.0.5", None),
            ("iWork_9.0.4_Update.dmg", "10.5-app-iwork-9.0.4", None),
            ("iWork09_Update3.dmg", "10.5-app-iwork-9.0.3", None),
        ],
        "pular": {},
    },
    "macoscollectionappsgames": {
        "os": "10.5",
        "arquivos": [
            ("MacOS X Leopard/Apps/Xcode-3.1.4-9M2809.dmg", "10.5-app-xcode-3.1.4", None),
            ("MacOS X Tiger/Apps/xcode25_8m2558_developerdvd.dmg", "10.4-app-xcode-2.5", None),
        ],
        "pular": {},
    },
}

SDFOX7 = [
    ("10.1.5", "SecurityUpdate7-18-02.dmg.bin.dmg", "10.1-sec-7-18-02", None,
     "Variante inferida pela pasta 10.1.5/ do mirror (a genérica, pós-Combo, e não a 'for "
     "v10.1'); conferir o nome e o receipt dentro do pacote."),
    ("10.1.5", "IE5_2_3.dmg", "10.1-app-ie-5.2.3", None, None),
    ("10.1.5", "AirPort30410.1.5.dmg.bin.dmg", {
        "id": "10.1-mirror-drv-airport-3.0.4", "os_codigo": "10.1",
        "categoria": "Drivers e Firmwares", "decisao": "CONDICIONAL",
        "nome_oficial": "AirPort 3.0.4 (Mac OS X 10.1.5)", "versao": "3.0.4",
        "relacionado_a": "10.1-drv-airport-2.0.4",
        "notas": "Item que não consta nos YAMLs: o nome do arquivo no mirror indica AirPort 3.0.4 "
                 "para 10.1.5, enquanto o projeto documenta o AirPort 2.0.4 "
                 "(10.1-drv-airport-2.0.4). Versão e requisitos a confirmar no pacote."},
     None, None),
    ("10.2", "QuickTime_Installer_6.5.3_1.dmg", "10.2-app-qt-6.5.3", None, None),
    ("10.2", "Safari 1.0 (latest for 10.2 Jaguar).dmg", "10.2-app-safari-1.0.3", None,
     "É o Safari 1.0 build 85 (jun/2003): o Info.plist de dentro do pacote diz 1.0 / 85; não é o "
     "1.0.3 (conferido em 24/12/2026)."),
    ("10.2", "iTunes6.0.5.dmg", {
        "id": "10.2-mirror-app-itunes-6.0.5", "os_codigo": "10.2",
        "categoria": "Aplicativos", "decisao": "CONDICIONAL",
        "nome_oficial": "iTunes 6.0.5", "versao": "6.0.5",
        "notas": "Item que não consta nos YAMLs: o mirror o lista na pasta 10.2/, mas o projeto "
                 "não documenta iTunes para o Jaguar. Confirmar os requisitos de sistema no "
                 "pacote antes de instalar."},
     None, None),
    ("10.3", "QuickTime75_Panther.dmg", "10.3-app-qt-7.5", 53_882_647, None),
    ("10.3", "SafariUpdate1.3.2.dmg", "10.3-app-safari-1.3.2", 3_868_424, None),
    ("os9", "Mac OS 9.2.2 Update.smi.bin", "10.1-sys-os922-classic", 22_223_726, None),
]

# SHA-1 de referência informados fora do catálogo (os do YAML são lidos das notas).
SHA1_REFERENCIA_EXTRA = {
    "QuickTime75_Panther.dmg": ("92dd692563e685ae535b9272c1ef4f3c5bdd0eef", "calculado do arquivo baixado em 24/12/2026"),
    "QuickTime_Installer_6.5.3_1.dmg": ("9f775c7af0313e0ea0fe699c1b38b54eb017fdcf", "calculado do arquivo baixado em 24/12/2026"),
    "Safari 1.0 (latest for 10.2 Jaguar).dmg": ("0b1a59349a5e282606ff0153e1196e44e22a07c8", "calculado do arquivo baixado em 24/12/2026"),
    "SafariUpdate1.3.2.dmg": ("d7b57d639e2e72d2a7b0224244a0cfaf290c1300", "calculado do arquivo baixado em 24/12/2026"),
    "iTunes6.0.5.dmg": ("668d53a8ca8126a852a470e4b9f7b13c0ecd3db3", "calculado do arquivo baixado em 24/12/2026"),
    "AirPortSW42.dmg": ("bf2876b1873392e64b2e1061b835d35bfb67c3a6", "informado pelo usuário"),
    "QuickTime631.dmg": ("f64842c7f291605c9b289bdfba358cade1a91a64", "Macintosh Repository"),
    "xcode_tools_1.5_cd.dmg.bin": ("79c838683bf8473383c0f6224d2f85922e09a11c",
                                   "docs/etapa2_links_prioridade_alta.md"),
}


# --------------------------------------------------------------------------------------
class ErroRede(Exception):
    pass


def dominio_base(host: str) -> str:
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        return ".".join(host.split(".")[-2:])


def requisitar(url: str, metodo: str = "GET", faixa: str | None = None, ler: int = 0):
    cab = {"User-Agent": UA, "Accept-Encoding": "identity"}
    if faixa:
        cab["Range"] = faixa
    req = urllib.request.Request(url, headers=cab, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            corpo = resp.read(ler) if ler else b""
            return resp.status, resp.headers, resp.geturl(), corpo
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.geturl(), b""
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise ErroRede(f"{url}: {e}")
    finally:
        time.sleep(PAUSA)


def metadados_archive(colecao: str) -> dict:
    status, _, _, corpo = requisitar(f"https://archive.org/metadata/{colecao}", ler=10_000_000)
    if status != 200:
        raise ErroRede(f"metadados do Archive.org ({colecao}): HTTP {status}")
    return json.loads(corpo.decode("utf-8"))


def checar_http(url: str) -> dict:
    """HEAD + início/fim parciais. Não baixa o arquivo inteiro."""
    st, cab, final, _ = requisitar(url, "HEAD")
    info = {"http_status": st, "content_type": (cab.get("Content-Type") or "").lower(),
            "tamanho_http": int(cab["Content-Length"]) if cab.get("Content-Length", "").isdigit()
            else None, "host_final": urlsplit(final).hostname}
    if st != 200:
        return info
    st2, cab2, final2, inicio = requisitar(url, faixa="bytes=0-511", ler=512)
    info["aceita_range"] = st2 == 206
    info["inicio_html"] = inicio.lstrip().lower().startswith((b"<!doctype", b"<html", b"<head"))
    info["host_final"] = urlsplit(final2).hostname or info["host_final"]
    info["assinatura"] = None
    if info["aceita_range"]:
        st3, _, _, fim = requisitar(url, faixa="bytes=-512", ler=512)
        if st3 == 206 and len(fim) == 512:
            info["assinatura"] = "UDIF (koly)" if fim.startswith(b"koly") else \
                "outra (ex.: imagem NDIF/MacBinary antiga)"
    return info


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--check", action="store_true", help="verifica e mostra, sem gravar")
    args = ap.parse_args()

    base = {r["id"]: r for r in buc.montar_base()["registros"]}
    hoje = dt.date.today().isoformat()
    mirrors, recusados, ignorados, fontes = [], [], [], {"archive.org": {}, "sdfox7.com": {}}

    def recusar(arquivo, alvo, url, motivo):
        recusados.append({"arquivo": arquivo, "alvo_id": alvo, "url": url, "motivo": motivo})
        print(f"  [RECUSADO] {arquivo}: {motivo}")

    def avaliar(arquivo, alvo, url, fonte, colecao, meta_arq, tamanho_informado, notas):
        novo = alvo if isinstance(alvo, dict) else None
        alvo_id = novo["id"] if novo else alvo
        rec = None if novo else base.get(alvo_id)
        if not novo and not rec:
            return recusar(arquivo, alvo_id, url, "item-alvo não existe no catálogo")
        if novo and novo["id"] in base:
            return recusar(arquivo, alvo_id, url, "id do item novo já existe no catálogo")
        if rec and buc.tem_link_apple(rec):
            return recusar(arquivo, alvo_id, url, "o item já tem link oficial Apple OK_200")
        info = checar_http(url)
        if info["http_status"] != 200:
            return recusar(arquivo, alvo_id, url, f"HTTP {info['http_status']}")
        if "text/html" in info["content_type"] or info.get("inicio_html"):
            return recusar(arquivo, alvo_id, url, "o servidor devolve HTML, não o arquivo")
        if dominio_base(info["host_final"] or "") != dominio_base(urlsplit(url).hostname):
            return recusar(arquivo, alvo_id, url, f"redireciona para outro domínio ({info['host_final']})")
        tam = info["tamanho_http"]
        esperados = {"metadados do Archive.org": int(meta_arq["size"]) if meta_arq else None,
                     "tamanho informado": tamanho_informado,
                     "catálogo": rec["tamanho_bytes"] if rec else None}
        for origem, valor in esperados.items():
            if valor is not None and valor != tam:
                return recusar(arquivo, alvo_id, url, f"tamanho HTTP {tam} difere do {origem} ({valor})")
        sha1_arq = (meta_arq or {}).get("sha1")
        ref, ref_fonte = SHA1_REFERENCIA_EXTRA.get(arquivo, (None, None))
        if not ref and rec and rec["sha1"]:
            ref, ref_fonte = rec["sha1"], "notas do YAML"
        if sha1_arq and ref and sha1_arq.lower() != ref.lower():
            return recusar(arquivo, alvo_id, url,
                           f"SHA-1 do mirror ({sha1_arq}) difere do documentado ({ref}, {ref_fonte})"
                           f"; tamanho do mirror {tam} bytes")
        if sha1_arq:
            sha1, sha1_origem = sha1_arq.lower(), "archive.org_metadados"
        elif ref:
            sha1, sha1_origem = ref.lower(), "notas_yaml" if ref_fonte == "notas do YAML" else "referencia_extra"
        else:
            sha1, sha1_origem = None, None
        entrada = {
            "arquivo": arquivo, "url": url, "host": urlsplit(url).hostname, "fonte": fonte,
            "colecao": colecao, "tipo_fonte": buc.TIPO_MIRROR, "alvo_id": alvo_id,
            "novo_item": novo, "http_status": 200, "content_type": info["content_type"],
            "host_final": info["host_final"], "tamanho_bytes": tam,
            "aceita_range": info.get("aceita_range"), "assinatura": info.get("assinatura"),
            "sha1": sha1, "sha1_origem": sha1_origem,
            "md5": (meta_arq or {}).get("md5"),
            "sha1_referencia": ref, "sha1_referencia_fonte": ref_fonte,
            "sha1_confere_referencia": (sha1_arq.lower() == ref.lower()) if (sha1_arq and ref) else None,
            "verificado_em": hoje, "notas": notas,
        }
        mirrors.append(entrada)
        marca = "SHA-1 = referência" if entrada["sha1_confere_referencia"] else \
            ("SHA-1 do Archive.org" if sha1_arq else ("SHA-1 do YAML (o app confere)" if sha1 else "sem SHA-1"))
        print(f"  [OK] {arquivo:<42} -> {alvo_id:<40} {tam:>11,} bytes  {marca}  "
              f"range={'sim' if entrada['aceita_range'] else 'não'}  {entrada['assinatura'] or ''}")

    try:
        for colecao, conf in ARCHIVE.items():
            print(f"== Archive.org / {colecao}")
            md = metadados_archive(colecao)
            arquivos = {f["name"]: f for f in md.get("files", []) if f.get("source") == "original"}
            fontes["archive.org"][colecao] = {
                "titulo": md.get("metadata", {}).get("title"),
                "url_metadados": f"https://archive.org/metadata/{colecao}",
                "arquivos_na_colecao": len(arquivos)}
            usados = set()
            for nome, alvo, notas in conf["arquivos"]:
                url = f"https://archive.org/download/{colecao}/{quote(nome)}"
                if nome not in arquivos:
                    recusar(nome, alvo if isinstance(alvo, str) else alvo["id"], url,
                            "arquivo não encontrado nos metadados da coleção")
                    continue
                usados.add(nome)
                avaliar(nome, alvo, url, "archive.org", colecao, arquivos[nome], None, notas)
            apple_por_nome = {buc.url_basename(r["fonte_url"]).lower(): r["id"]
                              for r in base.values() if buc.tem_link_apple(r)}
            for nome in sorted(arquivos):
                if nome in usados or nome.endswith((".xml", ".sqlite", ".torrent")) \
                        or nome.startswith("__"):
                    continue
                if nome in conf["pular"]:
                    motivo = conf["pular"][nome]
                elif nome.lower() in apple_por_nome:
                    motivo = f"cópia de item com link oficial Apple ({apple_por_nome[nome.lower()]})"
                else:
                    motivo = "não solicitado nesta rodada"
                ignorados.append({"arquivo": nome, "colecao": colecao, "motivo": motivo})

        print("== sdfox7.com/macppc")
        fontes["sdfox7.com"] = {"base": SDFOX7_BASE, "observacao": "mirror HTTP sem metadados "
                                "de hash; o SHA-1 só existe quando documentado no YAML"}
        for pasta, nome, alvo, tamanho, notas in SDFOX7:
            url = f"{SDFOX7_BASE}{pasta}/{quote(nome)}"
            avaliar(nome, alvo, url, "sdfox7.com", f"macppc/{pasta}", None, tamanho, notas)
    except ErroRede as e:
        print(f"\nERRO DE REDE: {e}\nNada foi gravado (o arquivo anterior foi mantido).")
        return 2

    dados = {
        "esquema": "1.0",
        "gerado_por": "scripts/verify_mirrors.py",
        "verificado_em": hoje,
        "criterios": [
            "Só itens sem link oficial Apple OK_200 recebem mirror.",
            "HTTP 200 no HEAD, Content-Length igual aos metadados/tamanho informado/catálogo, "
            "conteúdo não-HTML e redirecionamento só dentro do mesmo domínio.",
            "SHA-1 do Archive.org tem de bater com o SHA-1 documentado quando ele existe.",
            "Nenhum arquivo foi baixado por inteiro: só HEAD e dois trechos de 512 bytes.",
        ],
        "fontes": fontes,
        "mirrors": mirrors,
        "recusados": recusados,
        "ignorados": ignorados,
    }
    print(f"\nResumo: {len(mirrors)} mirrors verificados, {len(recusados)} recusados, "
          f"{len(ignorados)} arquivos das coleções ignorados.")
    if args.check:
        print("(--check) nada foi gravado.")
        return 0
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
                     newline="\n")
    print(f"Gravado {SAIDA.relative_to(buc.ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
