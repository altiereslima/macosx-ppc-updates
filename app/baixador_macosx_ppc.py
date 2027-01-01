#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Baixador de Updates Oficiais — Mac OS X 10.0 a 10.5 (PowerPC / Universal).

Baixa direto dos servidores da Apple (download.info.apple.com, swcdn.apple.com e
appldnld.apple.com) os instaladores listados em output/catalogo_unificado.json e
organiza tudo em pastas em português, por versão do Mac OS X e por categoria.
Para itens que a Apple já removeu, pode usar mirrors diretos verificados
(archive.org e sdfox7.com); um link oficial Apple sempre tem prioridade.

Só usa a biblioteca padrão do Python 3 (tkinter/ttk, urllib, threading, hashlib...).

Uso:
  python3 app/baixador_macosx_ppc.py              abre a janela
  python3 app/baixador_macosx_ppc.py --dry-run    valida tudo sem abrir janela e sem baixar
  python3 app/baixador_macosx_ppc.py --dry-run --perfil rota --versoes 10.4,10.5 --detalhado
  python3 app/baixador_macosx_ppc.py --dry-run --sem-mirrors   só links oficiais da Apple
  python3 app/baixador_macosx_ppc.py --compartilhar   serve a pasta baixada na rede local
  python3 app/baixador_macosx_ppc.py --analisar       diz o que instalar (e o que não precisa) com base no que já foi baixado

Perfis (--perfil): rota | principal | tudo (padrão do --dry-run: tudo)
Categorias (--categorias): sistema, seguranca, java, aplicativos, drivers, ilife, impressoras
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import html
import http.client
import ipaddress
import json
import os
import re
import shutil
import socket
import socketserver
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

APP_DIR = Path(__file__).resolve().parent
REPO_DIR = APP_DIR.parent
VERSAO_APP = "2.0.3"
TEXTO_LER = "Ler Meus Arquivos…"
TITULO = "Baixador de Updates Oficiais — Mac OS X 10.0 a 10.5 (PowerPC)"
USER_AGENT = f"Mozilla/5.0 (compatible; BaixadorMacOSXPPC/{VERSAO_APP})"

HOSTS_OFICIAIS = ("download.info.apple.com", "swcdn.apple.com", "appldnld.apple.com", "secure-appldnld.apple.com",
                  "updates.cdn-apple.com")
HOSTS_MIRROR = ("archive.org", "sdfox7.com")  # mirrors diretos verificados
TIPO_APPLE = "apple_oficial"
TIPO_MIRROR = "mirror_verificado"
NOME_FONTE = {"archive.org": "Archive.org", "sdfox7.com": "sdfox7"}

VERSOES = [
    ("10.0", "10.0 Cheetah", "cheetah"),
    ("10.1", "10.1 Puma", "puma"),
    ("10.2", "10.2 Jaguar", "jaguar"),
    ("10.3", "10.3 Panther", "panther"),
    ("10.4", "10.4 Tiger", "tiger"),
    ("10.5", "10.5 Leopard", "leopard"),
]

# (rótulo exibido = valor do campo "categoria" no catálogo, apelido de linha de comando)
CATEGORIAS = [
    ("Sistema e Combos", "sistema"),
    ("Segurança", "seguranca"),
    ("Java e Runtimes", "java"),
    ("Aplicativos", "aplicativos"),
    ("Drivers e Firmwares", "drivers"),
    ("iLife / iWork / Pro Apps", "ilife"),
    ("Impressoras", "impressoras"),
]
TODAS_CATEGORIAS = [c for c, _ in CATEGORIAS]
# Atualizam programas vendidos à parte: sem o programa no Mac, não servem para nada. Por isso
# ficam de fora da seleção inicial e só entram quando a pessoa marca a caixa (ou em "Tudo").
CATEGORIAS_A_PARTE = {"iLife / iWork / Pro Apps"}
CATEGORIAS_PADRAO = [c for c in TODAS_CATEGORIAS if c not in CATEGORIAS_A_PARTE]

ESCOPOS = {
    "rota": ("Essencial", {"INSTALAR"}),
    "opcionais": ("Essencial + Opcionais", {"INSTALAR", "CONDICIONAL"}),
    "acervo": ("Tudo",
               {"INSTALAR", "CONDICIONAL", "PULAR — COMBO", "PULAR — SUBSTITUÍDO", "HISTÓRICO"}),
}
# "EXCLUIR — SERVER" nunca é baixado, em nenhum escopo.

# Como cada decisão do catálogo aparece na tela.
ROTULO_DECISAO = {
    "INSTALAR": "Essencial", "CONDICIONAL": "Opcional", "PULAR — COMBO": "Não precisa",
    "PULAR — SUBSTITUÍDO": "Não precisa", "HISTÓRICO": "Histórico",
}

PERFIS = {
    "rota": {
        "rotulo": "Só o Essencial",
        "categorias": CATEGORIAS_PADRAO,
        "escopo": "rota",
    },
    "principal": {
        "rotulo": "Sistema + Segurança + Apps Principais",
        "categorias": ["Sistema e Combos", "Segurança", "Java e Runtimes", "Aplicativos"],
        "escopo": "opcionais",
    },
    "tudo": {
        "rotulo": "Tudo Disponível",
        "categorias": TODAS_CATEGORIAS,
        "escopo": "acervo",
    },
}

NOME_RELATORIO = "RELATORIO_DOWNLOADS.csv"
NOME_CHECKSUMS = "CHECKSUMS.sha256"
NOME_CACHE_SHA = ".sha256_cache.json"
CAMPOS_RELATORIO = [
    "data_hora", "id", "os_nome", "categoria", "decisao", "nome_oficial", "caminho_relativo",
    "tamanho_esperado", "tamanho_obtido", "sha256", "sha1", "sha1_conferido", "situacao",
    "mensagem", "tipo_fonte", "url_download",
]

TAM_BLOCO = 256 * 1024
TIMEOUT_REDE = 60
TENTATIVAS = 5


# ======================================================================================
# Formatação
# ======================================================================================
def fmt_tam(n) -> str:
    if n is None:
        return "?"
    n = float(n)
    if n >= 1e9:
        return f"{n / 1e9:.2f} GB".replace(".", ",")
    if n >= 1e6:
        return f"{n / 1e6:.1f} MB".replace(".", ",")
    if n >= 1e3:
        return f"{n / 1e3:.0f} KB"
    return f"{int(n)} bytes"


def fmt_num(n) -> str:
    """1234567 -> '1.234.567'."""
    return f"{int(n):,}".replace(",", ".")


def fmt_tempo(seg: float) -> str:
    seg = int(max(0, seg))
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def plural(n: int, singular: str, plural_: str) -> str:
    return f"{n} {singular if n == 1 else plural_}"


# ======================================================================================
# Catálogo
# ======================================================================================
class ErroCatalogo(Exception):
    pass


def localizar_catalogo(caminho: str | None = None) -> Path:
    candidatos = [Path(caminho).expanduser()] if caminho else [
        REPO_DIR / "output" / "catalogo_unificado.json",
        APP_DIR / "catalogo_unificado.json",
    ]
    for c in candidatos:
        if c.is_file():
            return c
    raise ErroCatalogo(
        "Catálogo não encontrado. Procurei em:\n  " + "\n  ".join(str(c) for c in candidatos)
        + "\nGere-o com: python3 scripts/build_unified_catalog.py")


def _caminho_relativo_seguro(item: dict) -> bool:
    """O destino tem de ser <pasta_sistema>/<pasta_categoria>/<arquivo>, sem '..' nem barras."""
    rel = item.get("caminho_relativo") or ""
    partes = rel.split("/")
    if len(partes) != 3 or partes != [item.get("pasta_sistema"), item.get("pasta_categoria"),
                                       item.get("arquivo_destino")]:
        return False
    for p in partes:
        if not p or p in (".", "..") or p.startswith(".") or "\\" in p or ":" in p:
            return False
    return True


def _host(url: str) -> str | None:
    try:
        return urlsplit(url).hostname
    except ValueError:
        return None


def host_de_mirror(host: str | None) -> bool:
    return bool(host) and any(host == h or host.endswith("." + h) for h in HOSTS_MIRROR)


def tem_link_apple(item: dict) -> bool:
    return bool(item.get("status_link") == "OK_200"
                and _host(item.get("fonte_url") or "") in HOSTS_OFICIAIS)


def fonte_do_item(item: dict) -> str | None:
    """Defesa em profundidade: devolve 'apple_oficial', 'mirror_verificado' ou None.

    Apple: OK_200 em host oficial e url_download == fonte_url. Mirror: host verificado
    (archive.org / sdfox7.com) e só se o item NÃO tiver link oficial Apple. Server nunca.
    """
    if item.get("decisao") == "EXCLUIR — SERVER" or not _caminho_relativo_seguro(item):
        return None
    # Catálogos antigos (sem url_download) só tinham links oficiais Apple.
    url = item.get("url_download") or (item.get("fonte_url") if item.get("download_direto") else "")
    tipo = item.get("tipo_fonte") or (TIPO_APPLE if url else None)
    if not url or not url.startswith(("http://", "https://")):
        return None
    host = _host(url)
    if tipo == TIPO_APPLE and tem_link_apple(item) and url == item.get("fonte_url") \
            and host in HOSTS_OFICIAIS:
        return TIPO_APPLE
    if tipo == TIPO_MIRROR and host_de_mirror(host) and not tem_link_apple(item):
        return TIPO_MIRROR
    return None


def item_baixavel(item: dict, incluir_mirrors: bool = True) -> bool:
    fonte = fonte_do_item(item)
    return fonte == TIPO_APPLE or (fonte == TIPO_MIRROR and incluir_mirrors)


def definir_mirrors(itens: list[dict], incluir: bool) -> None:
    """Liga/desliga o uso de mirrors verificados em todos os itens."""
    for it in itens:
        it["_baixavel"] = it["_fonte"] == TIPO_APPLE or (it["_fonte"] == TIPO_MIRROR and incluir)


def url_do_item(item: dict) -> str:
    return item.get("url_download") or item["fonte_url"]


def rotulo_fonte(item: dict) -> str:
    if item.get("_fonte") == TIPO_APPLE:
        return "Apple"
    if item.get("_fonte") == TIPO_MIRROR:
        host = _host(url_do_item(item)) or ""
        base = ".".join(host.split(".")[-2:])
        return NOME_FONTE.get(base, base)
    return "—"


