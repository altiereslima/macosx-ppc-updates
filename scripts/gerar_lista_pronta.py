"""Gera a lista pronta que vai dentro do Assistente (mac_antigo/AssistenteUpdates/LISTA_<versão>.sh).

Com ela, o Assistente funciona no Mac antigo sem passar pelo Mac novo: a pessoa escolhe a pasta
dos updates dela, e o que o catálogo manda sempre instalar (Combo e segurança), se faltar, é
baixado da Apple.

A ordem sai dos pacotes de verdade, não dos nomes: antes de rodar, baixe com o app todos os
updates da versão para uma pasta.

    python scripts/gerar_lista_pronta.py 10.4 E:/pasta_com_os_updates
    python scripts/gerar_lista_pronta.py 10.4 --so-o-motor    # mudou só o app/instalador.py

Regras:
  * a ordem é a do Ver o Que Instalar com tudo presente;
  * pacote dispensado por um mais novo também entra, com `se_falta`: só é instalado se o mais
    novo não estiver na pasta. Vem antes do primeiro da rota que traz algum arquivo mais novo;
  * só baixa de onde o Mac antigo alcança (ver `_http`). O SHA-1 é o do arquivo analisado aqui;
  * opcional que dá para baixar é oferecido, mas só vem se a pessoa marcar.
"""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))

import baixador_macosx_ppc as app  # noqa: E402
import instalador  # noqa: E402
import rota_limpa as rl  # noqa: E402

