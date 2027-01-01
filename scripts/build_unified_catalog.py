#!/usr/bin/env python3
"""Gera a base unificada do projeto: output/catalogo_unificado.json e .csv.

Fontes (somente leitura; este script nunca as altera):
  1. catalog/10.*_*.yaml ........................................ origem "yaml_core"
     Fonte de verdade principal: metadados, decisões e os links OK_200 da rota limpa.
  2. output/catalogo_swcdn_ppc_10.1_a_10.5_verificado.csv ...... origem "swcdn_verificado"
     Extras oficiais swcdn.apple.com verificados ao vivo (OK_200, PPC/Universal Client).
  3. docs/referencias_base/MacOSX_PPC_Knowledge_Base_10.0-10.3/BASE-DE-DADOS.json
                                                                  origem "kb_10_0_10_3"
     Base documental (sem links): só entram os itens que faltam nos YAMLs.
  4. catalog/links_oficiais_verificados.json (opcional)
     Links OFICIAIS Apple achados fora dos YAMLs e verificados (scripts/verify_apple_links.py),
     aplicados só em itens que nos YAMLs não tinham link Apple OK_200.
  5. catalog/mirrors_verificados.json (opcional) ............ origem "mirror_verificado"
     Mirrors diretos verificados (Archive.org, sdfox7.com), gerados por
     scripts/verify_mirrors.py. Só preenchem itens SEM link oficial Apple.

Regras aplicadas (ver BRIEFING_CLAUDE_CODE.md):
  - tipo_fonte "apple_oficial" (download.info / swcdn / appldnld) tem prioridade absoluta;
    "mirror_verificado" só é usado quando o item não tem link oficial Apple OK_200.
    fonte_url continua verbatim; o link efetivo de download fica em url_download.
  - URLs copiadas literalmente das fontes; nenhuma URL é criada ou alterada.
  - Um registro por URL: extras do CSV cujo link já está num YAML não são duplicados
    (o YAML prevalece e o registro ganha "swcdn_verificado" em fontes_cruzadas).
  - Escopo estrito Mac OS X 10.0–10.5 Client PowerPC/Universal: nada de Server,
    Intel-only ou pacotes cuja versão mínima seja posterior ao 10.5.
  - "decisao" usa só os 6 rótulos fechados. Itens da base documental são mapeados por
    uma tabela explícita (KB_MAPA), e o "Security Update July 2002" (10.1) é forçado
    para "PULAR — SUBSTITUÍDO" (incorporado pelo 2002-08-02, ver HISTORICO-DECISOES.md).
  - A pasta de cada versão segue a versão mínima do pacote (mesma convenção dos YAMLs).

Uso:
  python scripts/build_unified_catalog.py           # gera os arquivos e valida
  python scripts/build_unified_catalog.py --check   # só valida, sem gravar nada
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOG_DIR = ROOT / "catalog"
SWCDN_CSV = ROOT / "output" / "catalogo_swcdn_ppc_10.1_a_10.5_verificado.csv"
KB_JSON = (ROOT / "docs" / "referencias_base" / "MacOSX_PPC_Knowledge_Base_10.0-10.3"
           / "BASE-DE-DADOS.json")
MIRRORS_JSON = ROOT / "catalog" / "mirrors_verificados.json"
DESCRICOES_YAML = CATALOG_DIR / "descricoes.yaml"
OFICIAIS_JSON = ROOT / "catalog" / "links_oficiais_verificados.json"
OUT_JSON = ROOT / "output" / "catalogo_unificado.json"
OUT_CSV = ROOT / "output" / "catalogo_unificado.csv"

ESQUEMA = "1.1"

VERSOES = [
    ("10.0", "Cheetah"),
    ("10.1", "Puma"),
    ("10.2", "Jaguar"),
    ("10.3", "Panther"),
    ("10.4", "Tiger"),
    ("10.5", "Leopard"),
]
OS_NOME = {v: f"{v} {n}" for v, n in VERSOES}
PASTA_SISTEMA = {v: f"{i:02d}_{v}_{n}" for i, (v, n) in enumerate(VERSOES, 1)}
OS_POR_NOME = {f"{v} {n}": v for v, n in VERSOES}

# Categorias do aplicativo (rótulo -> pasta). A ordem define a numeração das pastas.
CATEGORIAS = {
    "Sistema e Combos": "01_Sistema_e_Combos",
    "Segurança": "02_Seguranca",
    "Java e Runtimes": "03_Java_e_Runtimes",
    "Aplicativos": "04_Aplicativos",
    "Drivers e Firmwares": "05_Drivers_e_Firmwares",
    "iLife / iWork / Pro Apps": "06_iLife_iWork_ProApps",
    "Impressoras": "07_Impressoras",
}

DECISOES = [
    "INSTALAR",
    "PULAR — COMBO",
    "PULAR — SUBSTITUÍDO",
    "CONDICIONAL",
    "HISTÓRICO",
    "EXCLUIR — SERVER",
]

ORIGEM_YAML = "yaml_core"
ORIGEM_SWCDN = "swcdn_verificado"
ORIGEM_KB = "kb_10_0_10_3"
ORIGEM_MIRROR = "mirror_verificado"
ORIGEM_RANK = {ORIGEM_YAML: 0, ORIGEM_KB: 1, ORIGEM_MIRROR: 2, ORIGEM_SWCDN: 3}

HOSTS_OFICIAIS = ("download.info.apple.com", "swcdn.apple.com", "appldnld.apple.com", "secure-appldnld.apple.com",
                  "updates.cdn-apple.com")
HOSTS_MIRROR = ("archive.org", "sdfox7.com")
TIPO_APPLE = "apple_oficial"
TIPO_MIRROR = "mirror_verificado"
RE_SHA1_NOTAS = re.compile(r"SHA-1[^0-9a-fA-F]{0,3}([0-9a-fA-F]{40})")

# Escopo: pacotes que nunca podem entrar como download.
INTEL_FALSOS_UNIVERSAL = {
    "secupd2012-003.pkg",
    "flashbackremovalupdate.pkg",
    "secupd2009-005intel.tar",
    "voiceovermacintel.tar",
    "macbookappsupportupdate.tar",
    "bmc.tar",
    "minidpvgafirmwareupdate.pkg",
}
RE_INTEL = re.compile(r"intel", re.I)
RE_SERVER = re.compile(r"srvr|server|xserve|\b7B86\b", re.I)

# --------------------------------------------------------------------------------------
# Mapeamento de categorias
# --------------------------------------------------------------------------------------
YAML_CATEGORIA = {
    "Sistema": "Sistema e Combos",
    "Security Update": "Segurança",
    "Segurança": "Segurança",
    "Runtime": "Java e Runtimes",
    "Aplicativo": "Aplicativos",
    "Driver": "Drivers e Firmwares",
    "Firmware": "Drivers e Firmwares",
}
# Exceções explícitas dos YAMLs (auditáveis): iLife e driver de impressora.
YAML_CATEGORIA_POR_ID = {
    "10.2-app-final-cut-pro-3.0.4": "iLife / iWork / Pro Apps",
    "10.3-app-ilife-06": "iLife / iWork / Pro Apps",
    "10.3-app-pro-support-2.1": "iLife / iWork / Pro Apps",
    "10.3-app-iphoto-6.0.6": "iLife / iWork / Pro Apps",
    "10.0-drv-epson": "Impressoras",
    "10.5-app-iwork-9.0.5": "iLife / iWork / Pro Apps",
    "10.5-app-iwork-9.0.4": "iLife / iWork / Pro Apps",
    "10.5-app-iwork-9.0.3": "iLife / iWork / Pro Apps",
    "10.5-app-iwork-9.0.1": "iLife / iWork / Pro Apps",
    "10.1-app-iphoto-1.1.1": "iLife / iWork / Pro Apps",
    "10.1-app-iphoto-dvd": "iLife / iWork / Pro Apps",
    "10.4-sys-voices-1.0.1": "iLife / iWork / Pro Apps",
    "10.1-app-idvd-2-updater": "iLife / iWork / Pro Apps",
    "10.1-app-idvd-2.1": "iLife / iWork / Pro Apps",
    "10.1-app-imovie-plugins-2.1.1": "iLife / iWork / Pro Apps",
    "10.0-app-boris-calligraphy-1.1": "iLife / iWork / Pro Apps",
    "10.1-app-finalcutpro-3.0.1": "iLife / iWork / Pro Apps",
    "10.2-app-keynote-1.1": "iLife / iWork / Pro Apps",
    "10.2-app-idvd-3.0.1": "iLife / iWork / Pro Apps",
    "10.3-app-jampack4-1.0.1": "iLife / iWork / Pro Apps",
    "10.3-app-iphoto-5.0.1": "iLife / iWork / Pro Apps",
    "10.4-app-aperture-1.0.1": "iLife / iWork / Pro Apps",
    "10.4-app-aperture-1.1": "iLife / iWork / Pro Apps",
    "10.4-app-aperture-1.1.1": "iLife / iWork / Pro Apps",
    "10.4-app-aperture-1.1.2": "iLife / iWork / Pro Apps",
    "10.4-app-aperture-1.5.4": "iLife / iWork / Pro Apps",
    "10.4-app-keynote-4.0.2": "iLife / iWork / Pro Apps",
    "10.4-app-keynote-4.0.3": "iLife / iWork / Pro Apps",
    "10.4-app-pages-3.0.2": "iLife / iWork / Pro Apps",
    "10.4-app-numbers-1.0.2": "iLife / iWork / Pro Apps",
    "10.4-app-logicpro-7.2.2": "iLife / iWork / Pro Apps",
    "10.4-app-ilife-support-8.2": "iLife / iWork / Pro Apps",
    "10.4-app-ilife-support-8.3": "iLife / iWork / Pro Apps",
    "10.4-app-iphoto-7.1.2": "iLife / iWork / Pro Apps",
    "10.4-app-iphoto-7.1.3": "iLife / iWork / Pro Apps",
    "10.4-app-imovie-7.1.1": "iLife / iWork / Pro Apps",
    "10.4-app-imovie-7.1.2": "iLife / iWork / Pro Apps",
    "10.4-app-idvd-6.0.3": "iLife / iWork / Pro Apps",
    "10.4-app-idvd-7.0.1": "iLife / iWork / Pro Apps",
    "10.5-app-ilife-support-9.0.3": "iLife / iWork / Pro Apps",
    "10.5-app-ilife-support-9.0.4": "iLife / iWork / Pro Apps",
    "10.5-app-garageband-5.0.1": "iLife / iWork / Pro Apps",
    "10.5-app-garageband-5.0.2": "iLife / iWork / Pro Apps",
    "10.5-app-iweb-3.0.1": "iLife / iWork / Pro Apps",
    "10.5-app-iweb-3.0.2": "iLife / iWork / Pro Apps",
    "10.4-app-idvd-7.0.3": "iLife / iWork / Pro Apps",
    "10.5-prn-brother-1.1": "Impressoras",
    "10.5-prn-canon-1.1": "Impressoras",
    "10.5-prn-epson-1.1": "Impressoras",
    "10.5-prn-fujixerox-1.1": "Impressoras",
    "10.5-prn-lexmark-1.1": "Impressoras",
    "10.5-prn-samsung-1.1": "Impressoras",
    "10.5-prn-xerox-1.1": "Impressoras",
    "10.5-prn-hp-1.1": "Impressoras",
}

SWCDN_CATEGORIA = {
    "Pro Apps": "iLife / iWork / Pro Apps",
    "iLife": "iLife / iWork / Pro Apps",
    "iWork": "iLife / iWork / Pro Apps",
    "Impressora": "Impressoras",
    "Firmware": "Drivers e Firmwares",
    "Segurança": "Segurança",
    "Aplicativos_do_Sistema": "Aplicativos",
    "Updates_de_Sistema": "Sistema e Combos",  # Tipo "Runtime" vai para Java e Runtimes
}

# Títulos que a Apple mostra na Atualização de Software (SU_TITLE/SU_VERS da Distribution de cada
# update). Quando o update tem vários pacotes, o nome do pacote vai depois do título.
TITULOS_JSON = CATALOG_DIR / "titulos_apple.json"

# Peças do iLife que a Apple classifica como atualização do sistema (iLife Support 8.3.1).
SWCDN_ILIFE = {"061-5597"}

# Mesmo conteúdo em outra embalagem: id repetido -> id que fica na lista. Cada par foi provado
# abrindo os dois pacotes em 25/12/2026: todos os arquivos do repetido estão no outro, com a mesma
# soma. O registro continua no catálogo, e o app reconhece o arquivo na pasta do usuário.
REPETIDOS = {
    "10.4-swcdn-061-2644-applehdvcodec":
        "10.4-swcdn-022-3271-applehdvcodec",
    "10.4-swcdn-061-2644-dvcprohdcodec":
        "10.4-swcdn-022-3271-dvcprohdcodec",
    "10.4-swcdn-061-2644-uncompressed422":
        "10.4-swcdn-022-3271-uncompressed422",
    "10.4-swcdn-061-2644-pluginmanager":
        "10.4-swcdn-022-3732-pluginmanager",
    "10.4-swcdn-061-2644-fxplugwrapper":
        "10.4-swcdn-022-3732-pluginmanager",
    "10.4-swcdn-061-2644-profx":
        "10.4-swcdn-022-3732-pluginmanager",
    "10.4-swcdn-061-5825-pluginmanager":
        "10.4-swcdn-061-4424-pluginmanager",
    "10.4-swcdn-022-3856-unitormididriver":
        "10.4-swcdn-022-3851-unitormididriver",
    "10.4-swcdn-zzz061-3463-macosxupd10.4.11ppc": "10.4-sys-delta-10.4.11-dmg",
    "10.4-swcdn-zzz061-3463-macosxupd10.4.11ppcpatch": "10.4-sys-delta-10.4.11-dmg",
    "10.5-swcdn-041-84870-airmacutility": "10.5-drv-airport-5.6.1",
    # O iLife Support 9.0.4 é a soma do iLifeSlideshow_11 com o iLifeMediaBrowser_215.
    "10.5-app-ilife-support-9.0.4": "10.5-swcdn-041-88099-ilifeslideshow-11",
    "10.4-swcdn-zzz061-3465-macosxupdcombo10.4.11ppc": "10.4-sys-combo-10.4.11",
    "10.5-swcdn-zzz041-87998-secupd2011-004": "10.5-sec-2011-004",
    "10.5-swcdn-zzz061-10035-macosxupd10.5.8patch": "10.5-swcdn-zzz061-10035-macosxupd10.5.8",
}

# Extras SWCDN que são deltas de sistema já cobertos pelo Combo final do YAML.
# (nome do arquivo no CSV, os) -> id do Combo no YAML
# Linhas do CSV SWCDN que a própria Apple recusa em todo o Mac OS X 10.0–10.5. O CSV fica
# intacto; o build as deixa de fora do catálogo e registra o motivo em meta.swcdn.
SWCDN_FORA_ESCOPO = {
    "http://swcdn.apple.com/content/downloads/34/11/041-85092-A_AUTH73JCC8/"
    "e0io7rbjd1t5w8he6e45o8b0i2kx7zf651/iDVD7.1.2Update.pkg":
        "iDVD 7.1.2: a Distribution da Apple (041-85092) recusa abaixo do Mac OS X 10.6.7, e a "
        "ficha da Apple (support.apple.com/106536) pede 10.6.7.",
    "http://swcdn.apple.com/content/downloads/56/51/041-87999-A_2YUQ4F62K1/"
    "145k5r6qznazqvizu76ntwhk02y2nvhbfv/MacOSXUpd10.5.8.pkg":
        "Mac OS X Server Update 10.5.8 v1.1: o título e a Distribution da Apple "
        "(MacOSXServerUpd10.5.8.dst) são do Mac OS X Server, fora do escopo.",
    "http://swcdn.apple.com/content/downloads/56/51/041-87999-A_2YUQ4F62K1/"
    "145k5r6qznazqvizu76ntwhk02y2nvhbfv/MacOSXUpd10.5.8Patch.pkg":
        "Mac OS X Server Update 10.5.8 v1.1: o título e a Distribution da Apple "
        "(MacOSXServerUpd10.5.8.dst) são do Mac OS X Server, fora do escopo.",
    "http://swcdn.apple.com/content/downloads/33/32/041-98113-A_TI33BOXTMO/"
    "dqoewhlu9sd8s38j8who477umcenckft3q/MacOSXUpdCombo10.5.8.pkg":
        "Combo 10.5.8 da distribuição do Mac OS X Server: os 41.156 arquivos são os do Combo "
        "comum (041-88057), mas o SystemVersion.plist grava a versão 9L34 do Server em vez "
        "da 9L31a do Client.",
}

SWCDN_DELTAS = {
    ("MacOSXUpd10.4.11PPC.tar", "10.4"): "10.4-sys-combo-10.4.11",
    ("MacOSXUpd10.4.11PPCPatch.tar", "10.4"): "10.4-sys-combo-10.4.11",
    ("MacOSXUpd10.5.8.pkg", "10.5"): "10.5-sys-combo-10.5.8",
    ("MacOSXUpd10.5.8Patch.pkg", "10.5"): "10.5-sys-combo-10.5.8",
}
# Extras SWCDN que são variantes alternativas (outro ID/URL) de um pacote do YAML.
SWCDN_VARIANTES = {
    ("MacOSXUpdCombo10.4.11PPC.tar", "10.4"): "10.4-sys-combo-10.4.11",
    ("MacOSXUpdCombo10.5.8.pkg", "10.5"): "10.5-sys-combo-10.5.8",
    ("SecUpd2011-004.pkg", "10.5"): "10.5-sec-2011-004",
}

# --------------------------------------------------------------------------------------
# Tabela explícita da base documental (BASE-DE-DADOS.json -> catálogo unificado)
#   ("yaml", id)          o item já existe no YAML (mesmo pacote): não entra de novo
#   ("agregado", id)      detalhe granular de um item agregado do YAML: não duplica,
#                         fica registrado em referencias_kb do item agregado
#   ("novo", {...})       item documental que falta nos YAMLs: entra com url null
#   ("fora_escopo", txt)  não pertence à geração indicada: ignorado
# --------------------------------------------------------------------------------------
def _novo(id_, categoria, decisao, ordem=None, arquivo=None, substituido_por=None):
    return ("novo", {"id": id_, "categoria": categoria, "decisao": decisao, "ordem": ordem,
                     "arquivo": arquivo, "substituido_por": substituido_por})


KB_MAPA = {
    # ---- 10.0 Cheetah -----------------------------------------------------------
    ("10.0", "Mac OS X 10.0"): ("yaml", "10.0-sys-base"),
    ("10.0", "Mac OS X 10.0.1"): ("agregado", "10.0-sys-10.0.1-10.0.3"),
    ("10.0", "Mac OS X 10.0.2"): ("agregado", "10.0-sys-10.0.1-10.0.3"),
    ("10.0", "Mac OS X 10.0.3"): ("agregado", "10.0-sys-10.0.1-10.0.3"),
    ("10.0", "Mac OS X 10.0.4 Combined Update"): ("yaml", "10.0-sys-combo-10.0.4"),
    ("10.0", "Mac OS X 10.0.4 Quicksilver"): ("agregado", "10.0-sys-oem-quicksilver"),
    ("10.0", "Mac OS X 10.0.4 Dual 800"): ("agregado", "10.0-sys-oem-quicksilver"),
    ("10.0", "OpenSSH 2.3.0p1 / Security Update 10.0.1"): ("agregado", "10.0-sec-early"),
    ("10.0", "FTP File Globbing / NTP"): ("agregado", "10.0-sec-early"),
    ("10.0", "Web Sharing Update 1.0"): ("yaml", "10.0-sec-websharing"),
    ("10.0", "Software Update 1.3.1"): ("yaml", "10.0-app-swupdate-1.3.1"),
    ("10.0", "Mac OS Runtime for Java 2.2.5 (MRJ)"): ("yaml", "10.0-rt-mrj-2.2.5"),
    ("10.0", "J2SE 1.3.0 nativo"): _novo(
        "10.0-kb-rt-j2se-1.3.0-nativo", "Java e Runtimes", "HISTÓRICO"),
    ("10.0", "QuickTime 5.0.2"): ("yaml", "10.0-app-qt-5.0.2"),
    ("10.0", "iTunes 1.1.1 for Mac OS X"): ("yaml", "10.0-app-itunes-1.1.1"),
    ("10.0", "Epson Printer Driver Update 1.0 / 1.1"): ("yaml", "10.0-drv-epson"),
    # ---- 10.1 Puma --------------------------------------------------------------
    ("10.1", "Mac OS X 10.1"): ("yaml", "10.1-sys-base"),
    ("10.1", "Mac OS X 10.1.1"): ("agregado", "10.1-sys-10.1.1-10.1.4"),
    ("10.1", "Mac OS X 10.1.2"): ("agregado", "10.1-sys-10.1.1-10.1.4"),
    ("10.1", "Mac OS X 10.1.3"): ("agregado", "10.1-sys-10.1.1-10.1.4"),
    ("10.1", "Mac OS X 10.1.4"): ("agregado", "10.1-sys-10.1.1-10.1.4"),
    ("10.1", "Mac OS X 10.1.5 Combo"): ("yaml", "10.1-sys-combo-10.1.5"),
    ("10.1", "Networking Update 1.0"): ("yaml", "10.1-sys-netupd-1.0"),
    ("10.1", "Security Update 7-18-02 for v10.1"): ("yaml", "10.1-sec-7-18-02-v10.1"),
    ("10.1", "Security Update 7-18-02 (genérico)"): ("yaml", "10.1-sec-7-18-02"),
    ("10.1", "Security Update July 2002"): ("yaml", "10.1-sec-july-2002"),
    ("10.1", "Security Update 2002-08-02"): ("yaml", "10.1-sec-2002-08-02"),
    ("10.1", "Security Update 2002-08-20"): ("yaml", "10.1-sec-2002-08-20"),
    ("10.1", "Security Update 2004-01-26 (10.1.5)"): ("yaml", "10.1-sec-2004-01-26"),
    ("10.1", "AirPort 2.0.4"): ("yaml", "10.1-drv-airport-2.0.4"),
    ("10.1", "Java 1.3.1 Update 1"): ("yaml", "10.1-rt-java-1.3.1-u1"),
    ("10.1", "QuickTime 6.3.1"): ("yaml", "10.1-app-qt-6.3.1"),
    ("10.1", "Internet Explorer 5.2.3"): ("yaml", "10.1-app-ie-5.2.3"),
    ("10.1", "iTunes 2.0.4"): ("yaml", "10.1-app-itunes-2.0.4"),
    ("10.1", "iTunes 3.0"): ("yaml", "10.1-app-itunes-3.0"),
    ("10.1", "iPhoto 1.1.1"): ("agregado", "10.1-app-iphoto-dvd"),
    ("10.1", "Apple DVD Player 3.0.1"): ("agregado", "10.1-app-iphoto-dvd"),
    ("10.1", "Mac OS 9.2.2 Update"): ("yaml", "10.1-sys-os922-classic"),
    ("10.1", "Open Firmware Password 1.0.2"): _novo(
        "10.1-kb-fw-open-firmware-password-1.0.2", "Drivers e Firmwares", "CONDICIONAL"),
    # ---- 10.2 Jaguar ------------------------------------------------------------
    ("10.2", "Mac OS X 10.2 G3/G4"): ("yaml", "10.2-sys-base"),
    ("10.2", "Mac OS X 10.2.1"): ("agregado", "10.2-sys-intermediarios"),
    ("10.2", "Mac OS X 10.2.2"): ("agregado", "10.2-sys-intermediarios"),
    ("10.2", "Mac OS X 10.2.3"): ("agregado", "10.2-sys-intermediarios"),
    ("10.2", "Mac OS X 10.2.4"): ("agregado", "10.2-sys-intermediarios"),
    ("10.2", "Mac OS X 10.2.5"): ("agregado", "10.2-sys-intermediarios"),
    ("10.2", "Mac OS X 10.2.6"): ("agregado", "10.2-sys-intermediarios"),
    ("10.2", "Mac OS X 10.2.7 G5"): ("agregado", "10.2-sys-base"),
    ("10.2", "Mac OS X 10.2.8 Combo Client PPC"): ("yaml", "10.2-sys-combo-10.2.8"),
    ("10.2", "Mac OS X 10.2.8 G5 Update"): ("agregado", "10.2-sys-combo-10.2.8"),
    ("10.2", "Mac OS X 10.2.8 Delta"): ("agregado", "10.2-sys-intermediarios"),
    ("10.2", "Security Update 2003-11-19"): ("yaml", "10.2-sec-2003-11-19"),
    ("10.2", "Security Update 2003-12-05"): ("yaml", "10.2-sec-2003-12-05"),
    ("10.2", "Security Update 2003-12-19"): ("agregado", "10.2-sec-2003-12-19-a-2004-04-05"),
    ("10.2", "Security Update 2004-01-26"): ("agregado", "10.2-sec-2003-12-19-a-2004-04-05"),
    ("10.2", "Security Update 2004-02-23"): ("yaml", "10.2-sec-2004-02-23"),
    ("10.2", "Security Update 2004-04-05"): ("agregado", "10.2-sec-2003-12-19-a-2004-04-05"),
    ("10.2", "Security Update 2004-05-03"): ("yaml", "10.2-sec-2004-05-03"),
    # Falta no YAML. A base documental manda instalar entre 2004-05-03 (ordem 6) e
    # 2004-06-07 (ordem 7): ordem 6.5 preserva a numeração do YAML.
    ("10.2", "Security Update 2004-05-24Jag"): _novo(
        "10.2-kb-sec-2004-05-24jag", "Segurança", "INSTALAR", ordem=6.5,
        arquivo="SecUpd2004-05-24Jag.dmg"),
    ("10.2", "Security Update 2004-06-07"): ("yaml", "10.2-sec-2004-06-07"),
    ("10.2", "Security Update 2004-08-09"): ("yaml", "10.2-sec-2004-08-09"),
    ("10.2", "Security Update 2004-09-07 Client"): ("yaml", "10.2-sec-2004-09-07"),
    ("10.2", "Security Update 2004-09-16 iChat"): ("yaml", "10.2-sec-2004-09-16"),
    ("10.2", "Security Update 2004-09-30 Client"): ("yaml", "10.2-sec-2004-09-30"),
    ("10.2", "Security Update 2004-12-02Jag"): ("yaml", "10.2-sec-2004-12-02"),
    ("10.2", "Security Update 2005-001 Client"): ("yaml", "10.2-sec-2005-001"),
    ("10.2", "Java 1.4.1 Update 1"): ("yaml", "10.2-rt-java-1.4.1-u1"),
    ("10.2", "QuickTime 6.5.3"): ("yaml", "10.2-app-qt-6.5.3"),
    ("10.2", "Safari 1.0.3 Update"): ("yaml", "10.2-app-safari-1.0.3"),
    # O 1.3.3 e o 1.3.4 são arquivos diferentes: dois itens no YAML; a entrada fica no 1.3.3.
    ("10.2", "Bluetooth Software 1.3.3 + Update 1.3.4"): ("yaml", "10.2-drv-bluetooth-1.3.3"),
    ("10.2", "iCal 1.5.5 / iSync 1.5"): ("yaml", "10.2-app-ical-isync"),
    ("10.2", "iSync Security Update 2005-004"): ("agregado", "10.2-app-ical-isync"),
    ("10.2", "Apple Remote Desktop Client 1.2.4"): _novo(
        "10.2-kb-app-ard-client-1.2.4", "Aplicativos", "CONDICIONAL"),
    # Dois updates diferentes: o driver e o firmware da NVIDIA são itens à parte no YAML.
    ("10.2", "Graphics Driver Update 1.0 / NVIDIA FCode Flasher 1.1"): ("yaml", "10.2-drv-graphics-1.0"),
    ("10.2", "CHUD Tools 3.5.2"): _novo(
        "10.2-kb-app-chud-tools-3.5.2", "Aplicativos", "CONDICIONAL"),
    ("10.2", "iPod Driver 3.1 / Updaters 2006"): _novo(
        "10.2-kb-drv-ipod-3.1", "Drivers e Firmwares", "CONDICIONAL"),
    # ---- 10.3 Panther -----------------------------------------------------------
    ("10.3", "Mac OS X 10.3 Client"): ("yaml", "10.3-sys-base"),
    ("10.3", "10.3.1"): ("agregado", "10.3-sys-10.3.1-10.3.8"),
    ("10.3", "10.3.2"): ("agregado", "10.3-sys-10.3.1-10.3.8"),
    ("10.3", "10.3.3"): ("agregado", "10.3-sys-10.3.1-10.3.8"),
    ("10.3", "10.3.4"): ("agregado", "10.3-sys-10.3.1-10.3.8"),
    ("10.3", "10.3.5"): ("agregado", "10.3-sys-10.3.1-10.3.8"),
    ("10.3", "10.3.6"): ("agregado", "10.3-sys-10.3.1-10.3.8"),
    ("10.3", "10.3.7"): ("agregado", "10.3-sys-10.3.1-10.3.8"),
    ("10.3", "10.3.8"): ("agregado", "10.3-sys-10.3.1-10.3.8"),
    ("10.3", "10.3.9 Combo Client PPC"): ("yaml", "10.3-sys-combo-10.3.9"),
    ("10.3", "Security Update 2003-12-19"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-01-26"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-02-23"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-04-05"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-05-03"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-05-24Pan"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-06-07"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-08-09"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-09-07"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-09-16 iChat"): ("yaml", "10.3-sec-2004-09-16"),
    ("10.3", "Security Update 2004-09-30"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2004-12-02"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2005-001"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2005-002"): ("yaml", "10.3-sec-2005-002-java"),
    ("10.3", "Security Update 2005-003"): ("agregado", "10.3-sec-pre-10.3.9"),
    ("10.3", "Security Update 2005-004"): ("yaml", "10.3-sec-2005-004"),
    ("10.3", "Security Update 2005-005"): ("yaml", "10.3-sec-2005-005"),
    ("10.3", "Security Update 2005-006"): ("yaml", "10.3-sec-2005-006"),
    ("10.3", "Security Update 2005-007"): ("yaml", "10.3-sec-2005-007"),
    ("10.3", "Security Update 2005-008"): ("yaml", "10.3-sec-2005-008"),
    # Mesmo update que o "Java Security Update (4.0)" (APPLE-SA-2005-09-13 e TN2110: 1.4.2_09).
    ("10.3", "Java Security Update 2005-09-13"): ("agregado", "10.3-rt-java-security-update-4.0"),
    ("10.3", "Security Update 2005-009"): ("yaml", "10.3-sec-2005-009"),
    ("10.3", "Security Update 2006-001"): ("yaml", "10.3-sec-2006-001"),
    ("10.3", "Security Update 2006-002"): ("yaml", "10.3-sec-2006-002"),
    ("10.3", "Security Update 2006-003"): ("yaml", "10.3-sec-2006-003"),
    ("10.3", "Security Update 2006-004"): ("yaml", "10.3-sec-2006-004"),
    ("10.3", "Security Update 2006-005"): ("yaml", "10.3-sec-2006-005"),
    ("10.3", "Security Update 2006-006"): ("yaml", "10.3-sec-2006-006"),
    ("10.3", "Security Update 2006-007"): ("yaml", "10.3-sec-2006-007"),
    ("10.3", "Security Update 2006-008"): (
        "fora_escopo", "Pertence ao 10.4 Tiger (KB: EXCLUIR — NÃO É PANTHER)."),
    ("10.3", "Security Update 2007-001"): ("yaml", "10.3-sec-2007-001"),
    ("10.3", "Security Update 2007-002"): ("yaml", "10.3-sec-2007-002"),
    ("10.3", "Security Update 2007-003"): ("yaml", "10.3-sec-2007-003"),
    ("10.3", "Security Update 2007-004 original"): ("yaml", "10.3-sec-2007-004-orig"),
    ("10.3", "Security Update 2007-004 v1.1"): ("yaml", "10.3-sec-2007-004-v1.1"),
    ("10.3", "Security Update 2007-005"): ("yaml", "10.3-sec-2007-005"),
    ("10.3", "Security Update 2007-006"): ("yaml", "10.3-sec-2007-006"),
    ("10.3", "Security Update 2007-007"): ("yaml", "10.3-sec-2007-007"),
    ("10.3", "Security Update 2007-008"): ("yaml", "10.3-sec-2007-008"),
    ("10.3", "Security Update 2007-009 / v1.1"): (
        "fora_escopo", "Pertence ao 10.4.11 / 10.5.1 (KB: EXCLUIR — NÃO É PANTHER)."),
    ("10.3", "Java 1.4.2"): _novo("10.3-kb-rt-java-1.4.2", "Java e Runtimes", "CONDICIONAL"),
    # docs/10.3_Panther.md: "Java 1.4.2 Update 2 ... Inclui Update 1 (1.4.2_05)".
    ("10.3", "Java 1.4.2 Update 1"): ("agregado", "10.3-rt-java-1.4.2-u2"),
    ("10.3", "Java 1.4.2 Update 2"): ("yaml", "10.3-rt-java-1.4.2-u2"),
    ("10.3", "Security Update 2005-002 (Java)"): ("yaml", "10.3-sec-2005-002-java"),
    ("10.3", "Java Security Update (4.0)"): ("yaml", "10.3-rt-java-security-update-4.0"),
    ("10.3", "Java for Mac OS X 10.3 Update 5"): ("yaml", "10.3-rt-java-10.3-u5"),
    ("10.3", "Safari 1.3.1"): ("yaml", "10.3-app-safari-1.3.1"),
    ("10.3", "Safari 1.3.2 Update"): ("yaml", "10.3-app-safari-1.3.2"),
    ("10.3", "QuickTime 7.5 for Panther"): ("yaml", "10.3-app-qt-7.5"),
    ("10.3", "iTunes 7.7.1"): ("yaml", "10.3-app-itunes-7.7.1"),
    ("10.3", "iPhoto 6.0.6"): ("yaml", "10.3-app-iphoto-6.0.6"),
    ("10.3", "AirPort 4.2"): ("yaml", "10.3-drv-airport-4.2"),
    ("10.3", "AirPort Extreme Driver Update 2005-001"): ("yaml", "10.3-drv-airport-2005-001"),
}

# Correção obrigatória do briefing (regra 4).
CORRECOES_DECISAO = {
    ("10.1", "Security Update July 2002"): (
        "PULAR — SUBSTITUÍDO",
        "Incorporado pelo Security Update 2002-08-02 (HISTORICO-DECISOES.md, Tabela 7 de "
        "Gerald W. Wilson); não instalar separadamente.",
    ),
}
ID_JULY_2002 = "10.1-sec-july-2002"


def normalizar_decisao_kb(texto: str) -> str | None:
    """Converte o rótulo livre da base documental para um dos 6 rótulos fechados."""
    t = (texto or "").strip().upper()
    if t.startswith("EXCLUIR"):
        return None  # "EXCLUIR — NÃO É PANTHER": fora da geração, não é Server
    if t.startswith("INSTALAR SE"):
        return "CONDICIONAL"
    if t.startswith("INSTALAR"):
        return "INSTALAR"
    if t.startswith("INCORPORADO NA SEQUÊNCIA") or t.startswith("PULAR — COMBO") \
            or t.startswith("PULAR — ANTERIOR AO COMBO") or t.startswith("PULAR NA INSTALAÇÃO") \
            or t.startswith("PULAR — INCORPORADO"):
        return "PULAR — COMBO"
    if t.startswith("INCORPORADO") or t.startswith("PULAR"):
        return "PULAR — SUBSTITUÍDO"
    if t.startswith("CONDICIONAL") or t.startswith("BASE ESPECÍFICA"):
        return "CONDICIONAL"
    if t.startswith("BUILD OEM") or t.startswith("JÁ INCLUÍDO"):
        return "HISTÓRICO"
    raise ValueError(f"decisão da base documental sem mapeamento: {texto!r}")


# --------------------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------------------
def vtuple(v: str) -> tuple:
    return tuple(int(x) for x in str(v).split("."))


def slug(texto: str) -> str:
    return re.sub(r"[^a-z0-9.]+", "-", str(texto).lower()).strip("-.")


def stem_arquivo(nome: str) -> str:
    return re.sub(r"\.(tar|pkg|mpkg|dmg|bin|zip|smi|iso)$", "", nome, flags=re.I)


def fmt_bytes(n) -> str:
    """12345678 -> '12.345.678' (separador de milhar brasileiro)."""
    return f"{int(n):,}".replace(",", ".")


def url_basename(url: str) -> str:
    return unquote(urlsplit(url).path.rsplit("/", 1)[-1])


def url_host(url: str | None) -> str | None:
    return urlsplit(url).hostname if url else None


RE_APPLE_ID = re.compile(r"/(z*\d{3}-\d{4,5})(?=[^\d]|$)")


def apple_id_da_url(url: str | None) -> str | None:
    if not url:
        return None
    m = RE_APPLE_ID.search(urlsplit(url).path)
    return m.group(1) if m else None


def sha256_arquivo(path: Path) -> str:
    """SHA-256 do conteúdo, com o fim de linha normalizado para LF.

    O git entrega estes arquivos de texto com CRLF no Windows e LF no Mac e no Linux. Sem a
    normalização, regenerar o catálogo em outro sistema mudaria fontes_sha256 sem que nenhuma
    fonte tivesse mudado."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def registro_base() -> dict:
    """Ordem fixa dos campos de cada registro (JSON e CSV)."""
    return {
        "id": None, "os_codigo": None, "os_nome": None,
        "pasta_sistema": None, "pasta_categoria": None,
        "categoria": None, "categoria_original": None,
        "nome_oficial": None, "arquivo_esperado": None,
        "arquivo_destino": None, "caminho_relativo": None,
        "versao": None, "arquitetura": None, "compat_min": None, "compat_max": None,
        "decisao": None, "ordem_rota_limpa": None,
        "pre_requisitos": [], "substituido_por": None, "relacionado_a": None, "repetido_de": None,
        "fonte_url": None, "host": None, "status_link": None,
        "tipo_fonte": None, "url_download": None, "host_download": None, "download_direto": False,
        "tamanho_bytes": None, "sha256": None, "sha1": None, "sha1_origem": None,
        "apple_id": None, "link_dist": None, "mirror_colecao": None, "mirror_verificado_em": None,
        "mirror_notas": None, "fonte_url_original": None, "status_link_original": None,
        "link_oficial_referencia": None, "link_oficial_verificado_em": None, "origem": None, "fontes_cruzadas": [], "referencias_kb": [],
        "status_auditoria": None, "notas": None, "descricao": None,
    }