def carregar_catalogo(path: Path) -> tuple[dict, list[dict]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ErroCatalogo(f"Não consegui ler o catálogo {path}: {e}")
    itens = data.get("itens") if isinstance(data, dict) else data
    meta = data.get("meta", {}) if isinstance(data, dict) else {}
    if not isinstance(itens, list) or not itens:
        raise ErroCatalogo(f"O catálogo {path} não tem itens.")
    obrigatorios = ("id", "os_codigo", "os_nome", "categoria", "decisao", "status_link")
    for it in itens:
        faltando = [c for c in obrigatorios if not it.get(c)]
        if faltando:
            raise ErroCatalogo(f"Item inválido no catálogo ({it.get('id')}): faltam {faltando}")
        it["_fonte"] = fonte_do_item(it)
        it["_baixavel"] = it["_fonte"] is not None
    return meta, itens


def filtrar(itens: list[dict], versoes, categorias, decisoes) -> list[dict]:
    versoes, categorias, decisoes = set(versoes), set(categorias), set(decisoes)
    return [it for it in itens
            if it["os_codigo"] in versoes and it["categoria"] in categorias
            and it["decisao"] in decisoes
            and not eh_midia_original(it) and not nada_a_fazer(it)]


def nada_a_fazer(item: dict) -> bool:
    """Repetido (os mesmos arquivos de outro item, em outra embalagem) ou sem arquivo para baixar
    e sem precisar dele (já vem no sistema, no Combo ou em outro update): mostrar na lista só
    confunde. O registro continua no catálogo e na planilha."""
    sem_uso = not item_baixavel(item) and item["decisao"] not in ("INSTALAR", "CONDICIONAL")
    return bool(item.get("repetido_de")) or sem_uso


def eh_midia_original(item: dict) -> bool:
    """CD/DVD do sistema (10.3-sys-base) e o que só vem nele (X11): não há o que baixar."""
    return item["id"].endswith("-base") and not item.get("download_direto")


def destino_do_item(base: Path, item: dict) -> Path:
    alvo = base.joinpath(*item["caminho_relativo"].split("/"))
    base_r = base.resolve()
    alvo_r = alvo.resolve()
    if base_r not in alvo_r.parents:
        raise ValueError(f"caminho de destino fora da pasta escolhida: {alvo}")
    return alvo


def arquivo_ja_existe(base: Path, item: dict) -> bool:
    if not item["_baixavel"]:
        return False
    try:
        p = destino_do_item(base, item)
        if not p.is_file():
            return False
        esperado = item.get("tamanho_bytes")
        return p.stat().st_size == esperado if esperado else p.stat().st_size > 0
    except (OSError, ValueError):
        return False


def resumir(selecao: list[dict], base: Path | None) -> dict:
    baixaveis = [it for it in selecao if it["_baixavel"]]
    existentes = [it for it in baixaveis if base and arquivo_ja_existe(base, it)]
    apple = [it for it in baixaveis if it["_fonte"] == TIPO_APPLE]
    mirror = [it for it in baixaveis if it["_fonte"] == TIPO_MIRROR]
    sem = [it for it in selecao if not it["_baixavel"]]
    return {
        "itens": len(selecao),
        "arquivos": len(baixaveis),
        "bytes": sum(it.get("tamanho_bytes") or 0 for it in baixaveis),
        "arquivos_apple": len(apple),
        "bytes_apple": sum(it.get("tamanho_bytes") or 0 for it in apple),
        "arquivos_mirror": len(mirror),
        "bytes_mirror": sum(it.get("tamanho_bytes") or 0 for it in mirror),
        "pendentes": sum(1 for it in sem if it["status_link"] == "PENDENTE_BUSCA"),
        "preservacao": sum(1 for it in sem if it["status_link"] == "ARQUIVO_PRESERVACAO"),
        "existentes": len(existentes),
        "bytes_existentes": sum(it.get("tamanho_bytes") or 0 for it in existentes),
    }


def destino_padrao() -> Path:
    """~/Downloads/Mac_OS_X_PPC_Updates em todos os sistemas.

    Fora da pasta do projeto de propósito: quem apaga ou troca o ZIP por uma versão nova não
    perde nem espalha os downloads. Só continua em raw_downloads/organizado quem já tem arquivos
    lá (versões antigas usavam essa pasta no Windows e no Linux), para não baixar tudo de novo."""
    antigo = REPO_DIR / "raw_downloads" / "organizado"
    try:
        if antigo.is_dir() and any(antigo.iterdir()):
            return antigo
    except OSError:
        pass
    return Path.home() / "Downloads" / "Mac_OS_X_PPC_Updates"


def espaco_livre(caminho: Path) -> int | None:
    p = caminho
    while not p.exists() and p.parent != p:
        p = p.parent
    try:
        return shutil.disk_usage(str(p)).free
    except OSError:
        return None


# ======================================================================================
# Download seguro (retomada via Range, anti-HTML, verificação de tamanho, SHA-256)
# ======================================================================================
class Cancelado(Exception):
    pass


class Pausado(Exception):
    pass


class ErroDownload(Exception):
    """Falha definitiva de um arquivo (não adianta tentar de novo)."""


class ErroTemporario(Exception):
    """Falha de rede/servidor que vale tentar de novo (retomando do ponto parado)."""


class Controle:
    def __init__(self):
        self.cancelar = threading.Event()
        self.pausa = threading.Event()

    def checar(self):
        if self.cancelar.is_set():
            raise Cancelado()
        if self.pausa.is_set():
            raise Pausado()

    def esperar_retomar(self):
        while self.pausa.is_set():
            if self.cancelar.is_set():
                raise Cancelado()
            time.sleep(0.2)
        if self.cancelar.is_set():
            raise Cancelado()

    def dormir(self, seg: float):
        fim = time.monotonic() + seg
        while time.monotonic() < fim:
            if self.cancelar.is_set():
                raise Cancelado()
            time.sleep(0.2)


CHAVEIROS_MACOS = ("/System/Library/Keychains/SystemRootCertificates.keychain",
                   "/Library/Keychains/System.keychain")


def _pem_raizes_macos() -> str:
    """Exporta, em PEM, os certificados confiáveis do próprio macOS (chaveiros do sistema).

    O Python baixado do python.org não usa o chaveiro do Mac: até alguém rodar o
    'Install Certificates.command', ele não confia em nenhuma autoridade e todo HTTPS falha.
    Lendo as raízes com o /usr/bin/security o app funciona sem esse passo manual.
    """
    if sys.platform != "darwin" or not os.path.exists("/usr/bin/security"):
        return ""
    chaveiros = [c for c in CHAVEIROS_MACOS if os.path.exists(c)]
    if not chaveiros:
        return ""
    try:
        r = subprocess.run(["/usr/bin/security", "find-certificate", "-a", "-p", *chaveiros],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return ""
    return r.stdout if "BEGIN CERTIFICATE" in r.stdout else ""


def _carregar_pem(ctx: ssl.SSLContext, pem: str) -> int:
    """Carrega os certificados do PEM no contexto; devolve quantos entraram.

    Se o lote inteiro for recusado (um certificado malformado derruba todos), carrega um a um
    e ignora só os ruins.
    """
    marca_fim = "-----END CERTIFICATE-----"
    blocos = [b[b.index("-----BEGIN CERTIFICATE-----"):] + marca_fim
              for b in pem.split(marca_fim) if "-----BEGIN CERTIFICATE-----" in b]
    try:
        ctx.load_verify_locations(cadata="\n".join(blocos))
        return len(blocos)
    except (ssl.SSLError, ValueError):
        pass
    ok = 0
    for b in blocos:
        try:
            ctx.load_verify_locations(cadata=b)
            ok += 1
        except (ssl.SSLError, ValueError):
            continue
    return ok


def criar_contexto_ssl() -> ssl.SSLContext:
    try:  # opcional: usa o pacote certifi se ele existir (não é obrigatório)
        import certifi  # type: ignore
        ctx = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        ctx = ssl.create_default_context()
    # No Mac soma as raízes do sistema: a validação continua ligada, só passa a confiar
    # nas mesmas autoridades que o Safari e o próprio macOS já confiam.
    pem = _pem_raizes_macos()
    if pem:
        _carregar_pem(ctx, pem)
    return ctx


CONTEXTO_SSL = criar_contexto_ssl()
MSG_CERTIFICADOS = (
    "o Python não conseguiu validar o certificado HTTPS da Apple, nem com os certificados do "
    "sistema. Confira se a data e a hora do Mac estão certas. Se estiverem, abra a pasta "
    "Aplicativos > Python 3.x, dê dois cliques em 'Install Certificates.command' e tente de "
    "novo.")


def parece_html(bloco: bytes) -> bool:
    inicio = bloco[:512].lstrip().lower()
    return inicio.startswith((b"<!doctype html", b"<html", b"<head", b"<?xml version"))\
        and b"<html" in bloco[:4096].lower()


def dominio_base(host: str | None) -> str:
    """'ia801903.us.archive.org' -> 'archive.org'; IPs são comparados por inteiro."""
    host = (host or "").lower()
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        return ".".join(host.split(".")[-2:])


def _parte(destino: Path) -> Path:
    return destino.with_name(destino.name + ".part")


def _tamanho_total_resposta(resp, inicio: int, status: int) -> int | None:
    if status == 206:
        cr = resp.headers.get("Content-Range") or ""  # "bytes 100-999/1000"
        if "/" in cr:
            total = cr.rsplit("/", 1)[1].strip()
            if total.isdigit():
                return int(total)
    clen = resp.headers.get("Content-Length")
    if clen and clen.isdigit():
        return int(clen) + (inicio if status == 206 else 0)
    return None


def _inicio_content_range(resp) -> int | None:
    cr = (resp.headers.get("Content-Range") or "").strip()
    if cr.lower().startswith("bytes ") and "-" in cr:
        ini = cr[6:].split("-", 1)[0].strip()
        if ini.isdigit():
            return int(ini)
    return None


def _uma_tentativa(url: str, destino: Path, esperado: int | None, controle: Controle,
                   progresso) -> str:
    parte = _parte(destino)
    inicio = parte.stat().st_size if parte.exists() else 0
    if esperado and inicio > esperado:
        parte.unlink()
        inicio = 0
    if esperado and inicio == esperado:
        os.replace(parte, destino)
        return "BAIXADO"

    cabecalhos = {"User-Agent": USER_AGENT, "Accept": "*/*", "Accept-Encoding": "identity"}
    if inicio:
        cabecalhos["Range"] = f"bytes={inicio}-"
    req = urllib.request.Request(url, headers=cabecalhos)
    try:
        resp = urllib.request.urlopen(req, timeout=TIMEOUT_REDE, context=CONTEXTO_SSL)
    except urllib.error.HTTPError as e:
        if e.code == 416 and inicio:
            if esperado is None or inicio == esperado:
                os.replace(parte, destino)
                return "BAIXADO"
            parte.unlink()
            raise ErroTemporario("o servidor recusou a retomada (HTTP 416); recomeçando do zero")
        if e.code in (401, 403, 404, 410):
            raise ErroDownload(f"HTTP {e.code} {e.reason} — o link não está mais disponível")
        raise ErroTemporario(f"HTTP {e.code} {e.reason}")
    except urllib.error.URLError as e:
        if isinstance(getattr(e, "reason", None), ssl.SSLCertVerificationError):
            raise ErroDownload(MSG_CERTIFICADOS)
        raise ErroTemporario(f"erro de rede: {getattr(e, 'reason', e)}")
    except (OSError, http.client.HTTPException) as e:
        # O urllib não embrulha em URLError o que acontece enquanto espera a resposta:
        # conexão resetada ou fechada, tempo esgotado, resposta malformada. Tudo isso é
        # passageiro e merece nova tentativa, não falha definitiva.
        raise ErroTemporario(f"erro de rede: {e or type(e).__name__}")

    with resp:
        final = resp.geturl()
        if dominio_base(_host(final)) != dominio_base(_host(url)):
            raise ErroDownload(f"recusado: o link redirecionou para outro domínio ({_host(final)})")
        tipo = (resp.headers.get("Content-Type") or "").lower()
        if "text/html" in tipo:
            raise ErroDownload(f"recusado: o servidor devolveu uma página HTML ({tipo}) em vez "
                               "do arquivo")
        status = getattr(resp, "status", None) or resp.getcode()
        if inicio and status == 206:
            if _inicio_content_range(resp) not in (None, inicio):
                parte.unlink()
                raise ErroTemporario("o servidor retomou do ponto errado; recomeçando do zero")
            modo, baixado = "ab", inicio
        else:
            modo, baixado = "wb", 0  # servidor ignorou o Range: recomeça do zero
        total = _tamanho_total_resposta(resp, inicio, status)
        if esperado and total and total != esperado:
            raise ErroDownload(f"o servidor anunciou {fmt_num(total)} bytes, mas o catálogo "
                               f"espera {fmt_num(esperado)} bytes (arquivo diferente) — recusado")
        alvo_total = esperado or total

        destino.parent.mkdir(parents=True, exist_ok=True)
        primeiro = True
        ultimo_aviso = 0.0
        t0, b0 = time.monotonic(), baixado
        with parte.open(modo) as saida:
            while True:
                controle.checar()
                try:
                    bloco = resp.read(TAM_BLOCO)
                except (OSError, http.client.HTTPException) as e:
                    raise ErroTemporario(f"conexão interrompida: {e or type(e).__name__}")
                if not bloco:
                    break
                if primeiro and baixado == 0 and parece_html(bloco):
                    saida.close()
                    parte.unlink()
                    raise ErroDownload("recusado: o conteúdo recebido é uma página HTML")
                primeiro = False
                saida.write(bloco)
                baixado += len(bloco)
                agora = time.monotonic()
                if agora - ultimo_aviso >= 0.25:
                    ultimo_aviso = agora
                    vel = (baixado - b0) / max(agora - t0, 0.001)
                    progresso(baixado, alvo_total, vel)

    final = parte.stat().st_size
    progresso(final, alvo_total, 0.0)
    if alvo_total and final < alvo_total:
        raise ErroTemporario(f"conexão encerrada antes do fim ({fmt_tam(final)} de "
                             f"{fmt_tam(alvo_total)})")
    if esperado and final != esperado:
        parte.unlink()
        raise ErroDownload(f"tamanho final {fmt_num(final)} bytes difere do esperado "
                           f"{fmt_num(esperado)} bytes")
    os.replace(parte, destino)
    return "BAIXADO"


def baixar_arquivo(url: str, destino: Path, esperado: int | None, controle: Controle,
                   progresso=lambda *a: None, log=lambda msg: None) -> str:
    """Baixa url -> destino com retomada. Retorna 'BAIXADO' ou 'JA_EXISTIA'."""
    if destino.is_file():
        tam = destino.stat().st_size
        if (esperado and tam == esperado) or (not esperado and tam > 0):
            return "JA_EXISTIA"
        parte = _parte(destino)
        if esperado and tam < esperado and not parte.exists():
            log(f"  arquivo incompleto na pasta ({fmt_tam(tam)}); continuando de onde parou")
            os.replace(destino, parte)
        else:
            log(f"  arquivo na pasta com tamanho diferente ({tam} bytes); baixando de novo")

    falhas = 0
    parte = _parte(destino)
    while True:
        antes = parte.stat().st_size if parte.exists() else 0
        try:
            controle.checar()
            return _uma_tentativa(url, destino, esperado, controle, progresso)
        except Pausado:
            log("  pausado — o arquivo parcial (.part) foi mantido")
            controle.esperar_retomar()
            log("  retomando")
        except ErroTemporario as e:
            # Só conta como falha seguida a tentativa que não avançou: numa conexão que cai
            # de tempos em tempos, um arquivo grande continua enquanto estiver progredindo.
            depois = parte.stat().st_size if parte.exists() else 0
            falhas = 1 if depois > antes else falhas + 1
            if falhas >= TENTATIVAS:
                raise ErroDownload(f"{e} (desisti após {TENTATIVAS} tentativas; o .part foi "
                                   "mantido e será retomado na próxima vez)")
            espera = min(30, 2 ** falhas)
            log(f"  {e} — nova tentativa em {espera}s ({falhas}/{TENTATIVAS - 1})")
            controle.dormir(espera)


def hashes_arquivo(path: Path) -> tuple[str, str]:
    """(SHA-256, SHA-1) numa única leitura do arquivo."""
    h256, h1 = hashlib.sha256(), hashlib.sha1()
    with path.open("rb") as fh:
        for bloco in iter(lambda: fh.read(1 << 20), b""):
            h256.update(bloco)
            h1.update(bloco)
    return h256.hexdigest(), h1.hexdigest()


def sha256_arquivo(path: Path) -> str:
    return hashes_arquivo(path)[0]


# Arquivos que o app grava na pasta e que nunca são instaladores.
_NAO_SAO_INSTALADORES = {NOME_RELATORIO.lower(), NOME_CHECKSUMS.lower(), NOME_CACHE_SHA.lower()}


def _arquivos_soltos(base: Path) -> dict[int, list[Path]]:
    """{tamanho: [arquivos]} de tudo o que está na pasta, menos .part, .hash_divergente,
    arquivos ocultos e os relatórios do app."""
    por_tamanho: dict[int, list[Path]] = {}
    for raiz, pastas, nomes in os.walk(base):
        pastas[:] = [p for p in pastas if not p.startswith(".")]
        for nome in nomes:
            baixo = nome.lower()
            if nome.startswith(".") or baixo in _NAO_SAO_INSTALADORES \
                    or baixo.endswith((".part", ".hash_divergente", ".tmp")):
                continue
            p = Path(raiz) / nome
            try:
                if p.is_symlink() or not p.is_file():
                    continue
                por_tamanho.setdefault(p.stat().st_size, []).append(p)
            except OSError:
                continue
    return por_tamanho


def reaproveitar_arquivos(base: Path, itens: list[dict], relatorio: "Relatorio | None" = None,
                          log=lambda msg: None, controle: "Controle | None" = None) -> int:
    """Acha na pasta, com outro nome ou em outra subpasta, arquivos que já são de um item, e os
    move para o caminho que o catálogo indica, em vez de baixar tudo de novo.

    Acontece quando uma versão nova do catálogo muda a pasta ou o nome de um arquivo, ou quando
    o usuário traz arquivos de outro lugar. Para não pegar o arquivo errado, só aceita:
      * mesmo tamanho e mesmo SHA-1/SHA-256 do catálogo (quando o catálogo tem o hash); ou
      * mesmo tamanho e mesmo nome de arquivo (o nome de destino ou o nome original da Apple).
    Nunca apaga nada, nunca move um arquivo que já está no lugar certo de outro item e só age
    quando o destino ainda não existe. Devolve quantos arquivos foram movidos.
    """
    pendentes = []
    ocupados: set[Path] = set()
    for it in itens:
        if not it.get("_baixavel") or not it.get("tamanho_bytes"):
            continue
        try:
            destino = destino_do_item(base, it)
        except ValueError:
            continue
        if destino.is_file():
            if destino.stat().st_size == it["tamanho_bytes"]:
                ocupados.add(destino.resolve())
            continue
        pendentes.append((it, destino))
    if not pendentes:
        return 0
    soltos = _arquivos_soltos(base)
    movidos = 0
    for it, destino in pendentes:
        if controle is not None and controle.cancelar.is_set():
            break
        candidatos = [p for p in soltos.get(it["tamanho_bytes"], []) if p.resolve() not in ocupados]
        if not candidatos:
            continue
        nomes = {(it.get(c) or "").lower() for c in ("arquivo_destino", "arquivo_esperado")} - {""}
        nomes.add(destino.name.lower())
        sha1, sha256 = (it.get("sha1") or "").lower(), (it.get("sha256") or "").lower()
        achado = hashes = None
        for p in candidatos:
            if sha1 or sha256:
                h256, h1 = hashes_arquivo(p)
                if (sha256 and h256 == sha256) or (not sha256 and h1 == sha1):
                    achado, hashes = p, (h256, h1)
                    break
            elif p.name.lower() in nomes:
                achado = p
                break
        if achado is None:
            continue
        try:
            destino.parent.mkdir(parents=True, exist_ok=True)
            os.replace(achado, destino)
        except OSError as e:
            log(f"  não consegui mover {achado.relative_to(base).as_posix()}: {e}")
            continue
        soltos[it["tamanho_bytes"]].remove(achado)
        ocupados.add(destino.resolve())
        movidos += 1
        if relatorio is not None and hashes:
            st = destino.stat()
            relatorio.cache[it["caminho_relativo"]] = {
                "tamanho": st.st_size, "mtime_ns": st.st_mtime_ns,
                "sha256": hashes[0], "sha1": hashes[1]}
        prova = "hash conferido" if hashes else "mesmo nome e tamanho"
        log(f"Reaproveitado ({prova}): {achado.relative_to(base).as_posix()} → "
            f"{it['caminho_relativo']}")
    return movidos


# ======================================================================================
# Relatório (RELATORIO_DOWNLOADS.csv, CHECKSUMS.sha256 e cache de hashes)
# ======================================================================================
def _gravar_atomico(path: Path, texto: str, encoding: str = "utf-8"):
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding=encoding, newline="") as fh:
        fh.write(texto)
    os.replace(tmp, path)


class Relatorio:
    def __init__(self, base: Path):
        self.base = base
        self.linhas: dict[str, dict] = {}
        self.cache: dict[str, dict] = {}
        rel = base / NOME_RELATORIO
        if rel.is_file():
            try:
                with rel.open("r", encoding="utf-8-sig", newline="") as fh:
                    for linha in csv.DictReader(fh, delimiter=";"):
                        if linha.get("id"):
                            self.linhas[linha["id"]] = linha
            except (OSError, csv.Error):
                pass
        cache = base / NOME_CACHE_SHA
        if cache.is_file():
            try:
                self.cache = json.loads(cache.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                self.cache = {}

    def hashes(self, item: dict, path: Path) -> tuple[str, str]:
        """(SHA-256, SHA-1), reaproveitando o cache se o arquivo não mudou."""
        st = path.stat()
        chave = item["caminho_relativo"]
        c = self.cache.get(chave)
        if c and c.get("tamanho") == st.st_size and c.get("mtime_ns") == st.st_mtime_ns \
                and c.get("sha1"):
            return c["sha256"], c["sha1"]
        h256, h1 = hashes_arquivo(path)  # não interrompível: o arquivo já está completo
        self.cache[chave] = {"tamanho": st.st_size, "mtime_ns": st.st_mtime_ns,
                             "sha256": h256, "sha1": h1}
        return h256, h1

    def esquecer(self, item: dict):
        self.cache.pop(item.get("caminho_relativo") or "", None)

    def registrar(self, item: dict, situacao: str, mensagem: str = "",
                  sha: str = "", tamanho_obtido=None, sha1: str = "", sha1_conferido: str = ""):
        self.linhas[item["id"]] = {
            "data_hora": time.strftime("%Y-%m-%d %H:%M:%S"),
            "id": item["id"],
            "os_nome": item["os_nome"],
            "categoria": item["categoria"],
            "decisao": item["decisao"],
            "nome_oficial": item.get("nome_oficial") or "",
            "caminho_relativo": item.get("caminho_relativo") or "",
            "tamanho_esperado": item.get("tamanho_bytes") or "",
            "tamanho_obtido": "" if tamanho_obtido is None else tamanho_obtido,
            "sha256": sha,
            "sha1": sha1,
            "sha1_conferido": sha1_conferido,
            "situacao": situacao,
            "mensagem": mensagem,
            "tipo_fonte": item.get("_fonte") or "",
            "url_download": url_do_item(item) if item.get("_fonte") else "",
        }

    def salvar(self):
        self.base.mkdir(parents=True, exist_ok=True)
        linhas = sorted(self.linhas.values(), key=lambda l: (l.get("caminho_relativo") or "", l["id"]))
        import io
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=CAMPOS_RELATORIO, delimiter=";",
                           lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for l in linhas:
            w.writerow(l)
        _gravar_atomico(self.base / NOME_RELATORIO, "\ufeff" + buf.getvalue())

        somas = []
        for l in linhas:
            rel = l.get("caminho_relativo") or ""
            if l.get("sha256") and l.get("situacao") in ("BAIXADO", "JA_EXISTIA") and rel \
                    and (self.base / rel).is_file():
                somas.append(f"{l['sha256']}  {rel}\n")
        _gravar_atomico(self.base / NOME_CHECKSUMS, "".join(somas))
        _gravar_atomico(self.base / NOME_CACHE_SHA, json.dumps(self.cache, indent=1))


# ======================================================================================
# Trabalhador (thread de download; conversa com a janela por uma fila)
# ======================================================================================
class Trabalhador(threading.Thread):
    def __init__(self, itens: list[dict], base: Path, fila, controle: Controle):
        super().__init__(daemon=True)
        self.itens = [it for it in itens if it["_baixavel"]]
        self.base = base
        self.fila = fila
        self.controle = controle

    def _msg(self, *args):
        self.fila.put(args)

    def _log(self, texto: str):
        self._msg("log", texto)

    def run(self):
        resumo = {"baixados": 0, "existentes": 0, "falhas": 0, "cancelado": False,
                  "bytes_baixados": 0}
        cafe = None
        try:
            self.base.mkdir(parents=True, exist_ok=True)
            relatorio = Relatorio(self.base)
        except OSError as e:
            self._log(f"ERRO: não consegui usar a pasta de destino: {e}")
            resumo["falhas"] = len(self.itens)
            self._msg("fim", resumo)
            return
        if sys.platform == "darwin" and shutil.which("caffeinate"):
            try:
                cafe = subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
                self._log("O Mac não vai entrar em repouso enquanto o download estiver ativo.")
            except OSError:
                cafe = None

        total_bytes = sum(it.get("tamanho_bytes") or 0 for it in self.itens)
        concluidos = 0
        try:
            try:
                movidos = reaproveitar_arquivos(self.base, self.itens, relatorio, self._log,
                                                self.controle)
                if movidos:
                    self._log(f"{plural(movidos, 'arquivo já baixado foi reaproveitado', 'arquivos já baixados foram reaproveitados')} "
                              "em vez de baixar de novo.")
            except OSError as e:  # nunca impede o download
                self._log(f"Aviso: não consegui procurar arquivos já baixados: {e}")
            for n, item in enumerate(self.itens, 1):
                if self.controle.cancelar.is_set():
                    resumo["cancelado"] = True
                    break
                esperado = item.get("tamanho_bytes")
                self._msg("item_inicio", item["id"], n, len(self.itens), concluidos, total_bytes)
                self._log(f"[{n}/{len(self.itens)}] {item['os_nome']} • {item['categoria']} • "
                          f"{item['arquivo_destino']} ({fmt_tam(esperado)}) — fonte: "
                          f"{rotulo_fonte(item)}")
                try:
                    destino = destino_do_item(self.base, item)

                    def progresso(feito, alvo, vel, _id=item["id"], _base=concluidos):
                        self._msg("progresso", _id, feito, alvo, vel, _base, total_bytes)

                    livre = espaco_livre(destino.parent)
                    parte = _parte(destino)
                    ja = parte.stat().st_size if parte.exists() else 0
                    if esperado and livre is not None and not destino.is_file() \
                            and livre < (esperado - ja) + 50_000_000:
                        raise ErroDownload(f"espaço livre insuficiente ({fmt_tam(livre)} livres)")
                    situacao = baixar_arquivo(url_do_item(item), destino, esperado,
                                              self.controle, progresso, self._log)
                    self._msg("item_hash", item["id"])
                    sha, sha1 = relatorio.hashes(item, destino)
                    tam = destino.stat().st_size
                    divergente = None
                    if item.get("sha256") and item["sha256"].lower() != sha:
                        divergente = f"SHA-256 {sha} difere do catálogo ({item['sha256']})"
                    elif item.get("sha1") and item["sha1"].lower() != sha1:
                        divergente = f"SHA-1 {sha1} difere do esperado ({item['sha1']})"
                    if divergente:
                        # Não apaga nada: separa o arquivo para não ser confundido com um válido.
                        separado = destino.with_name(destino.name + ".hash_divergente")
                        os.replace(destino, separado)
                        relatorio.esquecer(item)
                        raise ErroDownload(f"{divergente}; arquivo guardado como {separado.name}")
                    conferido = "SIM" if item.get("sha1") else "sem referência"
                    relatorio.registrar(item, situacao, "", sha, tam, sha1, conferido)
                    if situacao == "JA_EXISTIA":
                        resumo["existentes"] += 1
                        self._log("  já estava na pasta com o tamanho certo — pulado")
                    else:
                        resumo["baixados"] += 1
                        resumo["bytes_baixados"] += tam
                        self._log(f"  OK — SHA-256 {sha}"
                                  + (" — SHA-1 conferido" if item.get("sha1") else ""))
                    self._msg("item_fim", item["id"], situacao, "")
                except Cancelado:
                    resumo["cancelado"] = True
                    relatorio.registrar(item, "INCOMPLETO", "cancelado pelo usuário; o .part "
                                        "foi mantido para retomar depois")
                    self._msg("item_fim", item["id"], "CANCELADO", "")
                    self._log("  cancelado — o arquivo parcial (.part) foi mantido")
                    break
                except Exception as e:  # nenhum erro de um item pode parar a fila inteira
                    msg = str(e) or type(e).__name__
                    if not isinstance(e, (ErroDownload, OSError, ValueError)):
                        msg = f"erro inesperado ({type(e).__name__}): {msg}"
                    resumo["falhas"] += 1
                    relatorio.registrar(item, "FALHOU", msg)
                    self._msg("item_fim", item["id"], "FALHOU", msg)
                    self._log(f"  FALHOU: {msg}")
                finally:
                    try:
                        relatorio.salvar()
                    except OSError as e:
                        self._log(f"  aviso: não consegui gravar o relatório: {e}")
                concluidos += esperado or 0
        finally:
            if cafe:
                cafe.terminate()
            self._msg("fim", resumo)


# ======================================================================================
# Compartilhar na rede local (servidor HTTP simples para o Mac antigo baixar os arquivos)
# ======================================================================================
# Os navegadores da época não abrem mais sites HTTPS atuais. Aqui a página é HTML 4 puro, em
# ASCII, sem CSS nem JavaScript, servida por HTTP comum e só para endereços da rede local.
PORTAS_LOCAIS = (8000, 8080, 8081, 8888, 0)  # 0 = qualquer porta livre
NOTA_DECISAO = {
    "INSTALAR": "Instalar",
    "CONDICIONAL": "Opcional (só se precisar)",
    "PULAR — COMBO": "Não precisa: o Combo já inclui",
    "PULAR — SUBSTITUÍDO": "Não precisa: existe um mais novo",
    "HISTÓRICO": "Histórico",
}


def _versao_tupla(v) -> tuple[int, ...]:
    return tuple(int(p) for p in str(v).split(".") if p.isdigit())


def serve_na_versao(item: dict, versao: str) -> bool:
    """O item vale para a versão? Usa a faixa compat_min–compat_max, não só a pasta."""
    minimo = item.get("compat_min") or item["os_codigo"]
    maximo = item.get("compat_max") or minimo
    return _versao_tupla(minimo) <= _versao_tupla(versao) <= _versao_tupla(maximo)


def arquivos_compartilhaveis(base: Path, itens: list[dict]) -> dict[str, dict]:
    """{caminho relativo: item} dos arquivos do catálogo que já estão completos na pasta.

    É a lista do que o servidor pode entregar: outros arquivos da pasta, downloads pela metade
    (.part) e os .hash_divergente nunca aparecem.
    """
    achados = {}
    for it in itens:
        if not it["_fonte"]:
            continue
        try:
            p = destino_do_item(base, it)
            if not p.is_file():
                continue
            tam = p.stat().st_size
        except (OSError, ValueError):
            continue
        if tam and tam == (it.get("tamanho_bytes") or tam):
            achados[it["caminho_relativo"]] = it
    return achados


def _pagina(titulo: str, corpo: str) -> bytes:
    texto = ('<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">\n<html><head>'
             '<meta http-equiv="Content-Type" content="text/html; charset=us-ascii">'
             f"<title>{html.escape(titulo)}</title></head>\n"
             '<body bgcolor="#ffffff" text="#000000">\n'
             f"<h1>{html.escape(titulo)}</h1>\n{corpo}\n</body></html>\n")
    return texto.encode("ascii", "xmlcharrefreplace")


def pagina_inicial(arquivos: dict[str, dict], tem_somas: bool) -> bytes:
    linhas = []
    for v, nome, _ in VERSOES:
        da_versao = [it for it in arquivos.values() if serve_na_versao(it, v)]
        if da_versao:
            total = sum(it.get("tamanho_bytes") or 0 for it in da_versao)
            linhas.append(f'<tr><td><a href="/{v}"><b>Mac OS X {html.escape(nome)}</b></a></td>'
                          f"<td>{plural(len(da_versao), 'arquivo', 'arquivos')}</td>"
                          f'<td align="right">{fmt_tam(total)}</td></tr>')
    if linhas:
        corpo = ("<p>Escolha a versão do Mac OS X instalada neste Mac:</p>\n"
                 '<table border="1" cellpadding="6" cellspacing="0">\n'
                 + "\n".join(linhas) + "\n</table>")
        if tem_somas:
            corpo += (f'\n<p><a href="/{NOME_CHECKSUMS}">{NOME_CHECKSUMS}</a> '
                      "(para conferir os arquivos)</p>")
    else:
        corpo = ("<p>Ainda não há arquivos prontos nesta pasta. Baixe alguns no outro computador "
                 "e recarregue esta página.</p>")
    return _pagina("Updates do Mac OS X PowerPC", corpo)


def scripts_compartilhaveis(base: Path) -> dict[str, Path]:
    """Os INSTALAR_<versão>.command que o Ver o Que Instalar gravou na pasta, por versão."""
    try:
        import instalador
    except ImportError:
        return {}
    return instalador.scripts_na_pasta(base)


def kit_compartilhavel(base: Path) -> dict[str, Path]:
    """Os arquivos para compilar o Assistente no Mac antigo, se o app os pôs na pasta."""
    try:
        import instalador
    except ImportError:
        return {}
    return instalador.kit_na_pasta(base)


def pagina_versao(versao: str, arquivos: dict[str, dict], script: Path | None = None,
                  kit: dict[str, Path] | None = None) -> bytes:
    nome = next(n for v, n, _ in VERSOES if v == versao)
    partes = ['<p><a href="/">Voltar às versões</a></p>']
    if script is not None:
        nome_s = html.escape(script.name)
        partes.append(
            f'<p><b>Instalar sozinho:</b> baixe <a href="/{html.escape(quote(script.name))}">'
            f"{nome_s}</a> para a <b>mesma pasta</b> dos updates abaixo. Depois abra o Terminal, "
            "digite <code>sh</code> e um espaço, arraste o arquivo para a janela e aperte Enter. "
            "Ele instala tudo na ordem certa e pede a senha uma vez só.</p>")
        if kit and versao not in ("10.0", "10.1"):
            links = ", ".join(f'<a href="/{html.escape(quote(n))}">{html.escape(n)}</a>'
                              for n in kit)
            partes.append(f"<p><b>Prefere uma janela de Mac?</b> Baixe também {links} para a mesma "
                          "pasta e dê dois cliques no primeiro (precisa do Xcode desta versão).</p>")
    partes.append("<p>A coluna Ordem é a posição na instalação limpa. Se faltar um número, esse "
                  "item não está nesta pasta.</p>")

    def ordem(it):
        # A ordem do catálogo só vale para a versão em que o item foi catalogado.
        return it.get("ordem_rota_limpa") if it["os_codigo"] == versao else None

    for cat in TODAS_CATEGORIAS:
        grupo = [(rel, it) for rel, it in arquivos.items()
                 if it["categoria"] == cat and serve_na_versao(it, versao)]
        if not grupo:
            continue
        grupo.sort(key=lambda g: (ordem(g[1]) is None, ordem(g[1]) or 0, g[0].lower()))
        partes.append(f"<h2>{html.escape(cat)}</h2>\n"
                      '<table border="1" cellpadding="4" cellspacing="0" width="100%">\n'
                      "<tr><th>Ordem</th><th>Arquivo</th><th>Tamanho</th><th>Observação</th></tr>")
        for rel, it in grupo:
            n = ordem(it)
            nota = NOTA_DECISAO.get(it["decisao"], it["decisao"])
            pre = [str(p) for p in it.get("pre_requisitos") or []]
            if pre:
                nota += ". Precisa de: " + ", ".join(pre)
            partes.append(
                f'<tr><td align="center">{"&nbsp;" if n is None else f"{n:g}"}</td>'
                f'<td><a href="/{html.escape(quote(rel))}">'
                f'{html.escape(it.get("nome_oficial") or it["arquivo_destino"])}</a><br>'
                f'<small>{html.escape(it["arquivo_destino"])}</small></td>'
                f'<td align="right" nowrap>{fmt_tam(it.get("tamanho_bytes"))}</td>'
                f"<td>{html.escape(nota)}</td></tr>")
        partes.append("</table>")
    return _pagina(f"Mac OS X {nome}", "\n".join(partes))


class ManipuladorLocal(BaseHTTPRequestHandler):
    server_version = f"BaixadorMacOSXPPC/{VERSAO_APP}"
    sys_version = ""
    timeout = 120  # segundos sem tráfego até soltar a conexão

    def do_GET(self):
        self._atender()

    def do_HEAD(self):
        self._atender()

    def log_message(self, *args):  # o app tem registro próprio
        pass

    def _atender(self):
        try:
            caminho = unquote(urlsplit(self.path).path).strip("/")
        except ValueError:
            caminho = None
        srv = self.server
        base = srv.base
        try:
            self._avisar_visita()
            arquivos = arquivos_compartilhaveis(base, srv.itens)
            scripts = scripts_compartilhaveis(base)
            kit = kit_compartilhavel(base)
            por_nome = {p.name: p for p in scripts.values()}
            por_nome.update(kit)
            if caminho == "":
                self._html(200, pagina_inicial(arquivos, (base / NOME_CHECKSUMS).is_file()))
            elif caminho in {v for v, _, _ in VERSOES}:
                self._html(200, pagina_versao(caminho, arquivos, scripts.get(caminho), kit))
            elif caminho in arquivos:
                self._arquivo(destino_do_item(base, arquivos[caminho]))
            elif caminho in por_nome:
                self._arquivo(por_nome[caminho])
            elif caminho == NOME_CHECKSUMS and (base / NOME_CHECKSUMS).is_file():
                self._arquivo(base / NOME_CHECKSUMS, "text/plain")
            else:
                self._html(404, _pagina("Página não encontrada",
                                        '<p><a href="/">Voltar ao início</a></p>'))
        except (OSError, ValueError) as e:
            self.close_connection = True
            srv.avisar(f"Rede local: conexão com {self.client_address[0]} interrompida ({e})")

    def _avisar_visita(self):
        ip = self.client_address[0]
        if ip not in self.server.visitantes:
            self.server.visitantes.add(ip)
            self.server.avisar(f"Rede local: {ip} abriu a página")

    def _html(self, codigo: int, corpo: bytes):
        self.send_response(codigo)
        self.send_header("Content-Type", "text/html; charset=us-ascii")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corpo)

    def _inicio_pedido(self, tamanho: int, etag: str, modificado: str) -> tuple[int, int] | None:
        """(início, fim) pedidos em Range para retomar um download, ou None (arquivo todo)."""
        m = re.fullmatch(r"bytes=(\d+)-(\d*)", (self.headers.get("Range") or "").strip())
        if not m or self.headers.get("If-Range", etag) not in (etag, modificado):
            return None
        ini = int(m[1])
        fim = min(int(m[2]), tamanho - 1) if m[2] else tamanho - 1
        return None if m[2] and int(m[2]) < ini else (ini, fim)

    def _arquivo(self, path: Path, tipo: str | None = None):
        if tipo is None:  # os mesmos tipos que os servidores da Apple informam
            tipo = "application/x-tar" if path.suffix == ".tar" else "application/octet-stream"
        with path.open("rb") as fh:
            st = os.fstat(fh.fileno())
            tam = st.st_size
            etag = f'"{tam:x}-{st.st_mtime_ns:x}"'
            modificado = self.date_time_string(int(st.st_mtime))
            faixa = self._inicio_pedido(tam, etag, modificado)
            if faixa and faixa[0] >= tam:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{tam}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            ini, fim = faixa or (0, tam - 1)
            self.send_response(206 if faixa else 200)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(fim - ini + 1))
            if faixa:
                self.send_header("Content-Range", f"bytes {ini}-{fim}/{tam}")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Last-Modified", modificado)
            self.send_header("ETag", etag)
            self.end_headers()
            if self.command == "HEAD":
                return
            ip = self.client_address[0]
            self.server.avisar(f"Rede local: {ip} está baixando {path.name} ({fmt_tam(tam)})")
            with self.server.transferindo():
                fh.seek(ini)
                falta = fim - ini + 1
                while falta:
                    if self.server.parando.is_set():
                        raise OSError("compartilhamento encerrado")
                    bloco = fh.read(min(TAM_BLOCO, falta))
                    if not bloco:
                        raise OSError("o arquivo mudou durante o envio")
                    self.wfile.write(bloco)
                    falta -= len(bloco)
            self.server.avisar(f"Rede local: {ip} terminou {path.name}")