# O programa que cada update atualiza: (caminho, família, versão em que fica, exige o programa?).
# Lido da verificação do próprio pacote (.dist, InstallationCheck) ou, nos que não conferem, do
# programa que os arquivos dele alteram. Sem o programa, o update não aparece na lista; com a
# versão final já no disco, conta como feito. O iTunes não exige nada, mas o DVD do iLife põe uma
# versão antiga por cima: por isso vale a versão que está no disco.
# Família "6.0.5" = do 6.0.5 em diante, dentro do 6. Vários caminhos com | : basta um.
# A versão final é a que está gravada no programa de dentro do pacote, que nem sempre é a do nome:
# o SoundtrackPro103Update deixa o programa se dizendo 1.0.2 (aí fica vazia, e vale o recibo).
_A = "/Applications/"
PROGRAMAS = {
    "10.4-sys-x11-1.1.3": ("/Library/Receipts/X11User.pkg", "10", "", 1),
    "10.4-swcdn-061-3508-frontrowupdate1.3.1":
        ("/System/Library/CoreServices/Front Row.app", "1", "1.3.1", 1),
    "10.4-app-itunes-9.2.1": (_A + "iTunes.app", "", "9.2.1", 0),
    # 10.3 Panther
    "10.3-app-itunes-7.7.1": (_A + "iTunes.app", "", "7.7.1", 0),
    "10.3-app-qt-7.4.5": (_A + "QuickTime Player.app", "", "7.4.5", 0),
    "10.3-app-qt-7.5": (_A + "QuickTime Player.app", "", "7.5", 0),
    "10.3-app-safari-1.3.1": (_A + "Safari.app", "", "1.3.1", 0),
    "10.3-app-safari-1.3.2": (_A + "Safari.app", "", "1.3.2", 0),
    "10.3-app-ical-1.5.5": (_A + "iCal.app", "", "1.5.5", 0),
    "10.3-app-isync-1.5": (_A + "iSync.app", "", "1.5", 0),
    "10.3-drv-airport-4.2": (_A + "Utilities/AirPort Admin Utility.app", "", "4.2", 0),
    "10.3-app-iphoto-6.0.6": (_A + "iPhoto.app", "6.0.5", "6.0.6", 1),
    "10.3-swcdn-061-1684-jampackupdate-101": ("/Library/Receipts/GarageBand_Jam_Pack.pkg", "", "", 1),
    "10.3-swcdn-061-1774-appleintermediatecodec":
        ("/Library/QuickTime/AppleIntermediateCodec.component", "1", "", 1),
    "10.3-swcdn-061-1787-qmastersrvcsupdate1.2.1":
        (_A + "Shake Qmaster.app|" + _A + "Compressor.app|" + _A + "DVD Studio Pro.app", "1", "", 1),
    "10.3-swcdn-061-1859-qmaster2.0.1":
        (_A + "Apple Qmaster.app|" + _A + "Apple Qadministrator.app", "2", "2.0.1", 1),
    # Os dois aceitam qualquer programa do Final Cut Studio.
    "10.3-swcdn-061-2412-proappsupdate2005-01":
        ("/Library/QuickTime/LiveType.component|/System/Library/PrivateFrameworks/LiveType.framework|"
         + _A + "Motion.app|/Library/QuickTime/DVCPROHDCodec.component|"
         "/System/Library/PrivateFrameworks/Helium.framework|"
         "/Library/QuickTime/FCP Uncompressed 422.component|/Library/Receipts/FxPlugSDK.pkg", "", "", 1),
    "10.3-swcdn-061-2052-proappsupdate2005-02":
        ("/Library/Receipts/ProAppsUpdate2005-01.pkg|" + _A + "Final Cut Express HD.app|"
         "/Library/QuickTime/LiveType.component|/System/Library/PrivateFrameworks/LiveType.framework|"
         + _A + "Motion.app|/System/Library/PrivateFrameworks/Helium.framework", "", "", 1),
    "10.3-drv-desktop-video-1.2.1":
        ("/Library/Receipts/FinalCutExpress.pkg|/Library/Receipts/FinalCutProHD4.5.pkg|"
         "/Library/Receipts/FinalCutProHDUpdate4.5.pkg|/Library/Receipts/FinalCutPro.pkg", "", "", 1),
    # 10.2 Jaguar
    "10.2-mirror-app-itunes-6.0.5": (_A + "iTunes.app", "", "6.0.5", 0),
    "10.2-app-qt-6.5.3": (_A + "QuickTime Player.app", "", "6.5.3", 0),
    # O arquivo é o Safari 1.0 (os updates de segurança o levam ao 1.0.3): só para quem não tem.
    "10.2-app-safari-1.0.3": (_A + "Safari.app", "", "1.0", 0),
    "10.2-kb-app-ard-client-1.2.4": ("/System/Library/CoreServices/ARD Agent.app", "1", "1.2.4", 1),
    # Vai do Shake3 para uma pasta nova (Shake3.01), por isso o que vale é o recibo.
    "10.2-swcdn-061-1729-shakeupdate3.01": (_A + "Shake3/shake.app", "3", "", 1),
    # 10.5 Leopard
    "10.5-app-itunes-10.6.3": (_A + "iTunes.app", "", "10.6.3", 0),
    "10.5-app-qt-7.7": (_A + "QuickTime Player.app", "", "7.7", 0),
    "10.5-app-safari-5.0.6": (_A + "Safari.app", "", "5.0.6", 0),
    "10.5-drv-airport-5.6.1": (_A + "Utilities/AirPort Utility.app", "", "5.6.1", 0),
    "10.5-drv-airport-5.3.2": (_A + "Utilities/AirPort Utility.app", "", "5.3.2", 0),
    "10.5-app-migration-1.1": (_A + "Utilities/Migration Assistant.app", "", "1.2.3", 0),
    "10.5-app-migration-assistant-1.0": (_A + "Utilities/Migration Assistant.app", "", "1.2.4", 0),
    "10.5-app-iwork-9.0.3": (_A + "iWork '09/Pages.app|" + _A + "iWork '09/Keynote.app|"
                             + _A + "iWork '09/Numbers.app", "", "", 1),
    "10.5-swcdn-061-5990-frontrowupdate2.1.7":
        ("/System/Library/CoreServices/Front Row.app", "2", "2.1.7", 1),
    "10.5-swcdn-041-88099-ilifeslideshow-11":
        (_A + "iPhoto.app|" + _A + "iMovie.app|" + _A + "iWeb.app", "", "", 1),
}
for _i in ("9.0.4", "9.0.5"):
    PROGRAMAS["10.5-app-iwork-" + _i] = PROGRAMAS["10.5-app-iwork-9.0.3"]