# --------------------------------------------------------------------------------------
# Leitura das fontes
# --------------------------------------------------------------------------------------
class _LoaderTextoLiteral(yaml.SafeLoader):
    """SafeLoader que mantém datas como texto (ex.: build_ou_versao: 2004-09-16)."""


_LoaderTextoLiteral.yaml_implicit_resolvers = {
    k: [(tag, rx) for tag, rx in v if tag != "tag:yaml.org,2002:timestamp"]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def carregar_yaml() -> list[dict]:
    itens = []
    arquivos = sorted(CATALOG_DIR.glob("10.*_*.yaml"))
    if len(arquivos) != 6:
        raise SystemExit(f"ERRO: esperados 6 catálogos YAML, encontrados {len(arquivos)}")
    for path in arquivos:
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=_LoaderTextoLiteral)
        pacotes = data if isinstance(data, list) else (data or {}).get("pacotes") or []
        for idx, p in enumerate(pacotes):
            p = dict(p)
            p["_arquivo"] = path.name
            p["_idx"] = idx
            itens.append(p)
    return itens


def aplicar_descricoes(registros: list[dict]) -> list[str]:
    """Preenche "descricao" (o que é o update, em português) e devolve os erros do arquivo."""
    textos = yaml.safe_load(DESCRICOES_YAML.read_text(encoding="utf-8")) or {}
    usadas, erros = set(), []
    for r in registros:
        chaves = [k for k in textos if k == r["id"] or (k.endswith("*") and r["id"].startswith(k[:-1]))]
        if chaves:
            chave = max(chaves, key=len)
            usadas.add(chave)
            r["descricao"] = textos[chave]
        elif r["decisao"] != "EXCLUIR — SERVER":
            erros.append(f"item sem texto em {DESCRICOES_YAML.name}: {r['id']}")
    return erros + [f"{DESCRICOES_YAML.name}: nenhum item usa a chave {k}" for k in textos if k not in usadas]