class ServidorLocal(ThreadingHTTPServer):
    daemon_threads = True
    # No Windows, SO_REUSEADDR deixaria dois programas na mesma porta.
    allow_reuse_address = os.name != "nt"

    def __init__(self, base: Path, itens: list[dict], avisar=print, porta: int | None = None,
                 endereco: str = ""):
        self.base, self.itens, self.avisar = base, itens, avisar
        self.visitantes: set[str] = set()
        self.parando = threading.Event()
        self.ativos = 0
        self._trava = threading.Lock()
        self._cafe = None
        portas = PORTAS_LOCAIS if porta is None else (porta,)
        for i, p in enumerate(portas):
            try:
                super().__init__((endereco, p), ManipuladorLocal)
                break
            except OSError:
                if i == len(portas) - 1:
                    raise

    @property
    def porta(self) -> int:
        return self.server_address[1]

    def server_bind(self):
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        # Pula o HTTPServer.server_bind: ele consulta o DNS e pode travar por vários segundos.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]

    def verify_request(self, request, client_address):
        """Só atende a rede local (inclui cabo direto entre os Macs, 169.254.x.x)."""
        return ipaddress.ip_address(client_address[0]).is_private

    def handle_error(self, request, client_address):
        self.avisar(f"Rede local: conexão com {client_address[0]} interrompida")

    @contextlib.contextmanager
    def transferindo(self):
        with self._trava:
            self.ativos += 1
        try:
            yield
        finally:
            with self._trava:
                self.ativos -= 1

    def iniciar(self):
        if sys.platform == "darwin" and shutil.which("caffeinate"):
            try:  # o Mac não dorme enquanto compartilha
                self._cafe = subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
            except OSError:
                pass
        threading.Thread(target=self.serve_forever, daemon=True).start()

    def parar(self):
        self.parando.set()
        self.shutdown()
        self.server_close()
        if self._cafe:
            self._cafe.terminate()