PROGRAMAS["10.5-swcdn-041-88099-ilifemediabrowser-215"] = PROGRAMAS["10.5-swcdn-041-88099-ilifeslideshow-11"]
# Pedaços do iTunes que a Apple entregava separados: entram junto com ele, sem aparecer na lista.
JUNTO = {"10.5-swcdn-zzzz041-88055-" + i: "10.5-app-itunes-10.6.3"
         for i in ("corefp1", "corefp", "applemobiledevicesupport", "ituneslibrary", "itunesaccess")}
PROGRAMAS.update({i: PROGRAMAS["10.5-app-itunes-10.6.3"] for i in JUNTO})
FORA_DA_LISTA = (
    # Só um índice, que chama outros pacotes da mesma pasta: não instala sozinho.
    "10.5-swcdn-041-85060-hp-printersupport", "10.5-swcdn-041-85101-canon-printersupport",
    # O mesmo Combo, 9 dias mais antigo (só muda o SystemVersion.plist). São 800 MB.
    "10.5-swcdn-zzz041-88057-macosxupdcombo10.5.8")
for _app, _familia, _updates in (
        ("iPhoto", 6, "061-2543-iphoto-604=6.0.4 061-2700-iphoto-605=6.0.5"),
        ("iPhoto", 7, "061-3866-iphoto-710=7.1.0 061-4492-iphoto-714=7.1.4 061-5569-iphoto-715=7.1.5"),
        ("iMovie HD", 6, "061-2459-imovie-602=6.0.2 061-2433-imovie-602combo=6.0.2 061-2748-imovie-603=6.0.3"),
        ("iMovie", 7, "061-3845-imovie-710=7.1.0 061-4953-imovie-714=7.1.4"),
        ("iDVD", 6, "061-3759-idvd-604=6.0.4"),
        ("iDVD", 7, "061-6152-idvd-704=7.0.4"),
        ("iDVD", "", "041-85059-idvdextracontent="),
        ("iWeb", 1, "061-2549-iweb-111=1.1.1 061-2577-iweb-112=1.1.2"),
        ("iWeb", 2, "061-4285-iweb-203=2.0.3 061-4806-iweb-204=2.0.4"),
        ("GarageBand", 3, "061-2386-garageband-302=3.0.2 061-2753-garageband-304=3.0.4"),
        ("GarageBand", 4, "061-4088-garageband-411=4.1.1 061-4293-garageband-412=4.1.2"),
        ("GarageBand", "", "061-5890-garagebandextracontent="),
        ("iWork '06/Keynote", 3, "061-2508-keynote3.0.1v2=3.0.1 061-2746-keynote3.0.2=3.0.2"),
        ("iWork '08/Keynote", 4, "061-5110-keynote-404=4.0.4"),
        ("iWork '06/Pages", 2, "061-2510-pages2.0.1v2=2.0.1 061-2744-pages2.0.2=2.0.2"),
        ("iWork '08/Pages", 3, "061-5112-pages-303=3.0.3"),
        ("Logic Pro", 7, "061-2087-logicpro711updater=7.1.1 061-2418-logicpro7.2.1=7.2.1 "
                         "061-2732-logicpro7.2.3=7.2.3"),
        ("Logic Pro", 8, "022-3851-logicpro8.0.2update=8.0.2 022-3851-logicstudio1contentupdate="),
        ("Logic Express", 7, "061-2089-logicexpress711updater=7.1.1 061-2420-logicexpress7.2.1=7.2.1 "
                             "061-2734-logicexpress7.2.3=7.2.3"),
        ("Logic Express", 8, "022-3856-logicexpress8.0.2update=8.0.2 022-3856-logicexpress8contentupdate="),
        ("Logic Node", 8, "022-3851-logicnode8.0.2update=8.0.2"),
        ("MainStage", 1, "061-4006-mainstageupdate1.0.2=1.0.2"),
        ("WaveBurner", 1, "022-3851-waveburner1.5.2update=1.5.2"),
        ("Final Cut Pro", 5, "022-3271-finalcutproupdate5.1.4=5.1.4"),
        ("Final Cut Pro", 6, "061-5825-finalcutpro6.0.5update=6.0.5"),
        ("Motion", 2, "061-2492-motionupdate2.1.2=2.1.2 061-2492-motionincentives="),
        ("Motion", 3, "061-3606-motion302update=3.0.2 061-5825-motion302presets="),
        ("Compressor", 2, "061-2638-compressorupdate2.3=2.3"),
        ("Compressor", 3, "061-5825-compressor3.0.5update=3.0.5"),
        ("Apple Qmaster", 2, "061-2640-qmasterupdate2.3=2.3"),
        ("Cinema Tools", 3, "061-2559-cinematoolsupdate3.1.2=3.1.2"),
        ("Cinema Tools", 4, "061-3767-cinematoolsupdate4.0.1=4.0.1"),
        ("DVD Studio Pro", 4, "061-2585-dvdstudiopro4.1.2update=4.1.2 061-3646-dvdstudiopro4.2.1update=4.2.1"),
        ("Soundtrack Pro", 1, "061-2528-soundtrackpropresets="),
        ("Soundtrack Pro", 2, "061-3772-soundtrackpro202update=2.0.2"),
        ("Color", 1, "061-5825-color1.0.4update=1.0.4"),
        ("Shake/shake", 4, "061-5825-shake4.1.1update=4.1.1"),
        ("Aperture", 1, "022-3732-aperture1.5.6update=1.5.6")):
    for _u in _updates.split():
        _id, _final = _u.split("=")
        PROGRAMAS["10.4-swcdn-" + _id] = (f"{_A}{_app}.app", str(_familia), _final, 1)