def carregar_swcdn() -> list[dict]:
    with SWCDN_CSV.open("r", encoding="utf-8-sig", newline="") as fh:
        linhas = list(csv.DictReader(fh, delimiter=";"))
    for idx, r in enumerate(linhas):
        r["_idx"] = idx
    return linhas


def carregar_kb() -> list[dict]:
    data = json.loads(KB_JSON.read_text(encoding="utf-8"))
    pacotes = data["packages"]
    for idx, p in enumerate(pacotes):
        p["_idx"] = idx
        p["_os"] = OS_POR_NOME[p["system"]]
    return pacotes


# --------------------------------------------------------------------------------------
# Construção
# --------------------------------------------------------------------------------------
def montar_yaml(itens_yaml: list[dict], swcdn_por_url: dict) -> list[dict]:
    registros = []
    for p in itens_yaml:
        os_ = p["id"].split("-", 1)[0]
        if OS_NOME.get(os_) != p.get("os_version"):
            raise SystemExit(f"ERRO: {p['id']} com os_version {p.get('os_version')!r}")
        r = registro_base()
        url = p.get("fonte_url")
        sw = swcdn_por_url.get(url) if url else None
        categoria = YAML_CATEGORIA_POR_ID.get(p["id"]) or YAML_CATEGORIA[p["categoria"]]
        # SHA-1 publicado nas notas do YAML (só quando há exatamente um).
        sha1s = {h.lower() for h in RE_SHA1_NOTAS.findall(p.get("notas") or "")}
        sha1 = sha1s.pop() if len(sha1s) == 1 else None
        r.update({
            "id": p["id"],
            "os_codigo": os_,
            "categoria": categoria,
            "categoria_original": p["categoria"],
            "nome_oficial": p.get("nome_oficial"),
            "arquivo_esperado": p.get("arquivo_esperado"),
            "versao": p.get("build_ou_versao"),
            "arquitetura": sw["Arquitetura"] if sw else "PPC",
            "compat_min": sw["macOS_min"] if sw else os_,
            "compat_max": sw["macOS_max"] if sw else os_,
            "decisao": p.get("decisao"),
            "ordem_rota_limpa": p.get("ordem_rota_limpa"),
            "pre_requisitos": list(p.get("pre_requisitos") or []),
            "substituido_por": p.get("substituido_por"),
            "relacionado_a": p.get("relacionado_a"),
            "fonte_url": url,
            "status_link": p.get("status_link"),
            "tamanho_bytes": p.get("tamanho_bytes"),
            "sha256": p.get("sha256"),
            "sha1": sha1,
            "sha1_origem": "notas_yaml" if sha1 else None,
            "apple_id": sw["ID"] if sw else apple_id_da_url(url),
            "link_dist": sw["Link_DIST"] if sw else None,
            "origem": ORIGEM_YAML,
            "fontes_cruzadas": [ORIGEM_YAML] + ([ORIGEM_SWCDN] if sw else []),
            "status_auditoria": p.get("status_auditoria"),
            "notas": p.get("notas"),
            "_ordem_fonte": (p["_arquivo"], p["_idx"]),
        })
        registros.append(r)
    return registros


