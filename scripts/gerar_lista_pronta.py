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
  * só baixa por http simples (o Mac antigo não conhece o https de hoje), e o SHA-1 é o do
    arquivo que foi analisado aqui.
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
_A = "/Applications/"
PROGRAMAS = {
    "10.4-sys-x11-1.1.3": ("/Library/Receipts/X11User.pkg", "10", "", 1),
    "10.4-swcdn-061-3508-frontrowupdate1.3.1":
        ("/System/Library/CoreServices/Front Row.app", "1", "1.3.1", 1),
    "10.4-app-itunes-9.2.1": (_A + "iTunes.app", "", "9.2.1", 0),
}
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

DISPENSADOS = (rl.PULAR_COBERTO, rl.PULAR_IDENTICO)


def _http(item: dict) -> str:
    url = item.get("url_download") or ""
    return url if url.startswith("http://") and app.dominio_base(app._host(url)) == "apple.com" else ""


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
    """Antes do primeiro da rota que traz um arquivo deste em versão mais nova."""
    meus = e["ficha"]["arquivos"]
    for n, o in enumerate(rota):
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
            passos.append({**p, "se_falta": " ".join(cob), "_item": x["item"], "_ficha": x["ficha"]})
        if e:
            p = instalador.passos_da_versao([e], versao)[0]
            passos.append({**p, "se_falta": "", "_item": e["item"], "_ficha": e["ficha"]})
    iguais = {i: e["item"] for e in entradas if e["decisao"] == rl.PULAR_IDENTICO
              for i in e.get("cobertos_por") or [] if _http(e["item"])}
    for p in passos:
        it = p.pop("_item")
        p["baixa"] = it.get("decisao") == "INSTALAR"
        if p["baixa"] and not _http(it):  # o Combo: há uma cópia idêntica no servidor http da Apple
            it = iguais.get(it["id"], it)
            p["arquivo"] = it["caminho_relativo"]
        p["baixa"] = p["baixa"] and bool(_http(it))
        arq = base / it["caminho_relativo"]
        p.update(url=it.get("url_download") or "", tamanho=arq.stat().st_size,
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
    passos = montar_passos(entradas, versao, base)
    perdidos = [i for i in PROGRAMAS if i.startswith(versao + "-") and i not in {p["id"] for p in passos}]
    if perdidos:
        print("ERRO: PROGRAMAS cita updates que não estão na lista:", ", ".join(perdidos))
        return 1
    nome_so = next(e["item"]["os_nome"] for e in entradas if e["item"].get("os_nome"))
    alvo.write_bytes(instalador.gerar_script(versao, nome_so, passos, pronta=True).encode("ascii"))
    print(f"OK: {alvo.name} com {len(passos)} pacotes; baixa se faltar: "
          + ", ".join(f"{p['nome']} ({p['tamanho'] / 1e6:.0f} MB)" for p in passos if p["baixa"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