for _v, _app, _familia, _updates in (
        ("10.3", "iPhoto", 5, "061-1994-iphoto504=5.0.4"),
        ("10.3", "iMovie HD", 5, "061-1704-imoviehd502=5.0.2"),
        ("10.3", "iDVD", 5, "061-1702-idvd501update=5.0.1"),
        ("10.3", "GarageBand", 2, "061-1904-garageband-202=2.0.2"),
        ("10.3", "iWork/Pages", 1, "061-1739-pages1.0.2=1.0.2"),
        ("10.3", "iWork/Keynote", 2, "061-1820-keynote2.0.2=2.0.2"),
        ("10.3", "Logic Pro", 7, "061-1690-logicpro701updater=7.0.1"),
        ("10.3", "Logic Express", 7, "061-1689-logicexpress701updater=7.0.1"),
        ("10.3", "WaveBurner", "1.1", "061-2139-waveburner112=1.1.2"),
        ("10.3", "Motion", 1, "061-1691-motionupdate1.0.1=1.0.1 061-1692-motionregextras="),
        ("10.3", "Motion", 2, "061-2165-motion2.0.1=2.0.1"),
        ("10.3", "Compressor", 1, "061-1733-compressorupdate1.2.1=1.2.1"),
        ("10.3", "Compressor", 2, "061-1857-compressorupdate2.0.1=2.0.1"),
        ("10.3", "Shake Qmaster", 1, "061-1788-qmasterappsupdate1.2.1=1.2.1"),
        ("10.3", "Cinema Tools", 3, "061-2102-cinematools3.0.3update=3.0.3"),
        ("10.3", "DVD Studio Pro", 3, "061-1726-dvdstudiopro3.0.2update=3.0.2"),
        ("10.3", "DVD Studio Pro", 4, "061-2027-dvdstudiopro4.0.3update=4.0.3"),
        ("10.3", "LiveType", 2, "061-1826-livetype2.0.2update=2.0.2"),
        ("10.3", "Soundtrack Pro", 1, "061-2293-soundtrackpro103update="),
        ("10.2", "iPhoto", 4, "061-1681-iphotoupdate403=4.0.3"),
        ("10.2", "iMovie", 4, "061-1685-imovieupdater4.0.1=4.0.1"),
        ("10.2", "iDVD", 4, "061-1687-idvd401update=4.0.1"),
        ("10.2", "GarageBand", 1, "061-1693-garageband-11=1.1.0"),
        ("10.2", "Keynote", 1, "061-1683-keynoteupdate111=1.1.1"),
        ("10.2", "LiveType", 1, "061-1750-livetypeupdate1.2=1.2"),
        ("10.2", "Soundtrack", 1, "061-1759-soundtrackupdate1.2=1.2"),
        ("10.5", "iPhoto", 8, "041-85069-iphoto-81=8.1"),
        ("10.5", "iPhoto", "8.1", "041-85134-iphoto-812=8.1.2"),
        ("10.5", "iMovie", 8, "041-85068-imovie-806=8.0.6"),
        ("10.5", "GarageBand", 3, "061-3963-garageband-305=3.0.5"),
        ("10.5", "GarageBand", 5, "041-85061-garageband51=5.1"),
        ("10.5", "iWork '08/Numbers", 1, "061-5114-numbers-103=1.0.3"),
        ("10.5", "Aperture", 2, "061-6334-aperture2.1.4update=2.1.4"),
        ("10.5", "MainStage", 2, "061-7026-mainstage2.0.1update=2.0.1"),
        ("10.5", "WaveBurner", "1.6", "061-7028-waveburner1.6.1update=1.6.1"),
        ("10.5", "Compressor", 2, "061-3887-compressorupdate2.3.1=2.3.1")):
    for _u in _updates.split():
        _id, _final = _u.split("=")
        PROGRAMAS[f"{_v}-swcdn-{_id}"] = (f"{_A}{_app}.app", str(_familia), _final, 1)

