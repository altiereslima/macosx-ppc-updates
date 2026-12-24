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
        it, ficha = p.pop("_item"), p.pop("_ficha")
        p["baixa"] = it.get("decisao") == "INSTALAR"
        if p["baixa"] and not _http(it):  # o Combo: há uma cópia idêntica no servidor http da Apple
            it = iguais.get(it["id"], it)
            p["arquivo"] = it["caminho_relativo"]
        p["baixa"] = p["baixa"] and bool(_http(it))
        arq = base / it["caminho_relativo"]
        p.update(url=it.get("url_download") or "", tamanho=arq.stat().st_size,
                 sha1=app.hashes_arquivo(arq)[1] if p["baixa"] else "",
                 recibo=ficha["pacotes"][0]["nome"] if p["baixa"] and p["fase"] == "depois" else "")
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
    nome_so = next(e["item"]["os_nome"] for e in entradas if e["item"].get("os_nome"))
    alvo.write_bytes(instalador.gerar_script(versao, nome_so, passos, pronta=True).encode("ascii"))
    print(f"OK: {alvo.name} com {len(passos)} pacotes; baixa se faltar: "
          + ", ".join(f"{p['nome']} ({p['tamanho'] / 1e6:.0f} MB)" for p in passos if p["baixa"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
