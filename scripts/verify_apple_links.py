#!/usr/bin/env python3
"""Verifica links OFICIAIS da Apple encontrados fora dos YAMLs e grava
catalog/links_oficiais_verificados.json.

Uso típico: a URL original da Apple (download.info.apple.com, swcdn.apple.com,
appldnld.apple.com) de um item que nos YAMLs ainda está sem link (PENDENTE_BUSCA /
ARQUIVO_PRESERVACAO) foi achada numa fonte de referência (ex.: The Apple Wiki).
Nenhuma URL é inventada: cada uma vem da tabela abaixo, copiada da fonte citada.

Para cada link o script confere: item-alvo existe e não tem link Apple OK_200 nos
YAMLs; HTTP 200 no HEAD; conteúdo não-HTML; servidor final ainda em apple.com;
tamanho (Content-Length) igual ao do catálogo quando ele é conhecido. Não baixa o
arquivo inteiro (só HEAD e dois trechos de 512 bytes).

O build (scripts/build_unified_catalog.py) aplica estes links como fonte_url
oficial; o valor anterior do YAML fica em fonte_url_original / status_link_original.

Uso:
  python scripts/verify_apple_links.py            # requer internet; grava o JSON
  python scripts/verify_apple_links.py --check    # verifica e mostra, sem gravar
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_unified_catalog as buc  # noqa: E402
import verify_mirrors as vm  # noqa: E402

SAIDA = buc.OFICIAIS_JSON
APPLE_WIKI = "https://theapplewiki.com/wiki/Mac_Security_Updates"
ETAPA2_MEDIA = "docs/etapa2_links_prioridade_media.md"
ACERVO_2412 = "docs/acervo_rodada_2026-12-24.md"
MUSE_2412 = "docs/links_faltantes_muse_2026-12-24.md"
ACERVO_2512 = "docs/acervo_rodada_2026-12-25.md"

# (id do item, URL oficial Apple, página onde a URL foi encontrada)
LINKS = [
    ("10.1-sec-7-18-02-v10.1",
     "https://download.info.apple.com/Mac_OS_X/061-0094.20020719.E4K9m/SecUpd7-18-02forv.10.1.dmg.bin",
     APPLE_WIKI),
    ("10.1-sec-7-18-02",
     "https://download.info.apple.com/Mac_OS_X/061-0091.20020719.cfT6H/SecurityUpdate7-18-02.dmg.bin",
     APPLE_WIKI),
    ("10.1-sec-2002-08-02",
     "https://download.info.apple.com/Mac_OS_X/061-0118.20020802.3WsCx/2z/SecurityUpd2002-08-02.dmg.bin",
     APPLE_WIKI),
    ("10.1-sec-2002-08-20",
     "https://download.info.apple.com/Mac_OS_X/061-0145.20020820.xeWtg/2Z/SecurityUpd2002-08-20.dmg.bin",
     APPLE_WIKI),
    ("10.2-sec-2003-11-19",
     "https://download.info.apple.com/Mac_OS_X/061-0934.20031119.vbg89/2Z/SecurityUpd2003-11-19Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2004-05-03",
     "https://download.info.apple.com/Mac_OS_X/061-1217.20040503.BmkY5/2Z/SecUpd2004-05-03Jag.dmg",
     APPLE_WIKI),
    ("10.2-kb-sec-2004-05-24jag",
     "https://download.info.apple.com/Mac_OS_X/061-1279.20040521.MpyTg/2Z/SecUpd2004-05-24Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2004-06-07",
     "https://download.info.apple.com/Mac_OS_X/061-1291.20040607.SrtUF/2Z/SecUpd2004-06-07Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2004-08-09",
     "https://download.info.apple.com/Mac_OS_X/061-1353.20040809.jsc67/SecUpd2004-08-09Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2004-12-02",
     "https://download.info.apple.com/Mac_OS_X/061-1552.20041202.jGsU4/SecUpd2004-12-02Jag.dmg",
     APPLE_WIKI),
    ("10.1-sec-2004-01-26",
     "https://download.info.apple.com/Mac_OS_X/061-1041.20040126.Zxse4/2z/SecurityUpd2004-01-26P.dmg",
     APPLE_WIKI),
    ("10.2-sec-2003-12-05",
     "https://download.info.apple.com/Mac_OS_X/061-0935.20031205.cft4r/2Z/SecurityUpd2003-12-05Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2004-02-23",
     "https://download.info.apple.com/Mac_OS_X/061-1102.20040223.Clyt6/2Z/SecUpd2004-02-23Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2004-09-07",
     "https://download.info.apple.com/Mac_OS_X/061-1450.20040913.Zsp4k/SecUpd2004-09-07Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2004-09-16",
     "https://download.info.apple.com/Mac_OS_X/061-1465.20040916.TchJ2/SecUpd2004-09-16Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2004-09-30",
     "https://download.info.apple.com/Mac_OS_X/061-1476.20041001.CrtY2/SecUpd2004-09-30Jag.dmg",
     APPLE_WIKI),
    ("10.2-sec-2005-001",
     "https://download.info.apple.com/Mac_OS_X/061-1627.20050125.JagSec/SecUpd2005-001Jag.dmg",
     APPLE_WIKI),
    ("10.3-sec-2004-09-16",
     "https://download.info.apple.com/Mac_OS_X/061-1463.20040816.CMcTS/SecUpd2004-09-16Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2005-002-java",
     "https://download.info.apple.com/Mac_OS_X/061-1656.20050222.sup2n/SecUpd2005-002Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2005-005",
     "https://download.info.apple.com/Mac_OS_X/061-1784.20050503.Scr5t/SecUpd2005-005Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2005-008",
     "https://download.info.apple.com/Mac_OS_X/061-2058.20050921.sUPo8/SecUpd2005-008Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2005-009",
     "https://download.info.apple.com/Mac_OS_X/061-2205.20051115.PcsU09/SecUpd2005-009Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2006-002",
     "https://download.info.apple.com/Mac_OS_X/061-2405.20060313.pN2SCP/SecUpd2006-002Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2006-004",
     "https://download.info.apple.com/Mac_OS_X/061-2671.20060801.Sepc4/SecUpd2006-004Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2006-005",
     "https://download.info.apple.com/Mac_OS_X/061-2714.20060921.PnxpR/SecUpd2006-005Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2006-006",
     "https://download.info.apple.com/Mac_OS_X/061-2704.20060929.sXpn6/SecUpd2006-006Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2006-007",
     "https://download.info.apple.com/Mac_OS_X/061-2837.20061128.meixY/SecUpd2006-007Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2007-001",
     "https://download.info.apple.com/Mac_OS_X/061-3021.20070123.C7Io2/SecUpd2007-001Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2007-002",
     "https://download.info.apple.com/Mac_OS_X/061-3036.20070215.MNuy7/SecUpd2007-002Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2007-003",
     "https://download.info.apple.com/Mac_OS_X/061-2992.20070307.kjUi8/SecUpd2007-003Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2007-005",
     "https://download.info.apple.com/Mac_OS_X/061-3444.20070524.mqnc6/SecUpd2007-005Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2007-006",
     "https://download.info.apple.com/Mac_OS_X/061-3519.20070622.U87yh/SecUpd2007-006Pan.dmg",
     APPLE_WIKI),
    ("10.3-sec-2007-007",
     "https://download.info.apple.com/Mac_OS_X/061-3585.20070731.1c5G6/SecUpd2007-007Pan.dmg",
     APPLE_WIKI),
    ("10.2-kb-app-ard-client-1.2.4",
     "http://download.info.apple.com/Mac_OS_X/061-0989.20031216.Rda42/0Z/ARDClient124Update.dmg",
     "https://tweakers.net/downloads/5250/apple-remote-desktop-124.html"),
    # Etapa 2 — firmwares (URLs de docs/etapa2_links_prioridade_media.md, conferidas ao vivo
    # em 24/12/2026: tamanho e, nos .smi.bin, o nome do cabeçalho MacBinary).
    ("10.3-fw-pmg5-5.1.4",
     "https://download.info.apple.com/Mac_OS_X/061-0869.20031215.5g5G3/G5FirmwareUpdate.dmg",
     ETAPA2_MEDIA),
    ("10.3-fw-pmg5-late2004-1.0",
     "https://download.info.apple.com/Mac_OS_X/061-2212.20051114.pmg539/PMG5FirmwareUpdate10.3.dmg",
     ETAPA2_MEDIA),
    ("10.4-fw-pmg5-late2004-1.0",
     "https://download.info.apple.com/Mac_OS_X/061-2196.20051114.PMg543/PMG5FirmwareUpdate10.4.dmg",
     ETAPA2_MEDIA),
    ("10.0-fw-g4-agp-4.2.8",
     "http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/"
     "English-North_American/Macintosh/Power_Mac_G4/G4_FW_Update_4.2.8.smi.bin",
     ETAPA2_MEDIA),
    ("10.0-fw-g4-cube-4.1.9",
     "http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/"
     "English-North_American/Macintosh/G4_Cube/G4_Cube_FWUpdate_4.1.9.smi.bin",
     ETAPA2_MEDIA),
    ("10.0-fw-imac-slot-4.1.9",
     "http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/"
     "English-North_American/Macintosh/iMac/iMac_FWUpdate_4.1.9.smi.bin",
     ETAPA2_MEDIA),
    ("10.0-fw-imac-tray-1.2",
     "https://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/"
     "English-North_American/Macintosh/iMac/iMac_FirmwareUpdate_1.2.smi.bin",
     ETAPA2_MEDIA),
    ("10.0-fw-ibook-4.1.7",
     "http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/"
     "English-North_American/Macintosh/iBook/iBook_FWUpdate_4.1.7.smi.bin",
     ETAPA2_MEDIA),
    ("10.0-fw-powerbook-4.2.9",
     "http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/"
     "English-North_American/Macintosh/PowerBook/PBook_FWUpdate_4.2.9.smi.bin",
     ETAPA2_MEDIA),
    # Rodada de 24/12/2026 (docs/acervo_rodada_2026-12-24.md), conferida ao vivo: tamanho
    # igual ao do documento e, nos .dmg.bin, o nome no cabeçalho MacBinary.
    ("10.3-app-safari-1.3.1",
     "https://download.info.apple.com/Mac_OS_X/061-2039.20050829.SAfPth/SafariUpdate1.3.1.dmg",
     ACERVO_2412),
    ("10.1-app-dvdplayer-3.1.1",
     "https://download.info.apple.com/Mac_OS_X/062-9567.20020307/2z/DVDPlayerUpdate.dmg.bin",
     ACERVO_2412),
    ("10.2-sec-2003-03-03",
     "https://download.info.apple.com/Mac_OS_X/061-0481.20030303.SRty3/2Z/1024SecUpd2003-03-03.dmg.bin",
     ACERVO_2412),
    ("10.2-sec-2003-03-24",
     "https://download.info.apple.com/Mac_OS_X/061-0523.20030324.SrTy4/2Z/SecurityUpd2003-03-24.dmg.bin",
     ACERVO_2412),
    ("10.2-sec-2003-06-09",
     "https://download.info.apple.com/Mac_OS_X/061-0641.20030613.cj29t/2Z/SecurityUpd2003-06-09.dmg.bin",
     ACERVO_2412),
    ("10.2-sec-2003-07-14",
     "https://download.info.apple.com/Mac_OS_X/061-0687.20030714.j2dj4/2Z/SecurityUpd2003-07-14.dmg",
     ACERVO_2412),
    ("10.4-drv-airport-5.3.2",
     "https://download.info.apple.com/Mac_OS_X/061-4606.20080611.derfg/AirPortUtility.dmg",
     ACERVO_2412),
    ("10.5-drv-airport-5.3.2",
     "https://download.info.apple.com/Mac_OS_X/061-4614.20080611.vbh98/AirPortUtility_Leopard.dmg",
     ACERVO_2412),
    # docs/links_faltantes_muse_2026-12-24.md, conferidos ao vivo: tamanho igual ao documento.
    ("10.3-app-ical-1.5.5",
     "https://download.info.apple.com/Mac_OS_X/061-1576.20041210.Cal55/iCal155.dmg", MUSE_2412),
    ("10.2-drv-bluetooth-1.3.3",
     "https://download.info.apple.com/Mac_OS_X/061-0889.20031113.Vby87/2Z/BluetoothUpdate133.dmg",
     MUSE_2412),
    ("10.2-drv-bluetooth-1.3.4",
     "https://download.info.apple.com/Mac_OS_X/061-1065.20040216.Btth4/2Z/BluetoothUpdate134.dmg",
     MUSE_2412),
    ("10.2-drv-graphics-1.0",
     "https://download.info.apple.com/Mac_OS_X/061-1058.20040209.GDUte/GraphicsDriverUpd.dmg",
     MUSE_2412),
    ("10.2-fw-nvidia-fcode-1.1",
     "https://download.info.apple.com/Mac_OS_X/061-1139.20040308.pPmjy/2Z/NVidiaROMUpdate.dmg",
     MUSE_2412),
    # docs/acervo_rodada_2026-12-25.md, baixados por inteiro e conferidos.
    ("10.0-sec-websharing",
     "https://download.info.apple.com/Mac_OS_X/062-8454.20010720/2z/WebSharingUpdate.dmg.bin",
     ACERVO_2512),
    ("10.0-rt-mrj-2.2.5",
     "https://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/System/Java/MRJ_2.2.5.smi.bin",
     ACERVO_2512),
    ("10.1-sys-netupd-1.0",
     "https://download.info.apple.com/Mac_OS_X/082-0365.20020620/2z/NetworkingUpdate.dmg.bin",
     ACERVO_2512),
    ("10.1-rt-java-1.3.1-u1",
     "https://download.info.apple.com/Mac_OS_X/062-9520.20020221/2z/Java1.3.1Update1.dmg.bin",
     ACERVO_2512),
    ("10.1-kb-fw-open-firmware-password-1.0.2",
     "https://download.info.apple.com/Mac_OS_X/062-9138.20011220/us/Open_Firmware_Password.dmg.bin",
     ACERVO_2512),
    ("10.2-rt-java-1.4.1-u1",
     "https://download.info.apple.com/Mac_OS_X/061-0940.20031119.3498K/0Z/Java141Update1.dmg",
     ACERVO_2512),
    ("10.3-app-x11-base",
     "https://download.info.apple.com/Mac_OS_X/061-0859.20031027.WPr65/X11User.dmg",
     ACERVO_2512),
    ("10.3-rt-java-1.4.2-u1",
     "https://download.info.apple.com/Mac_OS_X/061-1106.20040810.jv141/Java142Update1.dmg",
     ACERVO_2512),
    ("10.3-rt-java-1.4.2-u2",
     "https://download.info.apple.com/Mac_OS_X/061-1424.20040923.JvVA2/Java142Update2.dmg",
     ACERVO_2512),
    ("10.3-rt-java3d-jai",
     "https://download.info.apple.com/Mac_OS_X/061-0992.20031217.vAAjD/Java3D_and_JAI.dmg",
     ACERVO_2512),
    ("10.3-drv-ethernet",
     "https://download.info.apple.com/Mac_OS_X/061-1546.20041123.FwEpA/EthernetUpdatePan.dmg",
     ACERVO_2512),
    ("10.3-drv-airport-2005-001",
     "https://download.info.apple.com/Mac_OS_X/061-2127.20051107.AptPth/AirPortPan2005-001.dmg",
     ACERVO_2512),
    ("10.4-drv-airport-5.4.2",
     "https://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/Mac_OS_X/downloads/061-6239.20090603.qs23E/AirPortUtility.dmg",
     ACERVO_2512),
    ("10.3-sys-dst-2007",
     "https://download.info.apple.com/Mac_OS_X/061-3040.20070215.qwU93/DSTUpdatePan-001.dmg",
     ACERVO_2512),
    ("10.3-app-ichat-av-2.1",
     "https://download.info.apple.com/Mac_OS_X/061-1221.20040426.EBled/iChatAV21.dmg",
     ACERVO_2512),
    ("10.1-app-qt-6.3.1",
     "https://download.info.apple.com/Mac_OS_X/061-1157.20040427.glve3/QuickTime631.dmg",
     ACERVO_2512),
    ("10.0-app-swupdate-1.3.1",
     "https://download.info.apple.com/Mac_OS_X/062-7962.20010416/1z/SoftwareUpdate131.dmg.bin",
     ACERVO_2512),
    # 2ª rodada de 25/12/2026: originais da Apple no lugar de cópias, e itens novos.
    ("10.3-app-qt-7.2",
     "http://appldnld.apple.com/QuickTime/061-2912.20070710.Fby76/QuickTime720.dmg",
     ACERVO_2512),
    ("10.5-app-qt-7.5.5",
     "http://appldnld.apple.com/QuickTime/061-4709.20080909.AqspI/QuickTime755_Leopard.dmg",
     ACERVO_2512),
    ("10.2-mirror-drv-ethernet-10.2.8",
     "https://download.info.apple.com/Mac_OS_X/061-1548.20041123ewjag/EthernetUpdateJag.dmg",
     ACERVO_2512),
    ("10.2-sec-2003-12-19-a-2004-04-05",
     "https://download.info.apple.com/Mac_OS_X/061-0985.20031219.cplk8/2Z/SecurityUpd2003-12-19Jag.dmg",
     ACERVO_2512),
    ("10.3-drv-airport-4.2",
     "https://download.info.apple.com/Mac_OS_X/061-1599.20050713.Aprt42/AirPortSW42.dmg",
     ACERVO_2512),
    ("10.3-rt-java-10.3.9-fix",
     "https://download.info.apple.com/Mac_OS_X/061-1775.20050421.JvOS39/JavaUpdateMacOSXv10.3.9.dmg",
     ACERVO_2512),
    ("10.3-app-safari-1.3.2",
     "https://download.info.apple.com/Mac_OS_X/061-2246.20060111.SfrPnt/SafariUpdate1.3.2.dmg",
     ACERVO_2512),
    ("10.2-mirror-app-itunes-6.0.5",
     "http://appldnld.apple.com/iTunes6/Mac/061-2470.20060628.NaesT/iTunes6.0.5.dmg",
     ACERVO_2512),
    ("10.3-app-qt-7.5",
     "http://appldnld.apple.com/QuickTime/061-4450.20080609.Vftr4/QuickTime75_Panther.dmg",
     ACERVO_2512),
    ("10.1-mirror-drv-airport-3.0.4",
     "https://download.info.apple.com/Mac_OS_X/061-0555.20030423.d4w33/2Z/AirPort30410.1.5.dmg.bin",
     ACERVO_2512),
    ("10.3-drv-airport-4.0.1",
     "https://download.info.apple.com/Mac_OS_X/061-1359.20040825.Ptrfg/AirPortExpress4.0.1.dmg",
     ACERVO_2512),
    ("10.3-fw-superdrive-2.0",
     "https://download.info.apple.com/Mac_OS_X/061-2556.20060531.SDVFW/SuperDriveFWUv2.0.dmg",
     ACERVO_2512),
    ("10.0-fw-powerbook-4.1.8",
     "https://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/PowerBook/PBook_FWUpdate_4.1.8.smi.bin",
     ACERVO_2512),
    ("10.3-app-qt-7.4.5",
     "http://appldnld.apple.com/QuickTime/061-4330.20080402.bgt5W/QuickTime745Panther.dmg",
     ACERVO_2512),
    ("10.3-app-pro-support-2.1",
     "http://appldnld.apple.com/ProApps/061-1270.20040723.PrKT2/ProRuntime.dmg",
     ACERVO_2512),
    ("10.5-fw-keyboard-aluminum-1.1",
     "https://updates.cdn-apple.com/2019/cert/041-87757-20191017-0dd03310-a171-4ee2-8d82-b0df1fb3fc16/AlKybdFirmwareUpdate.dmg",
     ACERVO_2512),
    ("10.5-fw-keyboard-wireless-2009-1.0",
     "https://updates.cdn-apple.com/2019/cert/041-87809-20191017-6ee067c4-5369-4075-bc88-f1cfb623f02b/WirelessKybdFirmwareUpdate.dmg",
     ACERVO_2512),
]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--check", action="store_true", help="verifica e mostra, sem gravar")
    args = ap.parse_args()

    # Base SEM os links oficiais extras, para conferir o estado original dos YAMLs.
    base = {r["id"]: r for r in buc.montar_base(aplicar_oficiais=False)["registros"]}
    hoje = dt.date.today().isoformat()
    links, recusados = [], []

    def recusar(alvo, url, motivo):
        recusados.append({"alvo_id": alvo, "url": url, "motivo": motivo})
        print(f"  [RECUSADO] {alvo}: {motivo}")

    print("== Links oficiais Apple fora dos YAMLs")
    try:
        for alvo, url, referencia in LINKS:
            host = urlsplit(url).hostname
            rec = base.get(alvo)
            if not rec:
                recusar(alvo, url, "item-alvo não existe no catálogo")
                continue
            if host not in buc.HOSTS_OFICIAIS:
                recusar(alvo, url, f"host não é oficial Apple: {host}")
                continue
            if buc.tem_link_apple(rec):
                recusar(alvo, url, "o item já tem link oficial Apple OK_200 no YAML")
                continue
            if rec["decisao"] == "EXCLUIR — SERVER":
                recusar(alvo, url, "item marcado EXCLUIR — SERVER")
                continue
            info = vm.checar_http(url)
            if info["http_status"] != 200:
                recusar(alvo, url, f"HTTP {info['http_status']}")
                continue
            if "text/html" in info["content_type"] or info.get("inicio_html"):
                recusar(alvo, url, "o servidor devolve HTML, não o arquivo")
                continue
            if vm.dominio_base(info["host_final"] or "") not in ("apple.com", "cdn-apple.com"):
                recusar(alvo, url, f"redireciona para fora da Apple ({info['host_final']})")
                continue
            tam = info["tamanho_http"]
            if not tam:
                recusar(alvo, url, "sem Content-Length")
                continue
            if rec["tamanho_bytes"] and rec["tamanho_bytes"] != tam:
                recusar(alvo, url, f"tamanho {tam} difere do catálogo ({rec['tamanho_bytes']})")
                continue
            links.append({
                "alvo_id": alvo, "url": url, "host": host, "arquivo": buc.url_basename(url),
                "tipo_fonte": buc.TIPO_APPLE, "http_status": 200,
                "content_type": info["content_type"], "host_final": info["host_final"],
                "tamanho_bytes": tam, "aceita_range": info.get("aceita_range"),
                "assinatura": info.get("assinatura"), "referencia": referencia,
                "verificado_em": hoje,
            })
            print(f"  [OK] {alvo:<28} {buc.url_basename(url):<36} {tam:>11,} bytes  "
                  f"range={'sim' if info.get('aceita_range') else 'não'}  {info.get('assinatura') or ''}")
    except vm.ErroRede as e:
        print(f"\nERRO DE REDE: {e}\nNada foi gravado (o arquivo anterior foi mantido).")
        return 2

    dados = {
        "esquema": "1.0",
        "gerado_por": "scripts/verify_apple_links.py",
        "verificado_em": hoje,
        "criterios": [
            "Só URLs em host oficial Apple, copiadas da página de referência indicada.",
            "Só para itens sem link Apple OK_200 nos YAMLs (os 49 originais nunca mudam).",
            "HTTP 200 no HEAD, conteúdo não-HTML, servidor final em apple.com e tamanho "
            "igual ao do catálogo quando conhecido.",
            "Nenhum arquivo foi baixado por inteiro: só HEAD e dois trechos de 512 bytes.",
        ],
        "links": links,
        "recusados": recusados,
    }
    print(f"\nResumo: {len(links)} links oficiais verificados, {len(recusados)} recusados.")
    if args.check:
        print("(--check) nada foi gravado.")
        return 0
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
                     newline="\n")
    print(f"Gravado {SAIDA.relative_to(buc.ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