def montar_swcdn(linhas: list[dict], urls_yaml: set, ids_yaml: dict) -> tuple[list, list]:
    titulos = json.loads(TITULOS_JSON.read_text(encoding="utf-8"))
    registros, ignorados = [], []
    vistos_url, vistos_chave = set(), set()
    for s in linhas:
        url = s["Link"]
        chave = (s["ID"], s["Nome"])
        if url in SWCDN_FORA_ESCOPO:
            ignorados.append({"motivo": "fora_do_escopo", "id": s["ID"], "nome": s["Nome"],
                              "detalhe": SWCDN_FORA_ESCOPO[url]})
            continue
        if url in urls_yaml:
            ignorados.append({"motivo": "url_ja_no_yaml", "id": s["ID"], "nome": s["Nome"]})
            continue
        if url in vistos_url or chave in vistos_chave:
            ignorados.append({"motivo": "duplicado_no_csv", "id": s["ID"], "nome": s["Nome"]})
            continue
        vistos_url.add(url)
        vistos_chave.add(chave)
        os_ = s["macOS_min"]
        tipo = s["Tipo"]
        if s["Categoria"] == "Updates_de_Sistema" and tipo == "Runtime":
            categoria = "Java e Runtimes"
        elif s["ID"] in SWCDN_ILIFE:
            categoria = "iLife / iWork / Pro Apps"
        else:
            categoria = SWCDN_CATEGORIA[s["Categoria"]]
        nome = s["Nome"]
        id_ = f"{os_}-swcdn-{slug(s['ID'])}-{slug(stem_arquivo(nome))}"
        decisao, substituido_por, relacionado_a = "CONDICIONAL", None, None
        notas = [
            "Extra oficial do SWCDN verificado ao vivo (HTTP 200).",
            f"Compatibilidade declarada: {s['macOS_min']}–{s['macOS_max']} ({s['Arquitetura']}).",
            f"Categoria SWCDN: {s['Categoria']} / {tipo}.",
        ]
        if (nome, os_) in SWCDN_DELTAS:
            decisao = "PULAR — COMBO"
            substituido_por = relacionado_a = SWCDN_DELTAS[(nome, os_)]
            notas.append(f"Delta/atualização intermediária: a rota limpa usa {substituido_por}.")
        elif (nome, os_) in SWCDN_VARIANTES:
            relacionado_a = SWCDN_VARIANTES[(nome, os_)]
            yref = ids_yaml[relacionado_a]
            notas.append(
                f"Variante alternativa no SWCDN (outro ID/URL, {fmt_bytes(s['Tamanho_Bytes'])} bytes) "
                f"de {relacionado_a} ({fmt_bytes(yref['tamanho_bytes'])} bytes); a rota limpa usa o "
                "registro do YAML. Mantida como redundância de preservação.")
        r = registro_base()
        r.update({
            "id": id_,
            "os_codigo": os_,
            "categoria": categoria,
            "categoria_original": f"{s['Categoria']} / {tipo}",
            "nome_oficial": titulos[id_],
            "arquivo_esperado": nome,
            "versao": s["Versao"],
            "arquitetura": s["Arquitetura"],
            "compat_min": s["macOS_min"],
            "compat_max": s["macOS_max"],
            "decisao": decisao,
            "ordem_rota_limpa": None,
            "pre_requisitos": [],
            "substituido_por": substituido_por,
            "relacionado_a": relacionado_a,
            "fonte_url": url,
            "status_link": s["Status_Link"],
            "tamanho_bytes": int(s["Tamanho_Bytes"]) if s["Tamanho_Bytes"] else None,
            "apple_id": s["ID"],
            "link_dist": s["Link_DIST"] or None,
            "origem": ORIGEM_SWCDN,
            "fontes_cruzadas": [ORIGEM_SWCDN],
            "status_auditoria": "PENDENTE",
            "notas": " ".join(notas),
            "_ordem_fonte": ("swcdn", s["_idx"]),
        })
        registros.append(r)
    return registros, ignorados