def enderecos_locais() -> list[str]:
    """IPv4 deste computador na rede local, começando pelo da rota principal."""
    achados = []
    # connect() em UDP não envia nada: só faz o sistema escolher a placa de rede de saída.
    for alvo in ("192.0.2.1", "192.168.255.254", "10.255.255.254", "172.31.255.254",
                 "169.254.255.254"):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect((alvo, 9))
                achados.append(s.getsockname()[0])
        except OSError:
            continue
    try:
        achados += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        pass
    unicos = [ip for ip in dict.fromkeys(achados)
              if ipaddress.ip_address(ip).is_private and not ip.startswith(("127.", "0."))]
    # 169.254.x.x só interessa quando não há rede comum (cabo direto).
    return [ip for ip in unicos if not ip.startswith("169.254.")] or unicos


def executar_compartilhar(args) -> int:
    """--compartilhar: serve a pasta de destino sem abrir a janela, até Ctrl+C."""
    try:
        _, itens = carregar_catalogo(localizar_catalogo(args.catalogo))
    except ErroCatalogo as e:
        print(f"ERRO: {e}")
        return 2
    base = Path(args.destino).expanduser() if args.destino else destino_padrao()
    n = len(arquivos_compartilhaveis(base, itens))
    if not n:
        print(f"Nenhum arquivo pronto para compartilhar em {base}")
        return 1
    try:
        srv = ServidorLocal(base, itens, lambda t: print(t, flush=True), args.porta)
    except (OSError, OverflowError) as e:
        print(f"ERRO: não consegui abrir a porta: {e}")
        return 1
    srv.iniciar()
    print(f"Compartilhando {plural(n, 'arquivo', 'arquivos')} de {base}")
    print("No Mac antigo, abra no navegador:")
    for ip in enderecos_locais() or ["<IP deste computador>"]:
        print(f"  http://{ip}:{srv.porta}/")
    print("Ctrl+C encerra.", flush=True)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nEncerrado.")
    finally:
        srv.parar()
    return 0