DISPENSADOS = (rl.PULAR_COBERTO, rl.PULAR_IDENTICO)


# De onde o Mac antigo consegue baixar. O download.info.apple.com só entrega por https, mas aceita a
# criptografia do 10.2 e do 10.3 (TLS 1.0, sem SNI, AES128-SHA ou 3DES: conferido em 24/12/2026
# repetindo a conexão deles). O archive.org não aceita, mas entrega por http (ver `endereco`, no motor).
APPLE_HTTPS = "https://download.info.apple.com/"


def _http(item: dict) -> str:
    """O endereço por onde o Mac antigo consegue baixar; vazio se não há."""
    url = item.get("url_download") or ""
    if url.startswith("https://archive.org/download/"):
        url = "http" + url[5:]
    if url.startswith("http" + APPLE_HTTPS[5:]):  # o http deste servidor só redireciona para o https
        url = "https" + url[4:]
    if url.startswith(APPLE_HTTPS):
        return url
    dominio = app.dominio_base(app._host(url)) if url.startswith("http://") else ""
    return url if dominio in ("apple.com", "archive.org", "sdfox7.com") else ""


def _cobertores(e: dict, por_id: dict, vistos=()) -> list[str]:
    """Os ids da rota que, juntos, trazem tudo o que `e` traz (segue a cadeia de dispensados)."""
    finais = []
    for i in e.get("cobertos_por") or []:
        o = por_id.get(i)
        if o is None or i in vistos:
            continue
        finais += [i] if o.get("ordem") else _cobertores(o, por_id, (*vistos, i))
    return list(dict.fromkeys(finais))


def _posicao(e: dict, rota: list[dict], cobertores: list[str]) -> int:
    """Antes do primeiro da rota (depois do Combo) que traz um arquivo deste em versão mais nova."""
    meus = e["ficha"]["arquivos"]
    for n, o in enumerate(rota):
        if o.get("combo") or o["decisao"] == rl.ANTES_COMBO:
            continue
        deles = o["ficha"]["arquivos"]
        if o["item"]["id"] in cobertores or any(
                p in deles and deles[p][0] > dados[0] for p, dados in meus.items()):
            return n
    return len(rota)