def montar_kb(pacotes: list[dict], ids_yaml: dict) -> tuple[list, dict]:
    registros = []
    relatorio = {"yaml": [], "agregado": [], "novo": [], "fora_escopo": [],
                 "divergencias": [], "correcoes": []}
    chaves = Counter((p["_os"], p["package"]) for p in pacotes)
    repetidas = [k for k, n in chaves.items() if n > 1]
    if repetidas:
        raise SystemExit(f"ERRO: chaves repetidas na base documental: {repetidas}")
    sem_mapa = [k for k in chaves if k not in KB_MAPA]
    sobrando = [k for k in KB_MAPA if k not in chaves]
    if sem_mapa or sobrando:
        raise SystemExit(f"ERRO: KB_MAPA desatualizado. Sem mapa: {sem_mapa}; "
                         f"chaves que não existem mais: {sobrando}")

    for p in pacotes:
        chave = (p["_os"], p["package"])
        tipo, alvo = KB_MAPA[chave]
        decisao_kb = normalizar_decisao_kb(p["decision"])
        if chave in CORRECOES_DECISAO:
            decisao_corrigida, motivo = CORRECOES_DECISAO[chave]
            relatorio["correcoes"].append({
                "kb": p["package"], "os": p["_os"], "decisao_original_kb": p["decision"],
                "decisao_final": decisao_corrigida, "motivo": motivo})
            decisao_kb = decisao_corrigida
        ref = f"{p['package']} [{p['target']}] — KB: {p['decision']}"

        if tipo in ("yaml", "agregado"):
            if alvo not in ids_yaml:
                raise SystemExit(f"ERRO: KB_MAPA aponta para id inexistente: {alvo}")
            yrec = ids_yaml[alvo]
            if yrec["os_codigo"] != p["_os"]:
                raise SystemExit(f"ERRO: KB {chave} mapeado para outra geração ({alvo})")
            yrec["referencias_kb"].append(ref)
            if ORIGEM_KB not in yrec["fontes_cruzadas"]:
                yrec["fontes_cruzadas"].append(ORIGEM_KB)
            relatorio[tipo].append({"kb": p["package"], "os": p["_os"], "id": alvo})
            if tipo == "yaml" and decisao_kb and decisao_kb != yrec["decisao"]:
                relatorio["divergencias"].append({
                    "id": alvo, "decisao_yaml": yrec["decisao"], "decisao_kb": decisao_kb,
                    "rotulo_kb": p["decision"], "prevalece": "yaml_core"})
            continue
        if tipo == "fora_escopo":
            relatorio["fora_escopo"].append({"kb": p["package"], "os": p["_os"], "motivo": alvo})
            continue

        spec = alvo
        if spec["decisao"] != decisao_kb:
            raise SystemExit(f"ERRO: decisão do item novo {spec['id']} ({spec['decisao']}) "
                             f"difere da base documental normalizada ({decisao_kb})")
        notas = [p["notes"].strip()] if p.get("notes") else []
        notas.append(f"Item da base documental (sem link de download); "
                     f"decisão original: '{p['decision']}'.")
        if spec["ordem"] is not None and spec["ordem"] != int(spec["ordem"]):
            notas.append(f"ordem_rota_limpa {spec['ordem']} = inserido entre os passos "
                         f"{int(spec['ordem'])} e {int(spec['ordem']) + 1} do YAML.")
        evid = p.get("evidence_status") or ""
        fontes = p.get("source_ids") or ""
        notas.append(f"Evidência: {evid}" + (f"; fontes: {fontes}." if fontes else "."))
        r = registro_base()
        r.update({
            "id": spec["id"],
            "os_codigo": p["_os"],
            "categoria": spec["categoria"],
            "categoria_original": p["category"],
            "nome_oficial": p["package"],
            "arquivo_esperado": spec["arquivo"],
            "versao": p.get("target"),
            "arquitetura": "PPC",
            "compat_min": p["_os"],
            "compat_max": p["_os"],
            "decisao": spec["decisao"],
            "ordem_rota_limpa": spec["ordem"],
            "pre_requisitos": [p["prerequisite"]] if p.get("prerequisite") else [],
            "substituido_por": spec["substituido_por"],
            "fonte_url": None,
            "status_link": "PENDENTE_BUSCA",
            "origem": ORIGEM_KB,
            "fontes_cruzadas": [ORIGEM_KB],
            "referencias_kb": [ref],
            "status_auditoria": "CONFIRMADO_DOC",
            "notas": " ".join(notas),
            "_ordem_fonte": ("kb", p["_idx"]),
        })
        registros.append(r)
        relatorio["novo"].append({"kb": p["package"], "os": p["_os"], "id": spec["id"]})
    return registros, relatorio


def host_mirror_valido(host: str | None) -> bool:
    return bool(host) and any(host == h or host.endswith("." + h) for h in HOSTS_MIRROR)


def tem_link_apple(r: dict) -> bool:
    return bool(r["fonte_url"] and r["status_link"] == "OK_200"
                and url_host(r["fonte_url"]) in HOSTS_OFICIAIS)


def carregar_oficiais() -> dict | None:
    if not OFICIAIS_JSON.is_file():
        return None
    return json.loads(OFICIAIS_JSON.read_text(encoding="utf-8"))


def aplicar_oficiais_fn(registros: list[dict], dados: dict | None) -> dict:
    """Preenche fonte_url com links oficiais Apple verificados, só onde o YAML não tinha
    link Apple OK_200. O valor anterior fica em fonte_url_original / status_link_original."""
    rel = {"usados": [], "recusados": []}
    if not dados:
        return rel
    por_id = {r["id"]: r for r in registros}
    for e in dados.get("links", []):
        url = e.get("url")
        alvo = por_id.get(e.get("alvo_id"))

        def recusar(motivo):
            rel["recusados"].append({"alvo_id": e.get("alvo_id"), "url": url, "motivo": motivo})

        if not alvo:
            recusar("alvo inexistente no catálogo")
        elif e.get("tipo_fonte") != TIPO_APPLE or url_host(url) not in HOSTS_OFICIAIS:
            recusar(f"não é host oficial Apple: {url_host(url)}")
        elif e.get("http_status") != 200 or not e.get("tamanho_bytes"):
            recusar("sem verificação HTTP 200 / tamanho")
        elif tem_link_apple(alvo):
            recusar("o item já tem link Apple OK_200 no YAML (nunca é substituído)")
        elif alvo["status_link_original"] is not None:
            recusar("o item já recebeu outro link oficial")
        elif alvo["decisao"] == "EXCLUIR — SERVER":
            recusar("item marcado EXCLUIR — SERVER")
        elif alvo["tamanho_bytes"] and alvo["tamanho_bytes"] != e["tamanho_bytes"]:
            recusar(f"tamanho {e['tamanho_bytes']} difere do catálogo ({alvo['tamanho_bytes']})")
        else:
            alvo["fonte_url_original"] = alvo["fonte_url"]
            alvo["status_link_original"] = alvo["status_link"]
            alvo["fonte_url"] = url
            alvo["status_link"] = "OK_200"
            alvo["tamanho_bytes"] = e["tamanho_bytes"]
            alvo["apple_id"] = alvo["apple_id"] or apple_id_da_url(url)
            alvo["link_oficial_referencia"] = e.get("referencia")
            alvo["link_oficial_verificado_em"] = e.get("verificado_em")
            alvo["fontes_cruzadas"].append("apple_oficial_verificado")
            rel["usados"].append({"id": alvo["id"], "arquivo": url_basename(url),
                                  "tamanho_bytes": e["tamanho_bytes"]})
    return rel