# ======================================================================================
# Modo --dry-run (sem janela e sem baixar nada)
# ======================================================================================
def executar_analise(args) -> int:
    """--analisar: abre os pacotes baixados e diz o que instalar, em que ordem, e o que não precisa."""
    try:
        import rota_limpa
    except ImportError as e:
        print(f"ERRO: módulo de análise indisponível: {e}")
        return 2
    try:
        cat_path = localizar_catalogo(args.catalogo)
        _, itens = carregar_catalogo(cat_path)
    except ErroCatalogo as e:
        print(f"ERRO: {e}")
        return 2
    base = Path(args.destino).expanduser() if args.destino else destino_padrao()
    versoes = _resolver_versoes(args.versoes)
    if not base.is_dir():
        print(f"A pasta {base} não existe. Baixe os updates primeiro (ou use --destino).")
        return 1
    print(f"== O que instalar — verificando os pacotes baixados em {base}")
    if sys.platform != "darwin" and not rota_limpa.achar_7z():
        print("Aviso: fora do macOS a análise precisa do 7-Zip; sem ele os pacotes não abrem.")

    def progresso(n, total, item):
        print(f"  [{n}/{total}] {item.get('os_nome')} • {item.get('arquivo_destino')}", flush=True)

    resultado = rota_limpa.analisar_pasta(base, itens, versoes, progresso)
    if not resultado["versoes"] and not resultado["inventario"]:
        print(rota_limpa.resumo_texto(resultado) or "Nenhum instalador encontrado nessa pasta.")
        return 1
    saidas = rota_limpa.gravar_relatorios(resultado, base)
    print()
    print(rota_limpa.resumo_texto(resultado))
    print(f"\nRelatório: {saidas['html']}\nPlanilha:  {saidas['csv']}\nDados:     {saidas['json']}\n"
          f"Log da pasta (para enviar): {saidas['inventario']}")
    for v, caminho in (saidas.get("scripts") or {}).items():
        print(f"Instalador para o Mac antigo ({v}): {caminho}")
    if saidas.get("assistente"):
        print(f"Janela de Mac para compilar no Mac antigo: {saidas['assistente']}")
    return 0


def _resolver_versoes(texto: str | None) -> list[str]:
    if not texto:
        return [v for v, _, _ in VERSOES]
    saida = []
    for parte in texto.replace(";", ",").split(","):
        p = parte.strip().lower()
        if not p:
            continue
        achou = [v for v, nome, apelido in VERSOES if p in (v, apelido, nome.lower())]
        if not achou:
            raise SystemExit(f"versão desconhecida: {parte!r} (use 10.0..10.5 ou cheetah..leopard)")
        saida.extend(achou)
    return saida


def _resolver_categorias(texto: str | None, padrao: list[str]) -> list[str]:
    if not texto:
        return list(padrao)
    saida = []
    for parte in texto.replace(";", ",").split(","):
        p = parte.strip().lower()
        if not p:
            continue
        achou = [c for i, (c, apelido) in enumerate(CATEGORIAS, 1)
                 if p in (apelido, c.lower(), str(i))]
        if not achou:
            apelidos = ", ".join(a for _, a in CATEGORIAS)
            raise SystemExit(f"categoria desconhecida: {parte!r} (use: {apelidos})")
        saida.extend(achou)
    return saida


def _tabela_versoes(selecao: list[dict]) -> list[str]:
    linhas = [f"  {'versão':<14} {'Apple oficial':>24}  {'mirror verificado':>24}  "
              f"{'total':>24}  {'sem link':>8}"]
    tot = {"a": 0, "ba": 0, "m": 0, "bm": 0, "s": 0}
    for v, nome, _ in VERSOES:
        rs = [it for it in selecao if it["os_codigo"] == v]
        a = [it for it in rs if it["_baixavel"] and it["_fonte"] == TIPO_APPLE]
        m = [it for it in rs if it["_baixavel"] and it["_fonte"] == TIPO_MIRROR]
        ba = sum(it.get("tamanho_bytes") or 0 for it in a)
        bm = sum(it.get("tamanho_bytes") or 0 for it in m)
        sem = sum(1 for it in rs if not it["_baixavel"])
        for k, val in (("a", len(a)), ("ba", ba), ("m", len(m)), ("bm", bm), ("s", sem)):
            tot[k] += val
        linhas.append(f"  {nome:<14} {len(a):>4} arq. {fmt_tam(ba) if ba else '—':>13}  "
                      f"{len(m):>4} arq. {fmt_tam(bm) if bm else '—':>13}  {len(a) + len(m):>4} arq. "
                      f"{fmt_tam(ba + bm) if ba + bm else '—':>13}  {sem:>8}")
    def _t(n):
        return fmt_tam(n) if n else "—"
    linhas.append(f"  {'TOTAL':<14} {tot['a']:>4} arq. {_t(tot['ba']):>13}  {tot['m']:>4} arq. "
                  f"{_t(tot['bm']):>13}  {tot['a'] + tot['m']:>4} arq. "
                  f"{_t(tot['ba'] + tot['bm']):>13}  {tot['s']:>8}")
    return linhas


def executar_dry_run(args) -> int:
    try:
        cat_path = localizar_catalogo(args.catalogo)
        meta, itens = carregar_catalogo(cat_path)
    except ErroCatalogo as e:
        print(f"ERRO: {e}")
        return 2
    incluir = not args.sem_mirrors
    definir_mirrors(itens, incluir)
    base = Path(args.destino).expanduser() if args.destino else destino_padrao()
    perfil = PERFIS[args.perfil]
    versoes = _resolver_versoes(args.versoes)
    categorias = _resolver_categorias(args.categorias, perfil["categorias"])
    decisoes = ESCOPOS[perfil["escopo"]][1]

    try:
        rel_cat = cat_path.relative_to(REPO_DIR)
    except ValueError:
        rel_cat = cat_path
    n_apple = sum(1 for it in itens if it["_fonte"] == TIPO_APPLE)
    n_mirror = sum(1 for it in itens if it["_fonte"] == TIPO_MIRROR)
    print("== Baixador Mac OS X PPC — modo --dry-run (nada será baixado nem criado) ==")
    print(f"Catálogo: {rel_cat} ({len(itens)} itens; {n_apple} links oficiais Apple + "
          f"{n_mirror} mirrors verificados)")
    print("Mirrors verificados (Archive.org / sdfox7): "
          + ("INCLUÍDOS (padrão)" if incluir else "NÃO incluídos (--sem-mirrors)"))
    print(f"Destino:  {base}" + ("" if base.exists() else "  (ainda não existe; não será criado)"))
    print()
    print("Perfis de seleção rápida (todas as versões):")
    for chave, p in PERFIS.items():
        sel = filtrar(itens, [v for v, _, _ in VERSOES], p["categorias"], ESCOPOS[p["escopo"]][1])
        r = resumir(sel, base)
        print(f"  --perfil {chave:<10} {p['rotulo']:<40} {r['arquivos']:>4} arquivos "
              f"({r['arquivos_apple']} Apple + {r['arquivos_mirror']} mirrors)  "
              f"{fmt_tam(r['bytes']):>10}  sem link: {r['pendentes']:>3}  "
              f"só preservação: {r['preservacao']}")
    print()

    selecao = filtrar(itens, versoes, categorias, decisoes)
    baixaveis = [it for it in selecao if it["_baixavel"]]
    r = resumir(selecao, base)
    print(f"Seleção: perfil '{perfil['rotulo']}' | versões: {', '.join(versoes)} | "
          f"categorias: {len(categorias)} de {len(CATEGORIAS)} | decisões: "
          f"{', '.join(dict.fromkeys(ROTULO_DECISAO[d] for d in ROTULO_DECISAO if d in decisoes))}")
    print("\nPor versão (seleção atual):")
    for linha in _tabela_versoes(selecao):
        print(linha)

    pastas: dict[str, list] = {}
    for it in baixaveis:
        pastas.setdefault(f"{it['pasta_sistema']}/{it['pasta_categoria']}", []).append(it)
    print(f"\nPastas que receberiam arquivos ({len(pastas)}):")
    for pasta in sorted(pastas):
        lista = pastas[pasta]
        n_m = sum(1 for i in lista if i["_fonte"] == TIPO_MIRROR)
        print(f"  {pasta + '/':<46} {plural(len(lista), 'arquivo', 'arquivos'):>13}  "
              f"{fmt_tam(sum(i.get('tamanho_bytes') or 0 for i in lista)):>10}"
              + (f"  ({n_m} de mirror)" if n_m else ""))

    if args.detalhado:
        print(f"\nArquivos ({len(baixaveis)}):")
        for it in baixaveis:
            marca = "JÁ NA PASTA" if arquivo_ja_existe(base, it) else "BAIXAR"
            sha1 = " SHA-1 conferido" if it.get("sha1") else ""
            print(f"  [{marca:<11}] [{rotulo_fonte(it):<11}] {it['caminho_relativo']}  "
                  f"({fmt_tam(it.get('tamanho_bytes'))}){sha1} <= {url_do_item(it)}")
        sem = [it for it in selecao if not it["_baixavel"]]
        print(f"\nItens da seleção sem download direto ({len(sem)}):")
        for it in sem:
            print(f"  [{it['status_link']:<19}] {it['os_nome']:<13} {ROTULO_DECISAO.get(it['decisao'], it['decisao']):<11} "
                  f"{it.get('nome_oficial')}")

    # Validação de segurança e consistência
    urls = [url_do_item(it) for it in baixaveis]
    caminhos = [it["caminho_relativo"].lower() for it in baixaveis]
    todos_dl = [it for it in itens if it.get("download_direto")]
    problemas = {
        "URLs duplicadas": len(urls) - len(set(urls)),
        "caminhos de destino duplicados": len(caminhos) - len(set(caminhos)),
        "links do catálogo recusados pelo app": sum(1 for it in todos_dl if not it["_fonte"]),
        "mirror em item com link oficial Apple": sum(
            1 for it in itens if it.get("tipo_fonte") == TIPO_MIRROR and tem_link_apple(it)),
        "Server/Intel com download": sum(
            1 for it in baixaveis
            if any(k in (it["caminho_relativo"] + " " + (it.get("nome_oficial") or "")).lower()
                   for k in ("srvr", "server", "xserve", "intel"))),
        "pós-10.5": sum(1 for it in itens if it["os_codigo"] not in {v for v, _, _ in VERSOES}),
        "itens sem tamanho conhecido": sum(1 for it in baixaveis if not it.get("tamanho_bytes")),
    }
    print("\nValidação: " + " | ".join(f"{k}: {v}" for k, v in problemas.items()))
    mirrors_sel = [it for it in baixaveis if it["_fonte"] == TIPO_MIRROR]
    if mirrors_sel:
        com_sha1 = sum(1 for it in mirrors_sel if it.get("sha1"))
        print(f"Mirrors da seleção: {len(mirrors_sel)} ({com_sha1} com SHA-1 conferido após "
              f"baixar; {len(mirrors_sel) - com_sha1} só com conferência de tamanho)")
    print(f"\nResumo: {plural(r['arquivos'], 'arquivo', 'arquivos')} para baixar "
          f"({r['arquivos_apple']} Apple oficial + {r['arquivos_mirror']} mirror verificado) • "
          f"{fmt_tam(r['bytes'])} • {r['pendentes']} itens da seleção sem link de download • "
          f"{r['preservacao']} só em acervo de preservação • {r['existentes']} já na pasta")
    livre = espaco_livre(base)
    if livre is not None:
        print(f"Espaço livre no disco de destino: {fmt_tam(livre)}")
    ok = all(v == 0 for v in problemas.values())
    print("\nDRY-RUN OK" if ok else "\nDRY-RUN COM PROBLEMAS")
    return 0 if ok else 1


# ======================================================================================
# Interface gráfica (tkinter / ttk)
# ======================================================================================
def abrir_pasta(caminho: Path):
    if sys.platform == "darwin":
        subprocess.Popen(["open", str(caminho)])
    elif os.name == "nt":
        os.startfile(str(caminho))  # type: ignore[attr-defined]
    else:
        subprocess.Popen(["xdg-open", str(caminho)])


def executar_interface(args) -> int:
    try:
        import queue
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
        from tkinter import font as tkfont
        from tkinter.scrolledtext import ScrolledText
    except ImportError:
        msg = ("Este Python não tem o tkinter (interface gráfica).\n"
               "No Mac, instale o Python 3 oficial em https://www.python.org/downloads/macos/ "
               "e abra o baixador de novo.")
        print(msg)
        if sys.platform == "darwin":
            subprocess.call(["osascript", "-e",
                             f'display alert "Python sem interface gráfica" message "{msg}"'])
        return 3

    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    root = tk.Tk()
    root.withdraw()
    try:
        cat_path = localizar_catalogo(args.catalogo)
        meta, itens = carregar_catalogo(cat_path)
    except ErroCatalogo as e:
        messagebox.showerror("Catálogo não encontrado", str(e))
        root.destroy()
        return 2

    app = App(root, tk, ttk, filedialog, messagebox, tkfont, ScrolledText, queue,
              cat_path, meta, itens,
              Path(args.destino).expanduser() if args.destino else destino_padrao())
    if args.sem_mirrors:
        app.var_mirrors.set(False)
        app.alternar_mirrors()
    root.deiconify()
    root.lift()
    try:
        root.attributes("-topmost", True)
        root.after(600, lambda: root.attributes("-topmost", False))
    except tk.TclError:
        pass
    root.focus_force()
    root.mainloop()
    return 0


class Dica:
    """Balão que aparece ao parar o mouse sobre uma linha da lista."""
    ESPERA = 350  # ms

    def __init__(self, tk, lista, texto_de):
        self.tk, self.lista, self.texto_de = tk, lista, texto_de
        self.janela = self.linha = self.agendada = None
        lista.bind("<Motion>", self._moveu, add="+")
        for evento in ("<Leave>", "<ButtonPress>", "<MouseWheel>", "<Button-4>", "<Button-5>",
                       "<KeyPress>", "<Unmap>", "<Destroy>"):
            lista.bind(evento, self.esconder, add="+")

    def _moveu(self, ev):
        linha = self.lista.identify_row(ev.y)
        if linha == self.linha:
            return
        self.esconder()
        self.linha = linha
        if linha:
            self.agendada = self.lista.after(self.ESPERA, self.mostrar, linha, ev.x_root, ev.y_root)

    def esconder(self, _ev=None):
        if self.agendada:
            self.lista.after_cancel(self.agendada)
        if self.janela:
            self.janela.destroy()
        self.janela = self.linha = self.agendada = None

    def mostrar(self, linha: str, x: int, y: int):
        self.agendada = None
        texto = self.texto_de(linha)
        if not texto:
            return
        j = self.janela = self.tk.Toplevel(self.lista)
        j.withdraw()
        j.wm_overrideredirect(True)
        try:  # no Mac, janela de ajuda que não rouba o foco (o mesmo recurso que o IDLE usa)
            j.tk.call("::tk::unsupported::MacWindowStyle", "style", j._w, "help", "noActivates")
        except self.tk.TclError:
            pass
        # Cores fixas: no modo escuro do Mac o texto padrão seria claro sobre fundo claro.
        self.tk.Label(j, text=texto, justify="left", wraplength=440, background="#fffbe6",
                      foreground="#1d1d1f", relief="solid", borderwidth=1, padx=10, pady=8).pack()
        j.update_idletasks()
        larg, alt = j.winfo_reqwidth(), j.winfo_reqheight()
        x = min(x + 16, j.winfo_screenwidth() - larg - 8)
        if y + 20 + alt > j.winfo_screenheight() - 40:  # sem espaço embaixo: abre acima do mouse
            y -= alt + 32
        j.wm_geometry(f"+{max(x, 0)}+{max(y + 20, 0)}")
        j.attributes("-topmost", True)
        j.deiconify()
        j.lift()