def montar_passos(entradas: list[dict], versao: str, base: Path) -> list[dict]:
    por_id = {e["item"]["id"]: e for e in entradas}
    rota = sorted((e for e in entradas if e.get("ordem")), key=lambda e: e["ordem"])
    extras: dict[int, list] = {}
    for e in entradas:
        if e["decisao"] in DISPENSADOS and not instalador.eh_firmware(e["item"]):
            cob = _cobertores(e, por_id)
            if cob and not any(por_id[i].get("combo") for i in cob):
                extras.setdefault(_posicao(e, rota, cob), []).append((e, cob))
    passos = []
    for n, e in enumerate([*rota, None]):
        for x, cob in sorted(extras.get(n, []), key=lambda p: p[0]["ficha"].get("data_pacote", 0)):
            p = instalador.passos_da_versao([{**x, "ordem": 1, "decisao": rl.INSTALAR}], versao)[0]
            depois = [o for o in rota[n:] if o["item"]["id"] not in cob]
            passos.append({**p, "se_falta": " ".join(cob), "_item": x["item"], "_ficha": x["ficha"],
                           "depois_dele": instalador.atropela(x, depois)})
        if e:
            p = instalador.passos_da_versao([e], versao)[0]
            depois = [] if p["fase"] != "depois" else rota[n + 1:]
            passos.append({**p, "se_falta": "", "_item": e["item"], "_ficha": e["ficha"],
                           "depois_dele": instalador.atropela(e, depois)})
    iguais = {i: e["item"] for e in entradas if e["decisao"] == rl.PULAR_IDENTICO
              for i in e.get("cobertos_por") or [] if _http(e["item"])}
    for p in passos:
        it = p.pop("_item")
        # Dispensado por outro mais novo: só serve se a pessoa já o tiver. Firmware é à mão.
        oferece = not p["se_falta"] and p["fase"] != "manual"
        p["essencial"] = p["essencial"] or (oferece and it.get("decisao") == "INSTALAR")
        if oferece and not _http(it):  # há uma cópia idêntica num servidor que o Mac antigo alcança?
            it = iguais.get(it["id"], it)
            p["arquivo"] = it["caminho_relativo"]
        p["baixa"] = oferece and bool(_http(it))
        p["junto"] = JUNTO.get(p["id"], "")
        arq = base / it["caminho_relativo"]
        p.update(url=_http(it) or it.get("url_download") or "", tamanho=arq.stat().st_size,
                 sha1=app.hashes_arquivo(arq)[1] if p["baixa"] else "",
                 programa=tuple(str(x) for x in PROGRAMAS.get(p["id"], p["programa"])))
    return passos


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in rl.VERSAO_FINAL or argv[0] in instalador.MODO_GUIADO:
        print(__doc__)
        return 2
    versao, base = argv[0], Path(argv[1])
    alvo = instalador.KIT_ORIGEM / "AssistenteUpdates" / f"LISTA_{versao}.sh"
    if argv[1] == "--so-o-motor":  # mesma lista de pacotes, script atual (não precisa deles)
        texto = alvo.read_bytes().decode("ascii").replace("\r\n", "\n")
        fim = "\n  :\n}\n"
        alvo.write_bytes((texto[:texto.index(fim)] + fim + instalador._MOTOR).encode("ascii"))
        print(f"OK: {alvo.name} com o motor atual")
        return 0
    itens = app.carregar_catalogo(app.localizar_catalogo())[1]
    entradas = rl.analisar_pasta(base, itens, [versao])["versoes"][versao]
    ilegiveis = [e["item"]["id"] for e in entradas if e["decisao"] == rl.NAO_ANALISADO]
    if ilegiveis:
        print("ERRO: não consegui abrir:", ", ".join(ilegiveis))
        return 1
    passos = [p for p in montar_passos(entradas, versao, base) if p["id"] not in FORA_DA_LISTA]
    perdidos = [i for i in PROGRAMAS if i.startswith(versao + "-") and i not in {p["id"] for p in passos}]
    if perdidos:
        print("ERRO: PROGRAMAS cita updates que não estão na lista:", ", ".join(perdidos))
        return 1
    nome_so = next(e["item"]["os_nome"] for e in entradas if e["item"].get("os_nome"))
    alvo.write_bytes(instalador.gerar_script(versao, nome_so, passos, pronta=True).encode("ascii"))
    print(f"OK: {alvo.name} com {len(passos)} pacotes")
    for titulo, sim in (("baixa se faltar", lambda p: p["baixa"] and p["essencial"]),
                        ("baixa se a pessoa marcar", lambda p: p["baixa"] and not p["essencial"]),
                        ("só se já estiver na pasta", lambda p: not p["baixa"])):
        grupo = [p for p in passos if sim(p)]
        print(f"  {titulo}: {len(grupo)} ({sum(p['tamanho'] for p in grupo) / 1e6:.0f} MB): "
              + ", ".join(p["id"].split("-", 1)[1] for p in grupo))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