def carregar_mirrors() -> dict | None:
    if not MIRRORS_JSON.is_file():
        return None
    return json.loads(MIRRORS_JSON.read_text(encoding="utf-8"))


def montar_mirrors(registros: list[dict], dados: dict | None) -> tuple[list, dict]:
    """Liga cada mirror verificado ao seu item; cria os itens que só existem no mirror.

    Nunca substitui link oficial Apple: o mirror é recusado se o item já tem OK_200
    em host Apple, se o tamanho ou o SHA-1 divergem do que o catálogo documenta, ou
    se o item já recebeu outro mirror.
    """
    rel = {"usados": [], "novos": [], "recusados": []}
    if not dados:
        return [], rel
    por_id = {r["id"]: r for r in registros}
    novos = []

    def recusar(e, motivo):
        rel["recusados"].append({"arquivo": e.get("arquivo"), "alvo_id": e.get("alvo_id"),
                                 "url": e.get("url"), "motivo": motivo})

    for e in dados.get("mirrors", []):
        host = url_host(e.get("url"))
        if e.get("tipo_fonte") != TIPO_MIRROR or not host_mirror_valido(host):
            recusar(e, f"host fora da lista de mirrors verificados: {host}")
            continue
        if e.get("http_status") != 200 or not e.get("tamanho_bytes"):
            recusar(e, "sem verificação HTTP 200 / tamanho")
            continue
        spec = e.get("novo_item")
        if spec:
            if spec["id"] in por_id:
                recusar(e, f"id do item novo já existe: {spec['id']}")
                continue
            r = registro_base()
            r.update({
                "id": spec["id"], "os_codigo": spec["os_codigo"], "categoria": spec["categoria"],
                "categoria_original": "mirror", "nome_oficial": spec["nome_oficial"],
                "arquivo_esperado": e["arquivo"], "versao": spec.get("versao"),
                "arquitetura": "PPC", "compat_min": spec["os_codigo"],
                "compat_max": spec["os_codigo"], "decisao": spec["decisao"],
                "ordem_rota_limpa": None, "pre_requisitos": [],
                "relacionado_a": spec.get("relacionado_a"), "fonte_url": None,
                "status_link": "PENDENTE_BUSCA", "origem": ORIGEM_MIRROR,
                "fontes_cruzadas": [], "status_auditoria": "PENDENTE",
                "notas": spec.get("notas"), "_ordem_fonte": ("mirror", len(novos)),
            })
            novos.append(r)
            por_id[r["id"]] = r
            alvo = r
            rel["novos"].append({"id": r["id"], "arquivo": e["arquivo"], "host": host})
        else:
            alvo = por_id.get(e.get("alvo_id"))
            if not alvo:
                recusar(e, f"alvo inexistente no catálogo: {e.get('alvo_id')}")
                continue
        if tem_link_apple(alvo):
            recusar(e, "o item já tem link oficial Apple OK_200 (prioridade absoluta)")
            continue
        if alvo["decisao"] == "EXCLUIR — SERVER":
            recusar(e, "item marcado EXCLUIR — SERVER")
            continue
        if alvo.get("_mirror"):
            recusar(e, f"o item já recebeu outro mirror ({alvo['_mirror']['arquivo']})")
            continue
        if alvo["tamanho_bytes"] and alvo["tamanho_bytes"] != e["tamanho_bytes"]:
            recusar(e, f"tamanho {e['tamanho_bytes']} difere do catálogo ({alvo['tamanho_bytes']})")
            continue
        if alvo["sha1"] and e.get("sha1") and alvo["sha1"] != e["sha1"].lower():
            recusar(e, f"SHA-1 {e['sha1']} difere do documentado ({alvo['sha1']})")
            continue
        alvo["_mirror"] = e
        alvo["fontes_cruzadas"].append(ORIGEM_MIRROR)
        if not alvo["tamanho_bytes"]:
            alvo["tamanho_bytes"] = e["tamanho_bytes"]
        if not alvo["sha1"] and e.get("sha1"):
            alvo["sha1"] = e["sha1"].lower()
            alvo["sha1_origem"] = e.get("sha1_origem")
        rel["usados"].append({"id": alvo["id"], "arquivo": e["arquivo"], "host": host,
                              "colecao": e.get("colecao")})
    return novos, rel


LISTAS_ASSISTENTE = ROOT / "mac_antigo" / "AssistenteUpdates"


def sha1_das_listas(registros: list[dict]) -> tuple[int, list[str]]:
    """Leva ao catálogo o SHA-1 que as listas do Assistente (LISTA_10.x.sh) já têm.

    Essas listas são geradas por scripts/gerar_lista_pronta.py a partir dos pacotes de verdade,
    então o SHA-1 delas é do arquivo baixado e conferido. Só entra quando o item ainda não tem
    SHA-1 e o tamanho é o mesmo; SHA-1 diferente do que o catálogo já tem é erro.
    Devolve (quantos foram completados, erros)."""
    import shlex
    por_id = {r["id"]: r for r in registros}
    completados, erros = 0, []
    for lista in sorted(LISTAS_ASSISTENTE.glob("LISTA_10.*.sh")):
        for linha in lista.read_text(encoding="utf-8").splitlines():
            if not linha.startswith("  passo "):
                continue
            campos = shlex.split(linha)
            pid, tamanho, sha1 = campos[3], campos[7], campos[8].lower()
            r = por_id.get(pid)
            if not r or not sha1:
                continue
            if r.get("sha1"):
                if r["sha1"] != sha1:
                    erros.append(f"{lista.name}: SHA-1 de {pid} ({sha1}) difere do catálogo "
                                 f"({r['sha1']})")
                continue
            if not tamanho.isdigit() or int(tamanho) != r.get("tamanho_bytes"):
                continue
            r["sha1"] = sha1
            r["sha1_origem"] = "lista_assistente"
            completados += 1
    return completados, erros


def completar_campos(registros: list[dict]) -> None:
    for r in registros:
        os_ = r["os_codigo"]
        r["os_nome"] = OS_NOME[os_]
        r["pasta_sistema"] = PASTA_SISTEMA[os_]
        r["pasta_categoria"] = CATEGORIAS[r["categoria"]]
        r["host"] = url_host(r["fonte_url"])
        mirror = r.pop("_mirror", None)
        if r["decisao"] == "EXCLUIR — SERVER":
            pass
        elif tem_link_apple(r):  # prioridade absoluta para o link oficial Apple
            r["tipo_fonte"] = TIPO_APPLE
            r["url_download"] = r["fonte_url"]
        elif mirror:
            r["tipo_fonte"] = TIPO_MIRROR
            r["url_download"] = mirror["url"]
            r["mirror_colecao"] = mirror.get("colecao")
            r["mirror_verificado_em"] = mirror.get("verificado_em")
            r["mirror_notas"] = mirror.get("notas")
        r["host_download"] = url_host(r["url_download"])
        r["download_direto"] = bool(r["url_download"])
        if r["download_direto"]:
            r["arquivo_destino"] = url_basename(r["url_download"])

    # Nomes de arquivo repetidos na mesma pasta (o macOS não diferencia maiúsculas):
    # o item do YAML mantém o nome; os demais recebem o ID Apple como prefixo.
    grupos = defaultdict(list)
    for r in registros:
        if r["download_direto"]:
            grupos[(r["pasta_sistema"], r["pasta_categoria"], r["arquivo_destino"].lower())].append(r)
    for rs in grupos.values():
        if len(rs) < 2:
            continue
        yaml_rs = [r for r in rs if r["origem"] == ORIGEM_YAML]
        manter = yaml_rs[0] if len(yaml_rs) == 1 else None
        for r in rs:
            if r is not manter:
                prefixo = r["apple_id"] or slug(r["id"])
                r["arquivo_destino"] = f"{prefixo}_{r['arquivo_destino']}"
    for r in registros:
        if r["download_direto"]:
            r["caminho_relativo"] = f"{r['pasta_sistema']}/{r['pasta_categoria']}/{r['arquivo_destino']}"


def chave_ordenacao(r: dict):
    ordem = r["ordem_rota_limpa"]
    return (vtuple(r["os_codigo"]), 0 if ordem is not None else 1, ordem or 0,
            ORIGEM_RANK[r["origem"]], list(CATEGORIAS).index(r["categoria"]),
            r["_ordem_fonte"] if r["origem"] != ORIGEM_SWCDN else (r["nome_oficial"].lower(),),
            r["id"])