class App:
    def __init__(self, root, tk, ttk, filedialog, messagebox, tkfont, ScrolledText, queue_mod,
                 cat_path: Path, meta: dict, itens: list[dict], destino: Path):
        self.root, self.tk, self.ttk = root, tk, ttk
        self.filedialog, self.messagebox = filedialog, messagebox
        self.ScrolledText = ScrolledText
        self.itens = itens
        self.meta = meta
        self.cat_path = cat_path
        self.fila = queue_mod.Queue()
        self.queue_mod = queue_mod
        self.trabalhador: Trabalhador | None = None
        self.controle: Controle | None = None
        self.servidor: ServidorLocal | None = None
        self.analise: threading.Thread | None = None
        self.selecao: list[dict] = []
        self._agendado = None

        root.title(TITULO)
        larg = min(1120, root.winfo_screenwidth() - 60)
        alt = min(900, root.winfo_screenheight() - 110)
        root.geometry(f"{larg}x{alt}+30+30")
        root.minsize(min(940, larg), min(700, alt))
        root.protocol("WM_DELETE_WINDOW", self.ao_fechar)

        estilo = ttk.Style(root)
        self._corrigir_cores_treeview(estilo)
        base_font = tkfont.nametofont("TkDefaultFont")
        self.fonte_titulo = base_font.copy()
        self.fonte_titulo.configure(size=base_font.cget("size") + 5, weight="bold")
        self.fonte_negrito = base_font.copy()
        self.fonte_negrito.configure(weight="bold")
        estilo.configure("Primario.TButton", font=self.fonte_negrito)

        self.var_destino = tk.StringVar(value=str(destino))
        self.var_versoes = {v: tk.BooleanVar(value=True) for v, _, _ in VERSOES}
        self.var_categorias = {c: tk.BooleanVar(value=True) for c in TODAS_CATEGORIAS}
        self.var_escopo = tk.StringVar(value="rota")
        self.var_mirrors = tk.BooleanVar(value=True)
        self.var_resumo = tk.StringVar()
        self.var_espaco = tk.StringVar()
        self.var_atual = tk.StringVar(value="Arquivo atual: —")
        self.var_atual_det = tk.StringVar(value="")
        self.var_geral = tk.StringVar(value="Progresso geral: —")
        self.var_detalhe = tk.StringVar(value="Passe o mouse em um item para ver o que ele é. Clique para ver o link e os detalhes.")
        self.var_rodape = tk.StringVar()

        self._montar()
        self.aplicar_perfil("rota")
        self.root.after(120, self._processar_fila)

    # ---------------------------------------------------------------- layout
    def _montar(self):
        tk, ttk = self.tk, self.ttk
        principal = ttk.Frame(self.root, padding=(14, 10, 14, 8))
        principal.pack(fill="both", expand=True)
        principal.columnconfigure(0, weight=1)

        ttk.Label(principal, text=TITULO, font=self.fonte_titulo).grid(row=0, column=0, sticky="w")
        ttk.Label(principal, text=(
            "Escolha a pasta, escolha o que baixar e clique em Iniciar Download. "
            "Já tem instaladores guardados? Clique em Ler Meus Arquivos."),
            wraplength=1060, justify="left").grid(row=1, column=0, sticky="we", pady=(2, 6))

        # 1. Pasta de destino
        f_dest = ttk.LabelFrame(principal, text=" 1. Pasta de destino ", padding=8)
        f_dest.grid(row=2, column=0, sticky="we")
        f_dest.columnconfigure(0, weight=1)
        self.ent_destino = ttk.Entry(f_dest, textvariable=self.var_destino)
        self.ent_destino.grid(row=0, column=0, sticky="we", padx=(0, 8))
        self.ent_destino.bind("<FocusOut>", lambda e: self.agendar_resumo())
        self.ent_destino.bind("<Return>", lambda e: self.agendar_resumo())
        self.btn_escolher = ttk.Button(f_dest, text="Escolher pasta…", command=self.escolher_pasta)
        self.btn_escolher.grid(row=0, column=1)
        self.btn_ler = ttk.Button(f_dest, text=TEXTO_LER, command=self.ler_meus_arquivos)
        self.btn_ler.grid(row=0, column=2, padx=(8, 0))
        ttk.Label(f_dest, textvariable=self.var_espaco).grid(row=1, column=0, columnspan=3,
                                                            sticky="w", pady=(4, 0))

        # 2. Perfis
        f_perf = ttk.LabelFrame(principal, text=" 2. Seleção rápida (1 clique) ", padding=8)
        f_perf.grid(row=3, column=0, sticky="we", pady=(8, 0))
        self.botoes_perfil = []
        for i, (chave, p) in enumerate(PERFIS.items()):
            b = ttk.Button(f_perf, text=p["rotulo"], command=lambda c=chave: self.aplicar_perfil(c))
            b.grid(row=0, column=i, padx=(0 if i == 0 else 8, 0), sticky="we")
            f_perf.columnconfigure(i, weight=1)
            self.botoes_perfil.append(b)

        # 3/4/5. Versões, categorias, decisões
        f_opc = ttk.Frame(principal)
        f_opc.grid(row=4, column=0, sticky="we", pady=(8, 0))
        for i in range(3):
            f_opc.columnconfigure(i, weight=1)
        self.controles_selecao = []

        f_ver = ttk.LabelFrame(f_opc, text=" 3. Versões do Mac OS X ", padding=8)
        f_ver.grid(row=0, column=0, sticky="nswe", padx=(0, 8))
        for i, (v, nome, _) in enumerate(VERSOES):
            cb = ttk.Checkbutton(f_ver, text=nome, variable=self.var_versoes[v],
                                 command=self.agendar_resumo)
            cb.grid(row=i % 3, column=i // 3, sticky="w", padx=(0, 16), pady=1)
            self.controles_selecao.append(cb)
        f_vb = ttk.Frame(f_ver)
        f_vb.grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))
        for txt, val in (("Todas", True), ("Nenhuma", False)):
            b = ttk.Button(f_vb, text=txt, width=9,
                           command=lambda x=val: self._marcar(self.var_versoes, x))
            b.pack(side="left", padx=(0, 6))
            self.controles_selecao.append(b)

        f_cat = ttk.LabelFrame(f_opc, text=" 4. Categorias ", padding=8)
        f_cat.grid(row=0, column=1, sticky="nswe", padx=(0, 8))
        for i, c in enumerate(TODAS_CATEGORIAS):
            texto = f"{c} (só se você já tiver)" if c in CATEGORIAS_A_PARTE else c
            cb = ttk.Checkbutton(f_cat, text=texto, variable=self.var_categorias[c],
                                 command=self.agendar_resumo)
            cb.grid(row=i % 4, column=i // 4, sticky="w", padx=(0, 16), pady=1)
            self.controles_selecao.append(cb)
        f_cb = ttk.Frame(f_cat)
        f_cb.grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))
        for txt, val in (("Todas", True), ("Nenhuma", False)):
            b = ttk.Button(f_cb, text=txt, width=9,
                           command=lambda x=val: self._marcar(self.var_categorias, x))
            b.pack(side="left", padx=(0, 6))
            self.controles_selecao.append(b)

        f_esc = ttk.LabelFrame(f_opc, text=" 5. Quais itens incluir ", padding=8)
        f_esc.grid(row=0, column=2, sticky="nswe")
        for i, (chave, (rotulo, _)) in enumerate(ESCOPOS.items()):
            rb = ttk.Radiobutton(f_esc, text=rotulo, value=chave, variable=self.var_escopo,
                                 command=self.agendar_resumo)
            rb.grid(row=i, column=0, sticky="w", pady=1)
            self.controles_selecao.append(rb)
        cb_m = ttk.Checkbutton(
            f_esc, variable=self.var_mirrors, command=self.alternar_mirrors,
            text="Incluir cópias conferidas (Archive.org / sdfox7)\n"
                 "do que a Apple tirou do ar")
        cb_m.grid(row=3, column=0, sticky="w", pady=(6, 0))
        self.controles_selecao.append(cb_m)
        ttk.Label(f_esc, text="O link da Apple sempre tem prioridade.",
                  foreground="gray").grid(row=4, column=0, sticky="w", pady=(4, 0))

        # Resumo
        f_res = ttk.Frame(principal)
        f_res.grid(row=5, column=0, sticky="we", pady=(8, 0))
        ttk.Label(f_res, textvariable=self.var_resumo, font=self.fonte_negrito,
                  wraplength=1040, justify="left").pack(anchor="w")

        # Abas: lista de itens da seleção | registro
        self.abas = ttk.Notebook(principal)
        self.abas.grid(row=8, column=0, sticky="nswe", pady=(8, 0))
        principal.rowconfigure(8, weight=1, minsize=170)
        f_lista = ttk.Frame(self.abas, padding=(4, 4, 4, 2))
        f_log = ttk.Frame(self.abas, padding=4)
        self.abas.add(f_lista, text="Itens da seleção")
        self.abas.add(f_log, text="Registro")
        f_lista.columnconfigure(0, weight=1)
        f_lista.rowconfigure(0, weight=1)
        colunas = (("versao", "Versão", 105), ("categoria", "Categoria", 150),
                   ("pacote", "Pacote", 400), ("fonte", "Fonte", 90), ("tamanho", "Tamanho", 85),
                   ("situacao", "Situação", 220))
        self.tree = ttk.Treeview(f_lista, columns=[c for c, _, _ in colunas], show="headings",
                                 height=6, selectmode="browse")
        for c, titulo, larg in colunas:
            self.tree.heading(c, text=titulo)
            self.tree.column(c, width=larg, anchor="e" if c == "tamanho" else "w",
                             stretch=c in ("pacote", "situacao"))
        barra = ttk.Scrollbar(f_lista, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=barra.set)
        self.tree.grid(row=0, column=0, sticky="nswe")
        barra.grid(row=0, column=1, sticky="ns")
        self.tree.tag_configure("pendente", foreground="gray50")
        self.tree.tag_configure("ok", foreground="#1a7f37")
        self.tree.tag_configure("falha", foreground="#c62828")
        self.tree.tag_configure("ativo", foreground="#1565c0")
        self.tree.bind("<<TreeviewSelect>>", self._mostrar_detalhe)
        self.dica = Dica(tk, self.tree, self._texto_dica)
        ttk.Label(f_lista, textvariable=self.var_detalhe, wraplength=1040, justify="left",
                  foreground="gray30").grid(row=1, column=0, columnspan=2, sticky="we", pady=(4, 0))

        self.txt_log = self.ScrolledText(f_log, height=6, wrap="word", state="disabled",
                                         relief="flat", borderwidth=0)
        self.txt_log.pack(fill="both", expand=True)

        # Progresso (compacto)
        f_prog = ttk.LabelFrame(principal, text=" Progresso ", padding=(8, 4, 8, 6))
        f_prog.grid(row=7, column=0, sticky="we", pady=(6, 0))
        f_prog.grid_remove()  # parado, o espaço fica para a lista; aparece ao baixar ou ler
        self.f_prog = f_prog
        f_prog.columnconfigure(1, weight=1)
        # width=1 + sticky: o texto ocupa o espaço que sobra, sem empurrar o que está à direita.
        ttk.Label(f_prog, textvariable=self.var_atual, width=1).grid(row=0, column=0, columnspan=2,
                                                                    sticky="we")
        ttk.Label(f_prog, textvariable=self.var_atual_det, foreground="gray30").grid(
            row=0, column=2, sticky="e")
        self.pb_atual = ttk.Progressbar(f_prog, mode="determinate", maximum=1000)
        self.pb_atual.grid(row=1, column=0, columnspan=3, sticky="we", pady=(2, 4))
        ttk.Label(f_prog, textvariable=self.var_geral).grid(row=2, column=0, sticky="w")
        self.pb_geral = ttk.Progressbar(f_prog, mode="determinate", maximum=1000)
        self.pb_geral.grid(row=2, column=1, columnspan=2, sticky="we", padx=(10, 0))

        # Botões
        f_acoes = ttk.Frame(principal)
        f_acoes.grid(row=6, column=0, sticky="we", pady=(8, 0))
        f_bot = ttk.Frame(f_acoes)
        f_bot.pack(fill="x")
        self.btn_iniciar = ttk.Button(f_bot, text="Iniciar Download", style="Primario.TButton",
                                      command=self.iniciar)
        self.btn_iniciar.pack(side="left")
        self.btn_pausar = ttk.Button(f_bot, text="Pausar", command=self.pausar, state="disabled")
        self.btn_pausar.pack(side="left", padx=(8, 0))
        self.btn_cancelar = ttk.Button(f_bot, text="Cancelar", command=self.cancelar,
                                       state="disabled")
        self.btn_cancelar.pack(side="left", padx=(8, 0))
        ttk.Button(f_bot, text="Abrir Pasta de Destino", command=self.abrir_destino).pack(
            side="right")
        self.btn_compartilhar = ttk.Button(f_bot, text="Compartilhar na Rede",
                                           command=self.alternar_compartilhamento)
        self.btn_compartilhar.pack(side="right", padx=(0, 8))
        self.btn_analisar = ttk.Button(f_bot, text="Ver o Que Instalar",
                                       command=self.analisar_rota)
        self.btn_analisar.pack(side="right", padx=(0, 8))
        # Só aparece enquanto o compartilhamento está ligado.
        self.lbl_compartilhar = ttk.Label(f_acoes, font=self.fonte_negrito, foreground="#1565c0",
                                          wraplength=1040, justify="left")

        n_dl = sum(1 for it in self.itens if it["_fonte"] == TIPO_APPLE)
        n_mi = sum(1 for it in self.itens if it["_fonte"] == TIPO_MIRROR)
        try:
            rel = self.cat_path.relative_to(REPO_DIR)
        except ValueError:
            rel = self.cat_path
        self.var_rodape.set(f"Catálogo: {rel} — {len(self.itens)} itens, {n_dl} links oficiais "
                            f"Apple + {n_mi} mirrors verificados • versão do app {VERSAO_APP}")
        ttk.Label(principal, textvariable=self.var_rodape, foreground="gray40").grid(
            row=9, column=0, sticky="w", pady=(6, 0))

    @staticmethod
    def _corrigir_cores_treeview(estilo):
        # Contorna um bug do Tk 8.6.9 em que as cores por "tag" do Treeview são ignoradas.
        def mapa(opcao):
            return [e for e in estilo.map("Treeview", query_opt=opcao)
                    if e[:2] != ("!disabled", "!selected")]
        try:
            estilo.map("Treeview", foreground=mapa("foreground"), background=mapa("background"))
        except Exception:
            pass

    # ---------------------------------------------------------------- seleção
    def _marcar(self, variaveis: dict, valor: bool):
        for v in variaveis.values():
            v.set(valor)
        self.agendar_resumo()

    def aplicar_perfil(self, chave: str):
        p = PERFIS[chave]
        for v in self.var_versoes.values():
            v.set(True)
        for c, var in self.var_categorias.items():
            var.set(c in p["categorias"])
        self.var_escopo.set(p["escopo"])
        self.atualizar_resumo()
        self.log(f"Perfil aplicado: {p['rotulo']}")

    def alternar_mirrors(self):
        incluir = self.var_mirrors.get()
        definir_mirrors(self.itens, incluir)
        self.atualizar_resumo()
        self.log("Mirrors verificados " + ("incluídos" if incluir else "desligados: só links "
                                           "oficiais da Apple"))

    def escolher_pasta(self):
        inicial = Path(self.var_destino.get()).expanduser()
        while not inicial.exists() and inicial.parent != inicial:
            inicial = inicial.parent
        pasta = self.filedialog.askdirectory(parent=self.root, initialdir=str(inicial),
                                             title="Escolha a pasta onde salvar os updates")
        if pasta:
            self.var_destino.set(str(Path(pasta)))
            self.atualizar_resumo()

    def destino(self) -> Path:
        return Path(self.var_destino.get().strip() or str(destino_padrao())).expanduser()

    def agendar_resumo(self):
        if self._agendado:
            self.root.after_cancel(self._agendado)
        self._agendado = self.root.after(60, self.atualizar_resumo)

    def atualizar_resumo(self):
        self._agendado = None
        versoes = [v for v, var in self.var_versoes.items() if var.get()]
        categorias = [c for c, var in self.var_categorias.items() if var.get()]
        decisoes = ESCOPOS[self.var_escopo.get()][1]
        self.selecao = filtrar(self.itens, versoes, categorias, decisoes)
        base = self.destino()
        if self.servidor:
            self.servidor.base = base
        r = resumir(self.selecao, base)
        faltam = r["bytes"] - r["bytes_existentes"]
        origem = f"{r['arquivos_apple']} Apple oficial"
        if self.var_mirrors.get():
            origem += f" + {r['arquivos_mirror']} de mirrors verificados"
        partes = [
            f"{plural(r['arquivos'], 'arquivo disponível', 'arquivos disponíveis')} para baixar "
            f"({origem}) • tamanho total estimado {fmt_tam(r['bytes'])}",
            f"{r['pendentes']} {'item' if r['pendentes'] == 1 else 'itens'} da seleção ainda sem "
            f"link de download",
        ]
        if r["preservacao"]:
            partes.append(f"{r['preservacao']} só em acervo de preservação (baixar à mão)")
        if r["existentes"]:
            partes.append(f"{r['existentes']} já na pasta ({fmt_tam(r['bytes_existentes'])}); "
                          f"faltam {fmt_tam(faltam)}")
        self.var_resumo.set("   •   ".join(partes[:2]) + ("\n" + "   •   ".join(partes[2:])
                                                         if len(partes) > 2 else ""))
        livre = espaco_livre(base)
        aviso = ""
        if livre is not None and faltam > livre:
            aviso = "   ⚠ espaço livre insuficiente para toda a seleção"
        self.var_espaco.set(("Espaço livre neste disco: " + fmt_tam(livre)) if livre is not None
                            else "Espaço livre: desconhecido")
        if aviso:
            self.var_espaco.set(self.var_espaco.get() + aviso)
        self._preencher_lista(base)

    def _situacao_inicial(self, it: dict, base: Path) -> tuple[str, str]:
        if it["_baixavel"]:
            if arquivo_ja_existe(base, it):
                return "Já está na pasta", "ok"
            return "Pronto para baixar", ""
        if it["status_link"] == "ARQUIVO_PRESERVACAO":
            return "Só em acervo de preservação (manual)", "pendente"
        if it["status_link"] == "PENDENTE_BUSCA":
            return "Sem link — pendente de busca", "pendente"
        return "Não baixável", "pendente"

    def _preencher_lista(self, base: Path):
        self.abas.tab(0, text=f"Itens da seleção ({len(self.selecao)})")
        self.tree.delete(*self.tree.get_children())
        for it in self.selecao:
            situacao, tag = self._situacao_inicial(it, base)
            tam = fmt_tam(it.get("tamanho_bytes")) if it.get("tamanho_bytes") else ""
            fonte = rotulo_fonte(it) if it["_baixavel"] else "—"
            self.tree.insert("", "end", iid=it["id"], tags=(tag,) if tag else (), values=(
                it["os_nome"], it["categoria"], it.get("nome_oficial") or it["id"],
                fonte, tam, situacao))

    def _texto_dica(self, item_id: str) -> str:
        """O que aparece ao passar o mouse em um item: o que ele é e se precisa dele."""
        it = next((i for i in self.selecao if i["id"] == item_id), None)
        if not it:
            return ""
        rotulo = ROTULO_DECISAO.get(it["decisao"], it["decisao"])
        no_lugar = next((i.get("nome_oficial") for i in self.itens if i["id"] == it.get("substituido_por")), None)
        if rotulo == "Não precisa" and no_lugar:
            rotulo += f": use {no_lugar}"
        fim = [rotulo, it["os_nome"]]
        if it.get("tamanho_bytes"):
            fim.append(fmt_tam(it["tamanho_bytes"]))
        return "\n\n".join(x for x in (it.get("nome_oficial") or it["id"], it.get("descricao"),
                                       "  •  ".join(fim)) if x)

    def _mostrar_detalhe(self, _evento=None):
        sel = self.tree.selection()
        if not sel:
            return
        it = next((i for i in self.selecao if i["id"] == sel[0]), None)
        if not it:
            return
        partes = [f"{it['id']}"]
        if it.get("caminho_relativo"):
            partes.append(f"Salvar em: {it['caminho_relativo']}")
        if it["_baixavel"]:
            partes.append(f"Fonte: {rotulo_fonte(it)} — {url_do_item(it)}")
            if it.get("sha1"):
                partes.append(f"SHA-1 esperado: {it['sha1']}")
            if it["_fonte"] == TIPO_MIRROR and it.get("mirror_notas"):
                partes.append(f"Mirror: {it['mirror_notas']}")
        elif it.get("fonte_url"):
            partes.append(f"Referência: {it['fonte_url']}")
        if it.get("notas"):
            partes.append(f"Notas: {it['notas']}")
        self.var_detalhe.set("  |  ".join(partes))

    # ---------------------------------------------------------------- ações
    def log(self, texto: str):
        self.txt_log.configure(state="normal")
        self.txt_log.insert("end", time.strftime("%H:%M:%S  ") + texto + "\n")
        self.txt_log.see("end")
        self.txt_log.configure(state="disabled")

    def _travar_selecao(self, travar: bool):
        estado = "disabled" if travar else "normal"
        if travar:
            self.f_prog.grid()
        for w in self.controles_selecao + self.botoes_perfil + [self.btn_escolher, self.ent_destino]:
            try:
                w.configure(state=estado)
            except self.tk.TclError:
                pass
        self.btn_iniciar.configure(state=estado)
        self.btn_pausar.configure(state="normal" if travar else "disabled", text="Pausar")
        self.btn_cancelar.configure(state="normal" if travar else "disabled")

    def iniciar(self):
        if self.trabalhador and self.trabalhador.is_alive():
            return
        self.atualizar_resumo()
        base = self.destino()
        baixaveis = [it for it in self.selecao if it["_baixavel"]]
        if not baixaveis:
            self.messagebox.showinfo("Nada para baixar",
                                     "A seleção atual não tem nenhum arquivo com link de "
                                     "download disponível.", parent=self.root)
            return
        r = resumir(self.selecao, base)
        faltam = r["bytes"] - r["bytes_existentes"]
        livre = espaco_livre(base)
        texto = (f"Serão processados {plural(len(baixaveis), 'arquivo', 'arquivos')} "
                 f"({fmt_tam(r['bytes'])} no total; faltam {fmt_tam(faltam)}).\n\n"
                 f"Destino:\n{base}\n\nContinuar?")
        if livre is not None and faltam > livre:
            texto = (f"ATENÇÃO: espaço livre insuficiente ({fmt_tam(livre)} livres, "
                     f"{fmt_tam(faltam)} necessários).\n\n") + texto
        if not self.messagebox.askyesno("Iniciar download", texto, parent=self.root):
            return
        try:
            base.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            self.messagebox.showerror("Pasta de destino", f"Não consegui criar a pasta:\n{e}",
                                      parent=self.root)
            return
        self.controle = Controle()
        self.trabalhador = Trabalhador(self.selecao, base, self.fila, self.controle)
        self._travar_selecao(True)
        self.log(f"Início: {plural(len(baixaveis), 'arquivo', 'arquivos')} → {base}")
        self.trabalhador.start()

    def pausar(self):
        if not self.controle:
            return
        if self.controle.pausa.is_set():
            self.controle.pausa.clear()
            self.btn_pausar.configure(text="Pausar")
            self.log("Continuando…")
        else:
            self.controle.pausa.set()
            self.btn_pausar.configure(text="Continuar")
            self.log("Pausando… (o arquivo parcial será mantido)")

    def cancelar(self):
        if self.controle and self.trabalhador and self.trabalhador.is_alive():
            if self.messagebox.askyesno(
                    "Cancelar", "Interromper os downloads agora?\n\nO arquivo que estiver pela "
                    "metade fica guardado (.part) e continua de onde parou na próxima vez.",
                    parent=self.root):
                self.controle.cancelar.set()
                self.controle.pausa.clear()
                self.log("Cancelando…")

    def abrir_destino(self):
        base = self.destino()
        if not base.exists():
            self.messagebox.showinfo("Pasta de destino",
                                     f"A pasta ainda não existe:\n{base}\n\nEla será criada "
                                     "quando o primeiro arquivo for baixado.", parent=self.root)
            return
        try:
            abrir_pasta(base)
        except OSError as e:
            self.messagebox.showerror("Pasta de destino", str(e), parent=self.root)

    def alternar_compartilhamento(self):
        if self.servidor:
            if self._confirmar_parar_envio():
                self._parar_compartilhamento()
            return
        base = self.destino()
        baixando = self.trabalhador and self.trabalhador.is_alive()
        n = len(arquivos_compartilhaveis(base, self.itens))
        if not n and not baixando:
            self.messagebox.showinfo("Compartilhar na rede",
                                     f"Ainda não há arquivos prontos em:\n{base}\n\nBaixe os "
                                     "updates primeiro e depois compartilhe.", parent=self.root)
            return
        try:
            self.servidor = ServidorLocal(base, self.itens, lambda t: self.fila.put(("log", t)))
        except OSError as e:
            self.messagebox.showerror("Compartilhar na rede",
                                      f"Não consegui abrir uma porta de rede:\n{e}",
                                      parent=self.root)
            return
        self.servidor.iniciar()
        porta = self.servidor.porta
        urls = [f"http://{ip}:{porta}/" for ip in enderecos_locais()]
        if urls:
            texto = ("Compartilhando. No Mac antigo, ligado à mesma rede, abra no navegador:  "
                     + "  ou  ".join(urls))
        else:
            texto = ("Compartilhando, mas não achei o endereço deste computador. Veja o IP nas "
                     f"preferências de Rede e abra no Mac antigo http://IP:{porta}/")
        self.lbl_compartilhar.configure(text=texto)
        self.lbl_compartilhar.pack(anchor="w", pady=(6, 0))
        self.btn_compartilhar.configure(text="Parar Compartilhamento")
        self.log(f"{texto} — {plural(n, 'arquivo pronto', 'arquivos prontos')}")

    def ler_meus_arquivos(self):
        """Pergunta em que pasta estão os instaladores do usuário e já faz a leitura dela."""
        if self.analise and self.analise.is_alive():
            return
        inicial = self.destino()
        while not inicial.exists() and inicial.parent != inicial:
            inicial = inicial.parent
        pasta = self.filedialog.askdirectory(parent=self.root, initialdir=str(inicial), mustexist=True,
                                             title="Mostre a pasta onde estão os seus instaladores")
        if pasta:
            self.analisar_rota(Path(pasta))

    def analisar_rota(self, meus: Path | None = None):
        """Ver o Que Instalar na pasta de destino ou, com `meus`, na pasta que o usuário mostrou
        (todas as versões; o destino dos downloads não muda)."""
        if self.analise and self.analise.is_alive():
            return
        if self.trabalhador and self.trabalhador.is_alive():
            self.messagebox.showinfo("Ver o que instalar", "Espere o download terminar e "
                                     "depois clique de novo.", parent=self.root)
            return
        try:
            import rota_limpa
        except ImportError as e:
            self.messagebox.showerror("Ver o que instalar", f"Módulo de análise indisponível:\n{e}",
                                      parent=self.root)
            return
        base, destino = meus or self.destino(), self.destino()
        todas = [v for v, _, _ in VERSOES]
        versoes = todas if meus else [v for v, var in self.var_versoes.items() if var.get()] or todas
        if not meus and not rota_limpa.listar_pacotes(base, self.itens, versoes):
            self.messagebox.showinfo("Ver o que instalar",
                                     f"Ainda não há instaladores em:\n{base}\n\nBaixe os "
                                     "updates ou, se você já tem instaladores em outra "
                                     "pasta, clique em Ler Meus Arquivos.", parent=self.root)
            return
        if sys.platform != "darwin" and not rota_limpa.achar_7z():
            self.log("Aviso: fora do macOS os .dmg e .pkg só abrem com o 7-Zip instalado; os que "
                     "não abrirem aparecem como 'não analisado' no relatório.")
        self.f_prog.grid()
        self.btn_analisar.configure(state="disabled", text="Verificando…")
        self.btn_ler.configure(state="disabled")
        self.log(f"Lendo os instaladores de {base} (nada é movido, alterado nem apagado)…")

        def rodar():
            try:
                res = rota_limpa.analisar_pasta(
                    base, self.itens, versoes,
                    lambda n, t, it: self.fila.put(("analise_progresso", n, t,
                                                    it.get("arquivo_destino") or it["id"])))
                try:
                    saidas = rota_limpa.gravar_relatorios(res, base)
                except OSError:  # CD, disco NTFS no Mac etc.: a pasta lida não aceita gravação
                    if not meus:
                        raise
                    destino.mkdir(parents=True, exist_ok=True)
                    saidas = rota_limpa.gravar_relatorios(res, destino)
                res["lido_de"] = meus
                self.fila.put(("analise_fim", res, saidas, None))
            except Exception as e:  # mostra o erro na janela em vez de sumir na thread
                self.fila.put(("analise_fim", None, None, f"{e.__class__.__name__}: {e}"))

        self.analise = threading.Thread(target=rodar, daemon=True)
        self.analise.start()

    def _fim_analise(self, res, saidas, erro):
        self.btn_analisar.configure(state="normal", text="Ver o Que Instalar")
        self.btn_ler.configure(state="normal")
        self.var_atual.set("Arquivo atual: —")
        self.var_atual_det.set("")
        self.pb_atual.configure(value=0)
        if erro:
            self.log(f"A verificação falhou: {erro}")
            self.messagebox.showerror("Ver o que instalar", f"A verificação falhou:\n{erro}",
                                      parent=self.root)
            return
        import rota_limpa
        linhas = []
        for v, entradas in res["versoes"].items():
            rota = sum(1 for e in entradas if e.get("ordem"))
            dispensa = sum(1 for e in entradas if e["decisao"] in (
                rota_limpa.PULAR_COBERTO, rota_limpa.PULAR_COMBO, rota_limpa.PULAR_IDENTICO,
                rota_limpa.NAO_INSTALA))
            falhas = sum(1 for e in entradas if e["decisao"] == rota_limpa.NAO_ANALISADO)
            div = sum(1 for e in entradas if e.get("concorda_catalogo") is False)
            nome = entradas[0]["item"].get("os_nome") if entradas else v
            linhas.append(f"{nome}: instalar {rota}, não precisa {dispensa}"
                          + (f", não consegui abrir {falhas}" if falhas else "")
                          + (f", {div} diferente(s) do catálogo" if div else ""))
        if res.get("lido_de"):
            self._fim_leitura(res, saidas, linhas)
            return
        raros = len(rota_limpa._raros(res))
        if raros:
            linhas.append(f"\n{plural(raros, 'arquivo da pasta não está', 'arquivos da pasta não estão')} "
                          f"nos downloads do app. O log {saidas['inventario'].name}, na mesma pasta, "
                          "traz a lista para enviar.")
        scripts = saidas.get("scripts") or {}
        if scripts:
            linhas.append("\nPara instalar sozinho no Mac antigo, leve a pasta para ele e dê dois "
                          "cliques em " + ", ".join(c.name for c in scripts.values()) + ".")
        self.log("O que instalar — " + " | ".join(l.strip() for l in linhas))
        if self.messagebox.askyesno(
                "O que instalar", "\n".join(linhas) + f"\n\nA lista completa, na ordem, está em:\n"
                f"{saidas['html']}\n\nAbrir agora?", parent=self.root):
            import webbrowser
            webbrowser.open(saidas["html"].resolve().as_uri())

    def _fim_leitura(self, res, saidas, linhas):
        """Resultado do botão Ler Meus Arquivos: quantos achou e onde está o log para enviar."""
        import rota_limpa
        achados, raros, log = len(res["inventario"]), len(rota_limpa._raros(res)), saidas["inventario"]
        if not achados:
            self.log(f"Nenhum instalador encontrado em {res['lido_de']}")
            self.messagebox.showinfo("Ler meus arquivos", "Não achei nenhum instalador (.dmg, .pkg, "
                                     f".zip, .iso…) em:\n{res['lido_de']}", parent=self.root)
            return
        texto = (f"Li {plural(achados, 'instalador', 'instaladores')}. "
                 f"{raros} o app ainda não sabe baixar.")
        self.log(f"{texto} Log: {log}" + "".join(f" | {l}" for l in linhas))
        if self.messagebox.askyesno(
                "Ler meus arquivos", f"{texto}\n\n" + "\n".join(linhas) + "\n\nO log para enviar é "
                f"este arquivo:\n{log}\n\nA ordem de instalação está em {saidas['html'].name}, na "
                "mesma pasta.\n\nAbrir a pasta agora?", parent=self.root):
            abrir_pasta(log.parent)

    def _confirmar_parar_envio(self) -> bool:
        return not (self.servidor and self.servidor.ativos) or self.messagebox.askyesno(
            "Compartilhar na rede", "O Mac antigo ainda está baixando um arquivo. Parar mesmo "
            "assim?", parent=self.root)

    def _parar_compartilhamento(self):
        if self.servidor:
            self.servidor.parar()
            self.servidor = None
            self.lbl_compartilhar.pack_forget()
            self.btn_compartilhar.configure(text="Compartilhar na Rede")
            self.log("Compartilhamento encerrado")

    def ao_fechar(self):
        if not self._confirmar_parar_envio():
            return
        if self.trabalhador and self.trabalhador.is_alive():
            if not self.messagebox.askyesno(
                    "Sair", "Há um download em andamento. Deseja interromper e sair?\n\nO "
                    "arquivo parcial (.part) fica guardado e será retomado na próxima vez.",
                    parent=self.root):
                return
            self.controle.cancelar.set()
            self.controle.pausa.clear()
            self.trabalhador.join(timeout=5)
        self._parar_compartilhamento()
        self.root.destroy()

    # ---------------------------------------------------------------- fila
    def _definir_situacao(self, item_id: str, texto: str, tag: str = ""):
        if self.tree.exists(item_id):
            self.tree.set(item_id, "situacao", texto)
            self.tree.item(item_id, tags=(tag,) if tag else ())

    def _processar_fila(self):
        try:
            for _ in range(200):
                msg = self.fila.get_nowait()
                self._tratar(msg)
        except self.queue_mod.Empty:
            pass
        self.root.after(120, self._processar_fila)

    def _tratar(self, msg):
        tipo = msg[0]
        if tipo == "log":
            self.log(msg[1])
        elif tipo == "item_inicio":
            _, item_id, n, total, concluidos, total_bytes = msg
            it = next((i for i in self.itens if i["id"] == item_id), {})
            self.var_atual.set(f"Arquivo atual ({n} de {total}): {it.get('arquivo_destino')}")
            self.var_atual_det.set("conectando…")
            self.pb_atual.configure(value=0)
            self._atualizar_geral(n, total, concluidos, total_bytes)
            self._definir_situacao(item_id, "Baixando…", "ativo")
            if self.tree.exists(item_id):
                self.tree.see(item_id)
            self._n_atual, self._total_atual = n, total
        elif tipo == "progresso":
            _, item_id, feito, alvo, vel, base_bytes, total_bytes = msg
            if alvo:
                self.pb_atual.configure(value=min(1000, feito * 1000 // max(alvo, 1)))
                det = f"{fmt_tam(feito)} de {fmt_tam(alvo)} ({feito * 100 / alvo:.0f}%)"
                if vel > 0:
                    det += f" — {fmt_tam(vel)}/s — faltam ~{fmt_tempo((alvo - feito) / vel)}"
            else:
                det = f"{fmt_tam(feito)}"
            self.var_atual_det.set(det)
            self._atualizar_geral(getattr(self, "_n_atual", 0), getattr(self, "_total_atual", 0),
                                  base_bytes + feito, total_bytes)
        elif tipo == "analise_progresso":
            _, n, total, nome = msg
            self.var_atual.set(f"Verificando ({n} de {total}): {nome}")
            self.var_atual_det.set("abrindo o pacote para ler o que ele instala (sem instalar)…")
            self.pb_atual.configure(value=min(1000, n * 1000 // max(total, 1)))
        elif tipo == "analise_fim":
            _, res, saidas, erro = msg
            self._fim_analise(res, saidas, erro)
        elif tipo == "item_hash":
            self.var_atual_det.set("calculando SHA-256…")
        elif tipo == "item_fim":
            _, item_id, situacao, erro = msg
            mapa = {"BAIXADO": ("Baixado ✓", "ok"), "JA_EXISTIA": ("Já estava na pasta ✓", "ok"),
                    "FALHOU": ("Falhou ✗ — " + erro[:80], "falha"),
                    "CANCELADO": ("Interrompido (retoma depois)", "falha")}
            texto, tag = mapa.get(situacao, (situacao, ""))
            self._definir_situacao(item_id, texto, tag)
        elif tipo == "fim":
            resumo = msg[1]
            self._travar_selecao(False)
            self.pb_atual.configure(value=0)
            self.var_atual.set("Arquivo atual: —")
            self.var_atual_det.set("")
            titulo = "Download interrompido" if resumo["cancelado"] else "Download concluído"
            texto = (f"Baixados agora: {resumo['baixados']} ({fmt_tam(resumo['bytes_baixados'])})\n"
                     f"Já estavam na pasta: {resumo['existentes']}\n"
                     f"Falhas: {resumo['falhas']}\n\n"
                     f"Relatório e somas SHA-256 gravados em:\n{self.destino()}\n"
                     f"({NOME_RELATORIO} e {NOME_CHECKSUMS})")
            if resumo["falhas"]:
                texto += "\n\nPara tentar de novo os que falharam, clique em Iniciar Download."
            self.log(titulo + " — " + texto.replace("\n", " "))
            self.atualizar_resumo_sem_lista()
            self.messagebox.showinfo(titulo, texto, parent=self.root)

    def atualizar_resumo_sem_lista(self):
        # Recalcula o resumo mantendo as situações finais visíveis na lista.
        situacoes = {iid: (self.tree.set(iid, "situacao"), self.tree.item(iid, "tags"))
                     for iid in self.tree.get_children()}
        self.atualizar_resumo()
        for iid, (texto, tags) in situacoes.items():
            if self.tree.exists(iid) and texto.startswith(("Baixado", "Falhou", "Interrompido")):
                self.tree.set(iid, "situacao", texto)
                self.tree.item(iid, tags=tags)

    def _atualizar_geral(self, n, total, feito_bytes, total_bytes):
        if total_bytes:
            self.pb_geral.configure(value=min(1000, feito_bytes * 1000 // total_bytes))
            self.var_geral.set(f"Progresso geral: arquivo {n} de {total} — {fmt_tam(feito_bytes)} "
                               f"de {fmt_tam(total_bytes)} ({feito_bytes * 100 / total_bytes:.0f}%)")
        else:
            self.var_geral.set(f"Progresso geral: arquivo {n} de {total}")


# ======================================================================================
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Baixador de updates oficiais do Mac OS X 10.0–10.5 (PowerPC).",
        epilog="Sem --dry-run, abre a janela do aplicativo.")
    ap.add_argument("--dry-run", action="store_true",
                    help="valida catálogo, pastas e tamanhos sem abrir janela e sem baixar")
    ap.add_argument("--perfil", choices=list(PERFIS), default="tudo",
                    help="perfil usado no --dry-run (padrão: tudo)")
    ap.add_argument("--versoes", help="ex.: 10.4,10.5 ou tiger,leopard (padrão: todas)")
    ap.add_argument("--categorias", help="ex.: sistema,seguranca (padrão: as do perfil)")
    ap.add_argument("--destino", help="pasta de destino (padrão: ~/Downloads/Mac_OS_X_PPC_Updates, "
                                      "ou raw_downloads/organizado se já tiver arquivos de versões antigas)")
    ap.add_argument("--catalogo", help="caminho alternativo do catalogo_unificado.json")
    grupo = ap.add_mutually_exclusive_group()
    grupo.add_argument("--incluir-mirrors", dest="sem_mirrors", action="store_false",
                       help="usa mirrors diretos verificados (Archive.org / sdfox7) para itens "
                            "removidos pela Apple (padrão)")
    grupo.add_argument("--sem-mirrors", dest="sem_mirrors", action="store_true",
                       help="usa somente links oficiais da Apple")
    ap.set_defaults(sem_mirrors=False)
    ap.add_argument("--compartilhar", action="store_true",
                    help="serve a pasta de destino na rede local para o Mac antigo, sem abrir "
                         "janela (Ctrl+C encerra)")
    ap.add_argument("--porta", type=int, help="porta do --compartilhar (padrão: 8000 ou a "
                                              "próxima livre)")
    ap.add_argument("--analisar", action="store_true",
                    help="abre os pacotes já baixados (só leitura) e diz o que instalar, em que "
                         "ordem, e o que não precisa; grava O_QUE_INSTALAR.html na pasta")
    ap.add_argument("--detalhado", action="store_true", help="no --dry-run, lista cada arquivo")
    args = ap.parse_args(argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            try:
                fluxo.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
    if args.dry_run:
        return executar_dry_run(args)
    if args.compartilhar:
        return executar_compartilhar(args)
    if args.analisar:
        return executar_analise(args)
    return executar_interface(args)


if __name__ == "__main__":
    sys.exit(main())