# --------------------------------------------------------------------------------------
# Validação
# --------------------------------------------------------------------------------------
def validar(registros, itens_yaml, linhas_swcdn, relatorio_kb) -> tuple[list, list, dict]:
    erros, avisos, checagens = [], [], {}
    por_id = {r["id"]: r for r in registros}

    ids = Counter(r["id"] for r in registros)
    dup_ids = [i for i, n in ids.items() if n > 1]
    if dup_ids:
        erros.append(f"ids duplicados: {dup_ids}")

    # Links de arquivo (OK_200 / acervo de preservação) não podem repetir. Páginas de
    # referência (support.apple.com etc.) em itens PENDENTE_BUSCA vêm verbatim do YAML
    # e podem ser compartilhadas por dois itens: viram aviso, não erro.
    urls = Counter(r["fonte_url"] for r in registros if r["fonte_url"])
    urls_arquivo = Counter()
    for r in registros:
        links = {r["url_download"]} if r["url_download"] else set()
        if r["fonte_url"] and r["status_link"] in ("OK_200", "ARQUIVO_PRESERVACAO"):
            links.add(r["fonte_url"])
        urls_arquivo.update(links)
    dup_urls = [u for u, n in urls_arquivo.items() if n > 1]
    if dup_urls:
        erros.append(f"URLs de download duplicadas: {dup_urls}")
    checagens["urls_download_duplicadas"] = len(dup_urls)
    for u, n in urls.items():
        if n > 1 and u not in urls_arquivo:
            quem = [r["id"] for r in registros if r["fonte_url"] == u]
            avisos.append(f"página de referência (não é download) repetida no YAML: {u} -> {quem}")

    caminhos = Counter(r["caminho_relativo"].lower() for r in registros if r["caminho_relativo"])
    dup_caminhos = [c for c, n in caminhos.items() if n > 1]
    if dup_caminhos:
        erros.append(f"caminhos de destino repetidos: {dup_caminhos}")
    checagens["caminhos_destino_duplicados"] = len(dup_caminhos)

    # 1) Os links OK_200 dos YAMLs, copiados verbatim e ainda OK_200.
    yaml_ok = {p["fonte_url"]: p["id"] for p in itens_yaml if p.get("status_link") == "OK_200"}
    preservados = 0
    for url, pid in yaml_ok.items():
        r = por_id.get(pid)
        if not r or r["fonte_url"] != url or r["status_link"] != "OK_200" \
                or r["tipo_fonte"] != TIPO_APPLE or r["url_download"] != url:
            erros.append(f"link OK_200 do YAML não preservado: {pid} -> {url}")
        else:
            preservados += 1
    checagens["yaml_ok200_preservados"] = f"{preservados}/{len(yaml_ok)}"

    # Todos os registros do YAML entraram, sem alteração de URL/decisão.
    sobre_ok200 = []
    for p in itens_yaml:
        r = por_id.get(p["id"])
        if not r:
            erros.append(f"item do YAML ausente: {p['id']}")
            continue
        acrescido = r["status_link_original"] is not None
        url_yaml = r["fonte_url_original"] if acrescido else r["fonte_url"]
        if url_yaml != p.get("fonte_url") or r["decisao"] != p.get("decisao"):
            erros.append(f"item do YAML alterado: {p['id']}")
        if acrescido and p.get("status_link") == "OK_200":
            sobre_ok200.append(p["id"])
    if sobre_ok200:
        erros.append(f"link oficial extra sobrescreveu OK_200 do YAML: {sobre_ok200}")
    checagens["links_oficiais_sobre_ok200_yaml"] = len(sobre_ok200)
    checagens["links_oficiais_adicionados"] = sum(1 for r in registros
                                                  if r["status_link_original"] is not None)

    # 2) Nenhum link do CSV SWCDN perdido: cada URL aparece exatamente uma vez.
    #    As linhas de SWCDN_FORA_ESCOPO são a exceção documentada: não podem aparecer.
    sw_urls = [s["Link"] for s in linhas_swcdn]
    fora = [u for u in sw_urls if u in SWCDN_FORA_ESCOPO]
    faltando = [u for u in sw_urls if u not in SWCDN_FORA_ESCOPO and urls.get(u, 0) != 1]
    if faltando:
        erros.append(f"links do CSV SWCDN perdidos/duplicados: {faltando}")
    voltaram = [u for u in fora if urls.get(u, 0)]
    if voltaram:
        erros.append(f"links do SWCDN fora do escopo voltaram ao catálogo: {voltaram}")
    checagens["swcdn_preservados"] = (f"{len(sw_urls) - len(faltando) - len(fora)}/{len(sw_urls)}"
                                      + (f" (+{len(fora)} fora do escopo, de propósito)" if fora else ""))

    # 3) Escopo: nada de Intel-only, Server ou pós-10.5 entre os downloads.
    intel, server, pos105 = [], [], []
    for r in registros:
        if r["os_codigo"] not in OS_NOME:
            pos105.append(r["id"])
        if r["compat_min"] and vtuple(r["compat_min"]) > (10, 5):
            pos105.append(r["id"])
        textos = [r["nome_oficial"] or "", r["arquivo_esperado"] or "",
                  url_basename(r["fonte_url"]) if r["fonte_url"] else "",
                  url_basename(r["url_download"]) if r["url_download"] else ""]
        if r["fonte_url"] or r["url_download"]:
            if any(RE_INTEL.search(t) for t in textos) or \
                    any(t.lower() in INTEL_FALSOS_UNIVERSAL for t in textos):
                intel.append(r["id"])
            if any(RE_SERVER.search(t) for t in textos):
                server.append(r["id"])
        elif any(RE_SERVER.search(t) for t in textos) and r["decisao"] != "EXCLUIR — SERVER":
            server.append(r["id"])
        if r["arquitetura"] not in ("PPC", "Universal"):
            intel.append(r["id"])
    for rotulo, lista in (("Intel-only", intel), ("Server", server), ("pós-10.5", pos105)):
        if lista:
            erros.append(f"pacotes {rotulo} no catálogo: {sorted(set(lista))}")
    checagens["intel_only"] = len(set(intel))
    checagens["server_com_download"] = len(set(server))
    checagens["pos_10_5"] = len(set(pos105))

    # 4) Rótulos fechados, categorias, referências.
    for r in registros:
        if r["decisao"] not in DECISOES:
            erros.append(f"{r['id']}: decisão fora do enum: {r['decisao']!r}")
        if r["categoria"] not in CATEGORIAS:
            erros.append(f"{r['id']}: categoria inválida: {r['categoria']!r}")
        for campo in ("substituido_por", "relacionado_a", "repetido_de"):
            alvo = r[campo]
            if alvo and alvo not in por_id:
                erros.append(f"{r['id']}: {campo} aponta para id inexistente: {alvo}")
        if r["status_link"] == "OK_200" and not r["fonte_url"]:
            erros.append(f"{r['id']}: OK_200 sem fonte_url")
        acrescido = r["status_link_original"] is not None
        url0 = r["fonte_url_original"] if acrescido else r["fonte_url"]
        st0 = r["status_link_original"] if acrescido else r["status_link"]
        if r["origem"] == ORIGEM_KB and (url0 or st0 != "PENDENTE_BUSCA"):
            erros.append(f"{r['id']}: item da base documental deve ter url null e PENDENTE_BUSCA")

    # 5) Correção obrigatória do Security Update July 2002 (10.1).
    july = por_id.get(ID_JULY_2002)
    if not july or july["decisao"] != "PULAR — SUBSTITUÍDO":
        erros.append("Security Update July 2002 (10.1) não está como PULAR — SUBSTITUÍDO")
    checagens["security_update_july_2002"] = july["decisao"] if july else None

    # 6) Mirrors: só em itens sem link oficial Apple e só nos hosts verificados.
    sobre_apple, host_ruim = [], []
    for r in registros:
        if r["tipo_fonte"] == TIPO_MIRROR:
            if tem_link_apple(r):
                sobre_apple.append(r["id"])
            if not host_mirror_valido(r["host_download"]):
                host_ruim.append(r["id"])
        elif r["tipo_fonte"] == TIPO_APPLE and r["host_download"] not in HOSTS_OFICIAIS:
            host_ruim.append(r["id"])
        elif r["tipo_fonte"] is None and r["url_download"]:
            host_ruim.append(r["id"])
    if sobre_apple:
        erros.append(f"mirror usado em item que tem link oficial Apple: {sobre_apple}")
    if host_ruim:
        erros.append(f"url_download em host não permitido: {host_ruim}")
    checagens["mirrors_sobre_link_apple"] = len(sobre_apple)
    checagens["downloads_host_nao_permitido"] = len(host_ruim)
    checagens["downloads_apple_oficial"] = sum(1 for r in registros if r["tipo_fonte"] == TIPO_APPLE)
    checagens["downloads_mirror_verificado"] = sum(1 for r in registros
                                                   if r["tipo_fonte"] == TIPO_MIRROR)

    checagens["kb_itens_novos"] = len(relatorio_kb["novo"])
    return erros, avisos, checagens


# --------------------------------------------------------------------------------------
# Saída
# --------------------------------------------------------------------------------------
CSV_LISTAS = ("pre_requisitos", "fontes_cruzadas", "referencias_kb")


def valor_csv(campo, valor):
    if campo in CSV_LISTAS:
        return " | ".join(valor or [])
    if isinstance(valor, bool):
        return "SIM" if valor else "NAO"
    if valor is None:
        return ""
    return str(valor)


def gerar_csv(registros: list[dict]) -> str:
    buf = io.StringIO()
    campos = list(registro_base().keys())
    w = csv.writer(buf, delimiter=";", lineterminator="\n")
    w.writerow(campos)
    for r in registros:
        w.writerow([valor_csv(c, r[c]) for c in campos])
    return "\ufeff" + buf.getvalue()


def contagens(registros: list[dict]) -> dict:
    dl = [r for r in registros if r["download_direto"]]
    por_versao = {}
    for v, _ in VERSOES:
        rs = [r for r in registros if r["os_codigo"] == v]
        rd = [r for r in rs if r["download_direto"]]
        ra = [r for r in rd if r["tipo_fonte"] == TIPO_APPLE]
        rm = [r for r in rd if r["tipo_fonte"] == TIPO_MIRROR]
        por_versao[OS_NOME[v]] = {
            "registros": len(rs),
            "download_direto": len(rd),
            "bytes_download_direto": sum(r["tamanho_bytes"] or 0 for r in rd),
            "apple_oficial": len(ra),
            "bytes_apple_oficial": sum(r["tamanho_bytes"] or 0 for r in ra),
            "mirror_verificado": len(rm),
            "bytes_mirror_verificado": sum(r["tamanho_bytes"] or 0 for r in rm),
            "sem_download_pendente_busca": sum(1 for r in rs if not r["download_direto"]
                                               and r["status_link"] == "PENDENTE_BUSCA"),
            "sem_download_arquivo_preservacao": sum(
                1 for r in rs if not r["download_direto"]
                and r["status_link"] == "ARQUIVO_PRESERVACAO"),
        }
    return {
        "registros": len(registros),
        "download_direto": len(dl),
        "bytes_download_direto": sum(r["tamanho_bytes"] or 0 for r in dl),
        "por_tipo_fonte": {t: {"arquivos": sum(1 for r in dl if r["tipo_fonte"] == t),
                               "bytes": sum(r["tamanho_bytes"] or 0 for r in dl
                                            if r["tipo_fonte"] == t)}
                           for t in (TIPO_APPLE, TIPO_MIRROR)},
        "por_origem": dict(Counter(r["origem"] for r in registros)),
        "por_status_link": dict(Counter(r["status_link"] for r in registros)),
        "por_decisao": {d: sum(1 for r in registros if r["decisao"] == d) for d in DECISOES},
        "por_categoria": {c: sum(1 for r in registros if r["categoria"] == c) for c in CATEGORIAS},
        "download_direto_por_categoria": {
            c: sum(1 for r in dl if r["categoria"] == c) for c in CATEGORIAS},
        "por_versao": por_versao,
    }


def montar_base(aplicar_oficiais: bool = True) -> dict:
    """Monta os registros das fontes principais + links oficiais extras (sem mirrors).
    Usado também por scripts/verify_mirrors.py e scripts/verify_apple_links.py."""
    itens_yaml = carregar_yaml()
    linhas_swcdn = carregar_swcdn()
    pacotes_kb = carregar_kb()

    swcdn_por_url = {}
    for s in linhas_swcdn:
        swcdn_por_url.setdefault(s["Link"], s)

    reg_yaml = montar_yaml(itens_yaml, swcdn_por_url)
    ids_yaml = {r["id"]: r for r in reg_yaml}
    urls_yaml = {r["fonte_url"] for r in reg_yaml if r["fonte_url"]}
    reg_swcdn, sw_ignorados = montar_swcdn(linhas_swcdn, urls_yaml, ids_yaml)
    reg_kb, rel_kb = montar_kb(pacotes_kb, ids_yaml)
    registros = reg_yaml + reg_kb + reg_swcdn
    dados_oficiais = carregar_oficiais() if aplicar_oficiais else None
    rel_oficiais = aplicar_oficiais_fn(registros, dados_oficiais)
    return {"itens_yaml": itens_yaml, "linhas_swcdn": linhas_swcdn, "pacotes_kb": pacotes_kb,
            "registros": registros, "reg_swcdn": reg_swcdn, "sw_ignorados": sw_ignorados,
            "rel_kb": rel_kb, "dados_oficiais": dados_oficiais, "rel_oficiais": rel_oficiais}


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--check", action="store_true", help="só valida; não grava os arquivos")
    args = ap.parse_args()

    base = montar_base()
    itens_yaml, linhas_swcdn, pacotes_kb = base["itens_yaml"], base["linhas_swcdn"], base["pacotes_kb"]
    reg_swcdn, sw_ignorados, rel_kb = base["reg_swcdn"], base["sw_ignorados"], base["rel_kb"]
    registros = base["registros"]
    dados_oficiais, rel_oficiais = base["dados_oficiais"], base["rel_oficiais"]

    dados_mirrors = carregar_mirrors()
    reg_mirror, rel_mirror = montar_mirrors(registros, dados_mirrors)
    registros = registros + reg_mirror
    por_id = {r["id"]: r for r in registros}
    for repetido, fica in REPETIDOS.items():
        por_id[repetido]["repetido_de"] = fica
        por_id[repetido]["notas"] = (f"{por_id[repetido]['notas'] or ''} Mesmos arquivos de {fica}, "
                                     "em outra embalagem (conferido abrindo os dois).").strip()
    completar_campos(registros)
    sha1_completados, erros_sha1 = sha1_das_listas(registros)
    erros_descricao = aplicar_descricoes(registros)
    registros.sort(key=chave_ordenacao)

    erros, avisos, checagens = validar(registros, itens_yaml, linhas_swcdn, rel_kb)
    erros += erros_descricao + erros_sha1
    checagens["itens_sem_descricao"] = len(erros_descricao)
    checagens["sha1_das_listas_do_assistente"] = sha1_completados

    for r in registros:
        r.pop("_ordem_fonte", None)

    fontes = {
        "catalog_yaml": {p.name: sha256_arquivo(p) for p in sorted(CATALOG_DIR.glob("10.*_*.yaml"))},
        "swcdn_csv": {SWCDN_CSV.name: sha256_arquivo(SWCDN_CSV)},
        "kb_json": {KB_JSON.name: sha256_arquivo(KB_JSON)},
    }
    if dados_oficiais is not None:
        fontes["links_oficiais_json"] = {OFICIAIS_JSON.name: sha256_arquivo(OFICIAIS_JSON)}
    if dados_mirrors is not None:
        fontes["mirrors_json"] = {MIRRORS_JSON.name: sha256_arquivo(MIRRORS_JSON)}
    meta = {
        "esquema": ESQUEMA,
        "titulo": "Catálogo unificado — Mac OS X 10.0 a 10.5 (Client PowerPC / Universal)",
        "gerado_por": "scripts/build_unified_catalog.py",
        "fontes_sha256": fontes,
        "regras": [
            "URLs copiadas literalmente das fontes; nenhuma URL inventada ou modificada.",
            "Um registro por URL (o YAML prevalece sobre o CSV SWCDN).",
            "Escopo: 10.0–10.5 Client PPC/Universal; sem Server, Intel-only ou pós-10.5.",
            "pasta_sistema = versão mínima do pacote (convenção dos YAMLs).",
            "arquivo_destino = nome servido pela Apple (fim da URL); se repetido na mesma "
            "pasta, recebe o ID Apple como prefixo.",
            "arquitetura 'PPC' em itens só do YAML/base documental = escopo Client PowerPC "
            "do catálogo; 'Universal' vem do CSV SWCDN.",
            "tipo_fonte 'apple_oficial' = OK_200 em host oficial Apple (prioridade absoluta); "
            "'mirror_verificado' = Archive.org/sdfox7 verificado (HTTP 200 + tamanho), usado "
            "apenas em itens sem link oficial Apple.",
            "fonte_url vem verbatim da fonte. Quando o YAML não tinha link Apple OK_200 e o "
            "link oficial foi achado e verificado (catalog/links_oficiais_verificados.json), "
            "fonte_url recebe esse link e o valor anterior fica em fonte_url_original / "
            "status_link_original. url_download é o link efetivo de download.",
            "sha1 vem das notas do YAML ou dos metadados do Archive.org (conferido contra o "
            "YAML quando os dois existem); o app confere o SHA-1 após baixar.",
            "download_direto = existe url_download e a decisão é diferente de EXCLUIR — SERVER.",
        ],
        "decisoes": DECISOES,
        "categorias": [{"categoria": c, "pasta": p} for c, p in CATEGORIAS.items()],
        "versoes": [{"os_codigo": v, "os_nome": OS_NOME[v], "pasta": PASTA_SISTEMA[v]}
                    for v, _ in VERSOES],
        "hosts_oficiais": list(HOSTS_OFICIAIS),
        "hosts_mirror_verificado": list(HOSTS_MIRROR),
        "contagens": contagens(registros),
        "validacao": {"erros": erros, "avisos": avisos, "checagens": checagens},
        "kb": {
            "pacotes_lidos": len(pacotes_kb),
            "ja_no_yaml": len(rel_kb["yaml"]),
            "agregados_no_yaml": len(rel_kb["agregado"]),
            "itens_novos": rel_kb["novo"],
            "fora_escopo": rel_kb["fora_escopo"],
            "correcoes": rel_kb["correcoes"],
            "divergencias_decisao_yaml_x_kb": rel_kb["divergencias"],
        },
        "swcdn": {
            "linhas_lidas": len(linhas_swcdn),
            "ja_no_yaml": sum(1 for i in sw_ignorados if i["motivo"] == "url_ja_no_yaml"),
            "extras_adicionados": len(reg_swcdn),
            "duplicados_ignorados": [i for i in sw_ignorados if i["motivo"] == "duplicado_no_csv"],
            "fora_do_escopo": [i for i in sw_ignorados if i["motivo"] == "fora_do_escopo"],
        },
        "links_oficiais_extras": {
            "arquivo": str(OFICIAIS_JSON.relative_to(ROOT)).replace("\\", "/")
            if dados_oficiais is not None else None,
            "verificado_em": (dados_oficiais or {}).get("verificado_em"),
            "entradas": len((dados_oficiais or {}).get("links", [])),
            "aplicados": rel_oficiais["usados"],
            "recusados_no_build": rel_oficiais["recusados"],
            "recusados_na_verificacao": (dados_oficiais or {}).get("recusados", []),
        },
        "mirrors": {
            "arquivo": str(MIRRORS_JSON.relative_to(ROOT)).replace("\\", "/")
            if dados_mirrors is not None else None,
            "verificado_em": (dados_mirrors or {}).get("verificado_em"),
            "entradas": len((dados_mirrors or {}).get("mirrors", [])),
            "usados": len(rel_mirror["usados"]),
            "itens_novos": rel_mirror["novos"],
            "recusados_no_build": rel_mirror["recusados"],
            "recusados_na_verificacao": (dados_mirrors or {}).get("recusados", []),
        },
    }
    saida = {"meta": meta, "itens": registros}

    # ---- Relatório no terminal --------------------------------------------------
    c = meta["contagens"]
    print("== Catálogo unificado — Mac OS X 10.0 a 10.5 (PPC) ==")
    print(f"YAML: {len(itens_yaml)} registros | SWCDN: {len(linhas_swcdn)} linhas "
          f"({meta['swcdn']['ja_no_yaml']} já no YAML, {len(reg_swcdn)} extras) | "
          f"Base documental: {len(pacotes_kb)} pacotes ({len(rel_kb['yaml'])} já no YAML, "
          f"{len(rel_kb['agregado'])} agregados, {len(rel_kb['novo'])} novos, "
          f"{len(rel_kb['fora_escopo'])} fora de escopo)")
    print(f"Total: {c['registros']} registros | download direto: {c['download_direto']} arquivos "
          f"({c['bytes_download_direto'] / 1e9:.2f} GB)")
    print("Por origem:", c["por_origem"])
    print("Por status_link:", c["por_status_link"])
    print("Por decisão:", c["por_decisao"])
    print(f"Links oficiais extras: {meta['links_oficiais_extras']['entradas']} verificados, "
          f"{len(rel_oficiais['usados'])} aplicados, {len(rel_oficiais['recusados'])} recusados no build")
    print(f"Mirrors: {meta['mirrors']['entradas']} verificados, {meta['mirrors']['usados']} usados, "
          f"{len(rel_mirror['novos'])} itens novos, {len(rel_mirror['recusados'])} recusados no build, "
          f"{len(meta['mirrors']['recusados_na_verificacao'])} recusados na verificação")
    print(f"  {'versão':<14} {'registros':>9}  {'Apple oficial':>22}  {'mirror verificado':>22}  "
          f"{'total':>22}  sem link")
    for nome, v in c["por_versao"].items():
        print(f"  {nome:<14} {v['registros']:>9}  "
              f"{v['apple_oficial']:>4} ({v['bytes_apple_oficial'] / 1e6:9.1f} MB)  "
              f"{v['mirror_verificado']:>4} ({v['bytes_mirror_verificado'] / 1e6:9.1f} MB)  "
              f"{v['download_direto']:>4} ({v['bytes_download_direto'] / 1e6:9.1f} MB)  "
              f"{v['sem_download_pendente_busca']:>3} + {v['sem_download_arquivo_preservacao']} preserv.")
    print("Checagens:", json.dumps(checagens, ensure_ascii=False))
    for a in avisos:
        print("AVISO:", a)
    for e in erros:
        print("ERRO:", e)
    if erros:
        print(f"\nFALHOU: {len(erros)} erro(s); nada foi gravado.")
        return 1

    if args.check:
        print("\nOK (--check): validação aprovada; nada foi gravado.")
        return 0

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8", newline="\n")
    OUT_CSV.write_text(gerar_csv(registros), encoding="utf-8", newline="")
    print(f"\nOK: gravados {OUT_JSON.relative_to(ROOT)} e {OUT_CSV.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
