# -*- coding: utf-8 -*-
"""O que instalar (a "rota limpa" do projeto), calculado a partir dos pacotes já baixados.

Faz o papel que o Software Update da Apple fazia on-line: para cada versão do Mac OS X,
diz o que instalar depois do Combo, em que ordem, e o que pode ser pulado porque já
está dentro de outro pacote. Cada conclusão vem com a prova tirada dos próprios
pacotes:

  * Archive.bom / Bom     lista de arquivos (com data e checksum) que o pacote instala.
                          Se TODOS os arquivos do pacote A estão no pacote B com data
                          igual ou mais nova, B cobre A e A pode ser pulado. Também vale
                          para a SOMA dos pacotes que ficam na rota, se os scripts de
                          instalação de A (postflight, *_actions) vierem iguais neles.
  * InstallationCheck,    regras de versão do sistema (ex.: "recusa se ProductVersion <
    VolumeCheck,          10.3") e recibos citados. Um pacote que não instala no sistema
    IFRequirementDicts,   final (ex.: 10.3.9) fica fora da rota ou vai antes do Combo. Um
    Distribution          pacote exigido por recibo vem sempre antes de quem o exige.
  * ReadMe / Welcome      texto da Apple, mostrado como evidência (ex.: menções a outros
                          Security Updates).

Nada é executado: os pacotes são abertos só para leitura (hdiutil/pkgutil no macOS,
7-Zip em outros sistemas) e os scripts são lidos como texto. O catálogo NÃO é alterado:
o relatório só sugere, e diverge do catálogo quando a prova dos arquivos mostra outra
coisa.

Uso pelo app: baixador_macosx_ppc.py --analisar  (ou o botão "Ver o Que Instalar").
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import html
import importlib.util
import io
import json
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
from itertools import groupby
from pathlib import Path
from types import SimpleNamespace

APP_DIR = Path(__file__).resolve().parent
REPO_DIR = APP_DIR.parent

NOME_HTML = "O_QUE_INSTALAR.html"
NOME_CSV = "o_que_instalar.csv"
NOME_JSON = "o_que_instalar.json"
NOME_INVENTARIO = "INVENTARIO_DA_PASTA.csv"
NOME_CACHE = ".analise_cache.json"
QUICKTIME = "System/Library/Frameworks/QuickTime.framework/Versions/A/QuickTime"
# O que outros pacotes conferem antes de instalar: tipo da regra -> (arquivo de quem traz a versão
# nova, textos que aparecem na verificação de quem confere, nome).
CONFERIDOS = {
    "quicktime": (QUICKTIME, ("QuickTime.framework", "QuickTime Player.app"), "do QuickTime"),
    # O iSync 1.5 (10.3) recusa sem o CALCore 1.5, que vem no iCal 1.5.5.
    "calcore": ("System/Library/PrivateFrameworks/CALCore.framework/Versions/A/CALCore",
                ("CALCore.framework",), "do iCal"),
}
VERSAO_CACHE = 8  # aumente sempre que a leitura das fichas mudar

# Sistema de partida (mídia base) e de chegada (depois do Combo final) de cada versão.
VERSAO_BASE = {"10.0": "10.0", "10.1": "10.1", "10.2": "10.2", "10.3": "10.3",
               "10.4": "10.4", "10.5": "10.5"}
VERSAO_FINAL = {"10.0": "10.0.4", "10.1": "10.1.5", "10.2": "10.2.8", "10.3": "10.3.9",
                "10.4": "10.4.11", "10.5": "10.5.8"}

CATEGORIAS_ROTA = ("Sistema e Combos", "Segurança", "Java e Runtimes")

LIMITE_TEXTO = 2_000_000          # bytes lidos de um script/ReadMe
LIMITE_EXTRACAO = 6 * 1024 ** 3   # teto de bytes extraídos de um .tar/.zip
TIMEOUT_FERRAMENTA = 900          # segundos (hdiutil/pkgutil/7-Zip)

# Decisões calculadas
# Situações calculadas (texto mostrado ao usuário)
INSTALAR = "Instalar"
ANTES_COMBO = "Instalar antes do Combo"
PULAR_COBERTO = "Não precisa — já incluído em outro"
PULAR_COMBO = "Não precisa — já vem no Combo"
PULAR_IDENTICO = "Não precisa — cópia repetida"
NAO_INSTALA = "Não instala nesta versão"
NAO_ANALISADO = "Não consegui abrir"
SEM_ARQUIVOS = "Instalar (sem lista de arquivos para comparar)"

# Como a decisão do catálogo aparece para o usuário.
ROTULO_CATALOGO = {"INSTALAR": "Essencial", "CONDICIONAL": "Opcional",
                   "PULAR — COMBO": "Não precisa (já vem no Combo)",
                   "PULAR — SUBSTITUÍDO": "Não precisa (existe um mais novo)", "HISTÓRICO": "Histórico"}

DECISAO_CATALOGO_EQUIVALENTE = {
    INSTALAR: {"INSTALAR", "CONDICIONAL"},
    ANTES_COMBO: {"INSTALAR", "CONDICIONAL"},
    SEM_ARQUIVOS: {"INSTALAR", "CONDICIONAL"},
    PULAR_COBERTO: {"PULAR — SUBSTITUÍDO", "PULAR — COMBO", "HISTÓRICO"},
    PULAR_COMBO: {"PULAR — COMBO", "PULAR — SUBSTITUÍDO", "HISTÓRICO"},
    PULAR_IDENTICO: {"PULAR — SUBSTITUÍDO", "PULAR — COMBO", "CONDICIONAL", "HISTÓRICO"},
    NAO_INSTALA: {"PULAR — SUBSTITUÍDO", "PULAR — COMBO", "HISTÓRICO", "EXCLUIR — SERVER"},
}


class ErroAnalise(Exception):
    pass


# ======================================================================================
# Leitor de BOM (reaproveita scripts/maclib/bom.py, só biblioteca padrão)
# ======================================================================================
_BOM = None


def leitor_bom():
    global _BOM
    if _BOM is None:
        caminho = REPO_DIR / "scripts" / "maclib" / "bom.py"
        if not caminho.is_file():
            raise ErroAnalise(f"leitor de BOM não encontrado: {caminho}")
        spec = importlib.util.spec_from_file_location("_rota_limpa_bom", caminho)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod  # necessário para o @dataclass do módulo
        spec.loader.exec_module(mod)
        _BOM = mod
    return _BOM


def arquivos_do_bom(caminho: Path) -> dict[str, list]:
    """{caminho_relativo: [mtime, checksum]} só dos arquivos comuns do BOM."""
    dados = caminho.read_bytes()
    if dados[:8] != b"BOMStore":
        return {}
    bom = leitor_bom()
    saida = {}
    for e in bom.BOMReader(dados).entries():
        if e.type != "file":
            continue
        p = e.path[2:] if e.path.startswith("./") else e.path.lstrip("/")
        if not p or p.split("/")[-1].startswith("._"):
            continue
        saida[p] = [int(e.mtime), int(e.checksum or 0)]
    return saida


# ======================================================================================
# Versões e regras
# ======================================================================================
def vtupla(v: str) -> tuple:
    partes = []
    for x in re.split(r"[.\-]", str(v).strip()):
        partes.append(int(x) if x.isdigit() else 0)
    while len(partes) < 3:
        partes.append(0)
    return tuple(partes[:6])


_OPS = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b,
        ">=": lambda a, b: a >= b, "==": lambda a, b: a == b, "=": lambda a, b: a == b,
        "!=": lambda a, b: a != b, "lt": lambda a, b: a < b, "le": lambda a, b: a <= b,
        "gt": lambda a, b: a > b, "ge": lambda a, b: a >= b, "eq": lambda a, b: a == b,
        "ne": lambda a, b: a != b}
_OP_TEXTO = {"lt": "<", "le": "<=", "gt": ">", "ge": ">=", "eq": "==", "ne": "!=", "=": "=="}


def _compara_versao(versao_sistema: str, op: str, valor: str) -> bool | None:
    """Compara como o CheckVersion da Apple: só até o 3.º componente."""
    f = _OPS.get(op)
    if not f:
        return None
    return f(vtupla(versao_sistema)[:3], vtupla(valor)[:3])


def regra_permite(regra: dict, versao_sistema: str) -> bool | None:
    """True/False se a regra de versão do sistema deixa instalar; None se não se aplica."""
    if regra.get("tipo") != "sistema" or regra.get("chave") != "ProductVersion":
        return None
    cond = _compara_versao(versao_sistema, regra["op"], regra["valor"])
    if cond is None:
        return None
    return (not cond) if regra["efeito"] == "recusa" else cond


def instala_em(ficha: dict, versao_sistema: str) -> tuple[bool, list[str]]:
    motivos = []
    for r in ficha.get("regras", []):
        ok = regra_permite(r, versao_sistema)
        if ok is False:
            motivos.append(r["texto"])
    return (not motivos), motivos


def ficha_no_sistema(ficha: dict, versao_sistema: str) -> tuple[dict, list[str]]:
    """Tira da ficha as partes (subpacotes) que não instalam nesse sistema.

    Num .mpkg, a recusa de um subpacote só desliga aquela parte: o iTunes 7.7.1 instala no
    10.3.9 sem o suporte ao iPhone, que exige o 10.4. Só quando as partes recusadas levam a
    maior parte dos arquivos é que o pacote inteiro conta como "não instala" (a recusa delas
    passa a valer para o todo). Devolve (ficha ajustada, avisos)."""
    recusadas = [(p, instala_em(p, versao_sistema)[1]) for p in ficha.get("partes") or []]
    recusadas = [(p, m) for p, m in recusadas if m]
    if not recusadas:
        return ficha, []
    fora = {a for p, _ in recusadas for a in p["arquivos"]}
    arquivos = {a: v for a, v in ficha["arquivos"].items() if a not in fora}
    if 2 * len(arquivos) < len(ficha["arquivos"]) or not arquivos:
        regras = [r for p, _ in recusadas for r in p["regras"]]
        return {**ficha, "regras": ficha["regras"] + regras}, []
    return {**ficha, "arquivos": arquivos}, [
        f"a parte {p['nome']} não instala no {versao_sistema} ({m[0]}); o resto do pacote instala"
        for p, m in recusadas]


# ======================================================================================
# Texto: RTF, HTML, .strings
# ======================================================================================
_DESTINOS_RTF = {"fonttbl", "colortbl", "stylesheet", "info", "pict", "expandedcolortbl",
                 "listtable", "listoverridetable", "rsidtbl", "generator", "header", "footer"}


def rtf_para_texto(rtf: str) -> str:
    saida, pilha, pular, i, n = [], [], False, 0, len(rtf)
    while i < n:
        c = rtf[i]
        if c == "{":
            pilha.append(pular)
            i += 1
            if rtf.startswith("\\*", i):
                pular = True
            else:
                m = re.match(r"\\([a-z]+)", rtf[i:])
                if m and m.group(1) in _DESTINOS_RTF:
                    pular = True
            continue
        if c == "}":
            pular = pilha.pop() if pilha else False
            i += 1
            continue
        if c == "\\":
            if rtf.startswith("\\'", i) and i + 4 <= n:
                if not pular:
                    try:
                        saida.append(bytes.fromhex(rtf[i + 2:i + 4]).decode("mac_roman"))
                    except ValueError:
                        pass
                i += 4
                continue
            m = re.match(r"\\([a-z]+)(-?\d+)? ?", rtf[i:])
            if m:
                palavra = m.group(1)
                if not pular:
                    if palavra in ("par", "line", "pard", "row"):
                        saida.append("\n")
                    elif palavra == "tab":
                        saida.append("\t")
                    elif palavra == "u" and m.group(2):
                        try:
                            saida.append(chr(int(m.group(2)) % 65536))
                        except ValueError:
                            pass
                i += len(m.group(0))
                continue
            if i + 1 < n:
                prox = rtf[i + 1]
                if not pular and prox in "\\{}":
                    saida.append(prox)
                elif not pular and prox == "\n":
                    saida.append("\n")
                i += 2
                continue
            i += 1
            continue
        if not pular and c not in "\r\n":
            saida.append(c)
        i += 1
    texto = "".join(saida)
    return re.sub(r"\n\s*\n+", "\n\n", texto).strip()


def html_para_texto(texto: str) -> str:
    texto = re.sub(r"(?is)<(script|style).*?</\1>", " ", texto)
    texto = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>", "\n", texto)
    texto = html.unescape(re.sub(r"<[^>]+>", " ", texto))
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n\n", texto)).strip()


def ler_texto(caminho: Path) -> str:
    try:
        b = caminho.read_bytes()[:LIMITE_TEXTO]
    except OSError:
        return ""
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"):
        t = b.decode("utf-16", "replace")
    else:
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError:
            t = b.decode("mac_roman", "replace")
    nome = caminho.name.lower()
    if nome.endswith(".rtf") or t.lstrip().startswith("{\\rtf"):
        return rtf_para_texto(t)
    if nome.endswith((".html", ".htm")):
        return html_para_texto(t)
    return t


def carregar_plist(caminho: Path) -> dict:
    try:
        dados = plistlib.loads(caminho.read_bytes()[:LIMITE_TEXTO])
        return dados if isinstance(dados, dict) else {}
    except Exception:
        return {}


# ======================================================================================
# Abertura dos arquivos baixados (somente leitura)
# ======================================================================================
def tipo_arquivo(caminho: Path) -> str:
    try:
        with caminho.open("rb") as fh:
            cab = fh.read(4096)
            fh.seek(0, 2)
            tam = fh.tell()
            fh.seek(max(0, tam - 512))
            cauda = fh.read(512)
    except OSError:
        return "ilegivel"
    if cauda[:4] == b"koly" or cab[:4] == b"koly":
        return "udif"
    if cab[:4] == b"xar!":
        return "xar"
    if cab[257:262] == b"ustar":
        return "tar"
    if cab[1024:1026] in (b"H+", b"HX"):
        return "hfs"
    if cab[:4] == b"PK\x03\x04":
        return "zip"
    if cab[:2] == b"\x1f\x8b":
        return "gzip"
    if cab[:3] == b"BZh":
        return "bzip2"
    if len(cab) >= 128 and cab[0] == 0 and cab[74] == 0 and cab[82] == 0 and 1 <= cab[1] <= 63:
        dados = int.from_bytes(cab[83:87], "big")
        if 0 < dados <= tam:
            return "macbinary"
    return "desconhecido"


def achar_7z() -> str | None:
    # O 7-Zip instalado vem antes do PATH: outros programas (ex.: Universal Extractor) põem no
    # PATH cópias antigas do 7z, como a 9.13 de 2010, que abrem os pacotes de outro jeito.
    candidatos = []
    bases = (os.environ.get("ProgramFiles", r"C:\Program Files"),
             os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) \
        if os.name == "nt" else ()
    candidatos += [os.path.join(b, "7-Zip", "7z.exe") for b in bases]
    candidatos += [shutil.which("7z"), shutil.which("7za"), shutil.which("7zz")]
    candidatos += [os.path.join(b, "Universal Extractor", "bin", "7z.exe") for b in bases]
    for c in candidatos:
        if c and os.path.isfile(c):
            return c
    return None


_RESUMO_7Z = re.compile(r"^(sub items errors|errors|archives with errors|warnings)\s*:\s*\d*$", re.I)


def _erros_do_7z(saida: str) -> tuple[list[str], list[str]]:
    """Separa a saída do 7-Zip em (erros de verdade, atalhos perigosos ignorados).

    As linhas de resumo ("Errors: 2", "Sub items Errors: 2") não contam como erro.
    """
    erros, atalhos = [], []
    for linha in saida.splitlines():
        l = linha.strip()
        baixo = l.lower()
        if not l or _RESUMO_7Z.match(l):
            continue
        if "dangerous link path" in baixo:
            atalhos.append(l)
        elif "error" in baixo or "can not" in baixo or "cannot" in baixo:
            erros.append(l)
    return erros, atalhos


def _extrair_tar_seguro(arq: Path, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    total = 0
    base = destino.resolve()
    with tarfile.open(arq) as tf:
        for m in tf:
            nome = m.name.replace("\\", "/")
            if nome.startswith("/") or ".." in nome.split("/") or not (m.isfile() or m.isdir()):
                continue
            alvo = (destino / nome).resolve()
            if alvo != base and base not in alvo.parents:
                continue
            if m.isdir():
                alvo.mkdir(parents=True, exist_ok=True)
                continue
            total += m.size
            if total > LIMITE_EXTRACAO:
                raise ErroAnalise("conteúdo do .tar grande demais")
            alvo.parent.mkdir(parents=True, exist_ok=True)
            with tf.extractfile(m) as src, alvo.open("wb") as dst:
                shutil.copyfileobj(src, dst, 1 << 20)


def _extrair_zip_seguro(arq: Path, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    base = destino.resolve()
    total = 0
    with zipfile.ZipFile(arq) as zf:
        for info in zf.infolist():
            nome = info.filename.replace("\\", "/")
            if nome.startswith("/") or ".." in nome.split("/") or nome.startswith("__MACOSX/"):
                continue
            alvo = (destino / nome).resolve()
            if alvo != base and base not in alvo.parents:
                continue
            if nome.endswith("/"):
                alvo.mkdir(parents=True, exist_ok=True)
                continue
            total += info.file_size
            if total > LIMITE_EXTRACAO:
                raise ErroAnalise("conteúdo do .zip grande demais")
            alvo.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, alvo.open("wb") as dst:
                shutil.copyfileobj(src, dst, 1 << 20)


# Scripts de instalação de um bundle (fazem trabalho que não aparece no BOM).
_NOMES_SCRIPT = ("preflight", "postflight", "preinstall", "postinstall", "preupgrade", "postupgrade")

# Só o que a análise precisa (usados com so_metadados=True, num HFS de dentro de um .dmg).
# Os scripts de instalação entram para a cobertura combinada valer igual no Windows e no Mac.
_PADROES_7Z = ["*.bom", "Bom", "*.plist", "InstallationCheck", "VolumeCheck", "*.strings",
               "*.rtf", "*.rtfd", "*.html", "*.htm", "*.txt", "Distribution", "PackageInfo",
               "*.dist", "*.info", "*.pkg", "*.mpkg",
               *_NOMES_SCRIPT, "*_actions", "*_actions/*", "Scripts"]
# O payload nunca é extraído. Precisa de -xr!: o 7-Zip trata "*.pkg" que casa com a PASTA de
# um bundle como a pasta inteira, com o Archive.pax.gz junto. Um .pkg flat (arquivo xar)
# continua saindo inteiro, porque é ele que se abre depois.
_EXCLUIR_7Z = ["*.pax.gz", "*.pax.bz2", "*.pax", "Payload"]


RECUSA_SLA = b"qn\n"  # resposta ao contrato de licença do hdiutil: sai do paginador e recusa


def _texto_saida(r: subprocess.CompletedProcess) -> str:
    return (r.stderr or b"").decode("utf-8", "replace").strip()


def pontos_de_montagem(saida: bytes) -> list[Path]:
    """Lê o -plist do `hdiutil attach`. Tolera texto antes ou depois do plist (o contrato de
    licença, quando aparece, sai no mesmo stdout)."""
    ini, fim = saida.find(b"<?xml"), saida.rfind(b"</plist>")
    if ini < 0 or fim < ini:
        return []
    try:
        info = plistlib.loads(saida[ini:fim + len(b"</plist>")])
    except Exception:
        return []
    return [Path(e["mount-point"]) for e in info.get("system-entities", []) if e.get("mount-point")]


class Abridor:
    """Abre um arquivo baixado e devolve as pastas onde procurar pacotes."""

    def __init__(self, trabalho: Path):
        self.trabalho = trabalho
        self.mac = sys.platform == "darwin"
        self.sete = None if self.mac else achar_7z()
        self.montagens: list[Path] = []
        self._n = 0

    def _novo_dir(self, prefixo: str) -> Path:
        self._n += 1
        d = self.trabalho / f"{prefixo}{self._n}"
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _rodar(self, cmd: list[str], entrada: bytes | None = None) -> subprocess.CompletedProcess:
        if entrada is None:
            return subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL,
                                  timeout=TIMEOUT_FERRAMENTA)
        return subprocess.run(cmd, capture_output=True, input=entrada, timeout=TIMEOUT_FERRAMENTA)

    # ---------------------------------------------------------------- macOS
    def _hdiutil_attach(self, img: Path, ponto: Path) -> subprocess.CompletedProcess:
        # "q" sai do paginador do contrato e "n" o RECUSA: o hdiutil nunca fica esperando
        # resposta, e o app nunca aceita uma licença no lugar do usuário.
        return self._rodar(["hdiutil", "attach", "-readonly", "-nobrowse", "-noautoopen",
                            "-noverify", "-mountrandom", str(ponto), "-plist", str(img)],
                           entrada=RECUSA_SLA)

    def _hdiutil(self, arq: Path) -> Path:
        ponto = self._novo_dir("mnt")
        r = self._hdiutil_attach(arq, ponto)
        if r.returncode != 0:
            msg = _texto_saida(r)
            # Muitos .dmg antigos da Apple têm contrato de licença (SLA). Como o Homebrew faz,
            # converte a imagem para uma cópia temporária sem contrato (CD/DVD "master", só
            # leitura) e monta a cópia. A conversão também recebe "qn": se pedir o contrato,
            # ela falha em vez de travar.
            pasta = self._novo_dir("sla")
            copia = pasta / "imagem.cdr"
            c = self._rodar(["hdiutil", "convert", "-quiet", "-format", "UDTO", "-o", str(copia),
                             str(arq)], entrada=RECUSA_SLA)
            geradas = sorted(p for p in pasta.iterdir() if p.is_file()) if pasta.is_dir() else []
            if c.returncode == 0 and geradas:
                r = self._hdiutil_attach(geradas[0], ponto)
            if r.returncode != 0:
                sla = re.search(r"licen[cs]e|agreement|\bSLA\b|accord", msg, re.I)
                raise ErroAnalise(
                    ("a imagem tem contrato de licença e não pôde ser convertida para leitura: "
                     if sla else "hdiutil não abriu a imagem: ")
                    + (_texto_saida(r) or _texto_saida(c) or msg)[:200])
        montados = pontos_de_montagem(r.stdout)
        if not montados:
            raise ErroAnalise("hdiutil montou a imagem mas não informou o volume")
        self.montagens.extend(montados)
        return montados[0]

    def _pkgutil(self, arq: Path) -> Path:
        destino = self._novo_dir("pkg") / "x"
        r = self._rodar(["pkgutil", "--expand", str(arq), str(destino)])
        if r.returncode != 0 or not destino.exists():
            msg = (r.stderr or b"").decode("utf-8", "replace").strip()
            raise ErroAnalise(f"pkgutil não abriu o pacote: {msg[:200] or r.returncode}")
        return destino

    # ---------------------------------------------------------------- 7-Zip
    def _7z(self, arq: Path, so_metadados: bool, formato: str | None = None) -> Path:
        if not self.sete:
            raise ErroAnalise("fora do macOS a análise precisa do 7-Zip instalado")
        destino = self._novo_dir("7z")
        cmd = [self.sete, "x", "-y", f"-o{destino}", str(arq)]
        if formato:
            # Sem -t o 7-Zip moderno entra sozinho no item principal: num .pkg "flat" ele
            # entrega só o Payload descomprimido, sem Distribution, PackageInfo e Bom.
            cmd.insert(3, f"-t{formato}")
        if so_metadados:
            cmd += [f"-ir!{p}" for p in _PADROES_7Z] + [f"-xr!{p}" for p in _EXCLUIR_7Z]
        r = self._rodar(cmd)
        if r.returncode in (0, 1):  # 1 = avisos
            return destino
        saida = b"\n".join(x for x in (r.stderr, r.stdout) if x).decode("utf-8", "replace")
        erros, atalhos = _erros_do_7z(saida)
        # O 7-Zip 25+ recusa todo atalho com "..", mesmo os que ficam dentro do pacote (os
        # bundles antigos da Apple têm Resources/X.bom -> ../Archive.bom). Ele só deixa de
        # criar o atalho e extrai o resto: o arquivo de verdade continua lá.
        if r.returncode == 2 and atalhos and not erros and any(destino.iterdir()):
            return destino
        detalhe = "; ".join(dict.fromkeys(erros or atalhos))[:300]
        raise ErroAnalise(f"7-Zip não abriu {arq.name} (código {r.returncode})"
                          + (f": {detalhe}" if detalhe else ""))

    # ---------------------------------------------------------------- geral
    def abrir(self, arq: Path, nivel: int = 0) -> list[Path]:
        if nivel > 4:
            return []
        tipo = tipo_arquivo(arq)
        if tipo == "udif":
            if self.mac:
                return [self._hdiutil(arq)]
            d = self._7z(arq, so_metadados=False)
            raizes = [d]
            for f in sorted(d.iterdir()):
                if f.is_file() and tipo_arquivo(f) == "hfs":
                    raizes += self.abrir(f, nivel + 1)
            return raizes
        if tipo == "hfs":
            if self.mac:
                return [self._hdiutil(arq)]
            return [self._7z(arq, so_metadados=True)]
        if tipo == "xar":
            if self.mac:
                return [self._pkgutil(arq)]
            return [self._7z(arq, so_metadados=False, formato="xar")]
        if tipo in ("tar", "zip"):
            d = self._novo_dir(tipo)
            (_extrair_tar_seguro if tipo == "tar" else _extrair_zip_seguro)(arq, d)
            raizes = [d]
            for f in sorted(d.rglob("*")):
                if f.is_file() and f.name not in ("Archive.pax.gz", "Payload") \
                        and tipo_arquivo(f) in ("tar", "zip", "udif", "xar"):
                    raizes += self.abrir(f, nivel + 1)
            return raizes
        if tipo == "macbinary":
            with arq.open("rb") as fh:
                cab = fh.read(128)
                dados = int.from_bytes(cab[83:87], "big")
                saida = self._novo_dir("bin") / (arq.stem or "dados")
                with saida.open("wb") as out:
                    restante = dados
                    while restante > 0:
                        bloco = fh.read(min(restante, 1 << 20))
                        if not bloco:
                            break
                        out.write(bloco)
                        restante -= len(bloco)
            interno = tipo_arquivo(saida)
            if interno in ("desconhecido", "macbinary"):
                raise ErroAnalise("imagem antiga (MacBinary/NDIF) que as ferramentas atuais "
                                  "não abrem")
            try:
                return self.abrir(saida, nivel + 1)
            except ErroAnalise as e:
                raise ErroAnalise(f"imagem antiga dentro do MacBinary: {e}")
        raise ErroAnalise(f"formato não reconhecido ({tipo})")

    def fechar(self):
        for mp in reversed(self.montagens):
            try:
                self._rodar(["hdiutil", "detach", "-force", str(mp)])  # antes de apagar a cópia .cdr
            except Exception:
                pass
        self.montagens.clear()


# ======================================================================================
# Leitura dos pacotes (fichas)
# ======================================================================================
LIMITE_SCRIPTS = 64 * 1024 ** 2  # bytes lidos dos scripts de um pacote


def _hash(dados: bytes) -> str:
    return hashlib.sha1(dados).hexdigest()


def _scripts_bundle(res: Path) -> dict[str, str]:
    """{nome: SHA-1} dos scripts de instalação de um bundle: preflight/postflight & cia. e os
    "<etapa>_actions/*" que os Security Updates antigos rodam (ex.: postflight_actions/remove_jsa).
    Eles fazem trabalho que NÃO aparece no BOM (apagar arquivos, refazer caches...)."""
    out = {}
    if not res.is_dir():
        return out
    for nome in _NOMES_SCRIPT:
        p = res / nome
        if p.is_file():
            out[nome] = _hash(p.read_bytes()[:LIMITE_SCRIPTS])
    for d in sorted(res.glob("*_actions")):
        if d.is_dir():
            for p in sorted(d.rglob("*")):
                if p.is_file():
                    out[f"{d.name}/{p.relative_to(d).as_posix()}"] = _hash(p.read_bytes()[:LIMITE_SCRIPTS])
    return out


def _arquivos_cpio(dados: bytes) -> dict[str, bytes] | None:
    """Arquivos comuns de um cpio "odc" (070707) ou "newc" (070701/070702). None se não for."""
    out, i = {}, 0
    while i + 6 <= len(dados):
        magia = dados[i:i + 6]
        if magia == b"070707":
            if i + 76 > len(dados):
                return None
            modo = int(dados[i + 18:i + 24], 8)
            tam_nome, tam = int(dados[i + 59:i + 65], 8), int(dados[i + 65:i + 76], 8)
            ini_nome = i + 76
            nome = dados[ini_nome:ini_nome + tam_nome - 1].decode("utf-8", "replace")
            ini = ini_nome + tam_nome
            fim = ini + tam
            proximo = fim
        elif magia in (b"070701", b"070702"):
            if i + 110 > len(dados):
                return None
            campo = lambda k: int(dados[i + 6 + 8 * k:i + 14 + 8 * k], 16)  # noqa: E731
            modo, tam, tam_nome = campo(1), campo(6), campo(11)
            ini_nome = i + 110
            nome = dados[ini_nome:ini_nome + tam_nome - 1].decode("utf-8", "replace")
            ini = (ini_nome + tam_nome + 3) & ~3
            fim = ini + tam
            proximo = (fim + 3) & ~3
        else:
            return None
        if nome == "TRAILER!!!":
            return out
        if modo & 0o170000 == 0o100000:
            out[nome[2:] if nome.startswith("./") else nome] = dados[ini:fim]
        i = proximo
    return out or None


def _scripts_flat(comp: Path) -> dict[str, str]:
    """Scripts de um componente de .pkg flat: pasta Scripts (pkgutil) ou o arquivo Scripts
    (cpio comprimido, como o 7-Zip o entrega)."""
    s = comp / "Scripts"
    if s.is_dir():
        return {p.relative_to(s).as_posix(): _hash(p.read_bytes()[:LIMITE_SCRIPTS])
                for p in sorted(s.rglob("*")) if p.is_file()}
    if not s.is_file():
        return {}
    bruto = s.read_bytes()[:LIMITE_SCRIPTS]
    try:
        dados = gzip.decompress(bruto) if bruto[:2] == b"\x1f\x8b" else bruto
    except (OSError, EOFError):
        dados = bruto
    arquivos = _arquivos_cpio(dados)
    if arquivos is None:
        return {"Scripts": _hash(dados)}  # formato desconhecido: só é igual se for idêntico
    return {nome: _hash(conteudo) for nome, conteudo in sorted(arquivos.items())}


_RE_CHECKVERSION = re.compile(
    r'(!?)\s*CheckVersion\(\s*"([^"]*)"\s*,\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\)')
_RE_RECIBO = re.compile(r"/Library/Receipts/([A-Za-z0-9 ._+\-]+?\.pkg)")
_RE_MENCAO = re.compile(
    r"(Security Update \d{4}-\d{2,3}(?:\s*v\d(?:\.\d)?)?|Security Update \d{1,2}-\d{1,2}-\d{2}|"
    r"Mac OS X (?:v|version )?10\.\d(?:\.\d+)?|Java [^\n,.;]{0,30}Update \d+|"
    r"QuickTime \d\.\d(?:\.\d)?|Safari \d\.\d(?:\.\d)?)", re.I)
_RE_FRASE_SUBST = re.compile(
    r"[^.\n]*(?:includ|incorporat|supersed|replac|contains? (?:all|the)|previous|earlier|"
    r"cumulative|prior)[^.\n]*", re.I)


def _recursos_ingles(resources: Path) -> list[Path]:
    ordem = ["English.lproj", "en.lproj", "en_US.lproj", "en_GB.lproj"]
    achados = [resources / o for o in ordem if (resources / o).is_dir()]
    return achados or ([p for p in sorted(resources.glob("*.lproj"))[:1]] if resources.is_dir() else [])


def _fecha(texto: str, i: int, abre: str, fecha: str) -> int:
    """Índice do `fecha` que casa com o `abre` em texto[i] (ignora o que está entre aspas)."""
    nivel, aspas, j = 0, None, i
    while j < len(texto):
        c = texto[j]
        if aspas:
            if c == "\\":
                j += 2
                continue
            if c == aspas:
                aspas = None
        elif c in "'\"":
            aspas = c
        elif c == abre:
            nivel += 1
        elif c == fecha:
            nivel -= 1
            if nivel == 0:
                return j
        j += 1
    return -1


def _ifs(texto: str):
    """Gera (condição, corpo) de cada `if (...)`, com corpo em chaves ou até o `;`."""
    for m in re.finditer(r"\bif\s*\(", texto):
        a = m.end() - 1
        b = _fecha(texto, a, "(", ")")
        if b < 0:
            continue
        cond = texto[a + 1:b]
        resto = texto[b + 1:]
        k = len(resto) - len(resto.lstrip())
        if resto[k:k + 1] == "{":
            c = _fecha(resto, k, "{", "}")
            corpo = resto[k + 1:c] if c >= 0 else ""
        else:
            corpo = resto[k:].split(";", 1)[0]
        yield cond, corpo


def _profundidade(texto: str, ate: int) -> int:
    """Quantos `{` estão abertos em texto[:ate] (ignora o que está entre aspas)."""
    nivel, aspas, j = 0, None, 0
    while j < ate:
        c = texto[j]
        if aspas:
            if c == "\\":
                j += 2
                continue
            if c == aspas:
                aspas = None
        elif c in "'\"":
            aspas = c
        elif c == "{":
            nivel += 1
        elif c == "}":
            nivel -= 1
        j += 1
    return nivel


def _ifs_de_cima(texto: str):
    """Gera (condição, corpo, é_else_if) só dos `if` do nível de cima de um corpo de função.
    Um `if` dentro de outro bloco só vale quando o de fora é verdadeiro (o "if Leopard"
    de um .dist que atende Tiger e Leopard), então não é uma recusa para todo sistema."""
    for m in re.finditer(r"\bif\s*\(", texto):
        if _profundidade(texto, m.start()) != 0:
            continue
        a = m.end() - 1
        b = _fecha(texto, a, "(", ")")
        if b < 0:
            continue
        cond = texto[a + 1:b]
        resto = texto[b + 1:]
        k = len(resto) - len(resto.lstrip())
        if resto[k:k + 1] == "{":
            c = _fecha(resto, k, "{", "}")
            corpo = resto[k + 1:c] if c >= 0 else ""
        else:
            corpo = resto[k:].split(";", 1)[0]
        yield cond, corpo, bool(re.search(r"\belse\s*$", texto[:m.start()]))


def _chamadas_sem_condicao(texto: str) -> set[str]:
    """Funções chamadas no nível de cima, fora do corpo de um `if`/`else`/laço: essas rodam
    sempre, então as recusas delas valem. As chamadas dentro de um bloco condicional, não."""
    nivel, aspas, topo, j = 0, None, [], 0
    while j < len(texto):  # tira o conteúdo dos blocos { }
        c = texto[j]
        if aspas:
            if nivel == 0:
                topo.append(c)
            if c == "\\":
                j += 2
                continue
            if c == aspas:
                aspas = None
        elif c in "'\"":
            aspas = c
            if nivel == 0:
                topo.append(c)
        elif c == "{":
            nivel += 1
        elif c == "}":
            nivel -= 1
        elif nivel == 0:
            topo.append(c)
        j += 1
    topo = "".join(topo)
    # tira o comando de um `if (...)`/`else`/laço sem chaves (fica só a condição do if)
    limpo, i = [], 0
    for m in re.finditer(r"\b(?:if|while|for)\s*\(|\belse\b", topo):
        if m.start() < i:
            continue
        if m.group(0).startswith("else"):
            fim = topo.find(";", m.end())
            limpo.append(topo[i:m.start()])
            i = len(topo) if fim < 0 else fim + 1
            continue
        a = m.end() - 1
        b = _fecha(topo, a, "(", ")")
        if b < 0:
            continue
        cond_ok = m.group(0).startswith("if")
        limpo.append(topo[i:b + 1] if cond_ok else topo[i:m.start()])
        fim = topo.find(";", b + 1)
        i = len(topo) if fim < 0 else fim + 1
    limpo.append(topo[i:])
    return set(re.findall(r"\b(\w+)\s*\(", "".join(limpo)))


def _partes(cond: str, operador: str) -> list[str]:
    """Divide a condição no `||` (ou `&&`) de nível mais alto."""
    partes, nivel, atual, i, aspas = [], 0, "", 0, None
    while i < len(cond):
        c = cond[i]
        if aspas:
            atual += c
            if c == aspas:
                aspas = None
        elif c in "'\"":
            aspas = c
            atual += c
        elif c == "(":
            nivel += 1
            atual += c
        elif c == ")":
            nivel -= 1
            atual += c
        elif nivel == 0 and cond.startswith(operador, i):
            partes.append(atual)
            atual = ""
            i += len(operador)
            continue
        else:
            atual += c
        i += 1
    partes.append(atual)
    return [x.strip() for x in partes]


def _sem_parenteses(x: str) -> str:
    x = x.strip()
    while x.startswith("(") and _fecha(x, 0, "(", ")") == len(x) - 1:
        x = x[1:-1].strip()
    return x


_ESPELHO = {"<": ">", ">": "<", "<=": ">=", ">=": "<=", "==": "==", "!=": "!="}


def _relacao(op: str, n: int) -> str | None:
    """`compareVersions(sistema, v) OP n` -> relação entre sistema e v ("<", ">=", ...)."""
    conj = frozenset(c for c in (-1, 0, 1) if _OPS[op](c, n))
    return {frozenset({-1}): "<", frozenset({-1, 0}): "<=", frozenset({1}): ">",
            frozenset({0, 1}): ">=", frozenset({0}): "==", frozenset({-1, 1}): "!="}.get(conj)


_ALVO_JS = r"(?:(?:my\.target\.)?systemVersion|system\.version)\.ProductVersion\b"
_RE_JS_CMP = re.compile(r"^compareVersions\(\s*" + _ALVO_JS + r"\s*,\s*['\"]([\d.]+)['\"]\s*\)\s*"
                        r"(==|!=|<=|>=|<|>)\s*(-?[01])$")
_RE_JS_CMP_ESQ = re.compile(r"^(-?[01])\s*(==|!=|<=|>=|<|>)\s*(?:system\.)?compareVersions\(\s*"
                            + _ALVO_JS + r"\s*,\s*['\"]([\d.]+)['\"]\s*\)$")
_RE_JS_TEXTO = re.compile(r"^" + _ALVO_JS + r"\s*(==|!=)\s*['\"]([\d.]+)['\"]$")


def _comparacao_sistema(parte: str) -> tuple[str, str] | None:
    x = _sem_parenteses(parte).replace("system.compareVersions", "compareVersions")
    m = _RE_JS_CMP.match(x)
    if m:
        rel = _relacao(m.group(2), int(m.group(3)))
        return (rel, m.group(1)) if rel else None
    m = _RE_JS_CMP_ESQ.match(x)
    if m:
        rel = _relacao(_ESPELHO[m.group(2)], int(m.group(1)))
        return (rel, m.group(3)) if rel else None
    m = _RE_JS_TEXTO.match(x)
    if m:
        return m.group(1), m.group(2)
    return None


_RE_RETURN_FALSE = re.compile(r"\breturn\s*\(?\s*false\s*\)?")
_RE_RETURN_TRUE = re.compile(r"\breturn\s*\(?\s*true\s*\)?")
_RE_RECIBO_JS = re.compile(
    r"""^(!?)\s*(?:my\.target\.|system\.)?receiptForIdentifier\(\s*['"]([^'"]+)['"]\s*\)$""")


def _sem_blocos(texto: str) -> str:
    """O texto sem o que está dentro de { }: só os comandos do próprio nível."""
    saida, i = [], 0
    while True:
        a = texto.find("{", i)
        b = _fecha(texto, a, "{", "}") if a >= 0 else -1
        if b < 0:
            return "".join(saida) + texto[i:]
        saida.append(texto[i:a] + ";")
        i = b + 1


def _recibos_por_extenso(texto: str) -> str:
    """Prepara o Perl da Apple para a leitura das regras: tira as linhas comentadas, troca
    `$X` pelo caminho do recibo que ela guarda (`my $X = "...". "/Library/Receipts/A.pkg";`) e
    escreve `unless (-e ...)` como `if (! -e ...)`. Caso real: o Compressor 2.0.1 e o Qmaster 2.0.1
    recusam a instalação sem o recibo do ProAppsUpdate2005-01."""
    texto = re.sub(r"(?m)^[ \t]*#.*$", "", texto)
    for nome, recibo in re.findall(r'\$(\w+)\s*=[^;\n]*"([^";\n]*/Library/Receipts/[^";\n/]+\.m?pkg)"\s*;',
                                   texto):
        if len(re.findall(r"\$%s\s*=[^=~]" % nome, texto)) == 1:
            texto = re.sub(r'-e\s*"?\$%s\b"?' % nome, lambda m, r=recibo: f'-e "{r}"', texto)
    return re.sub(r'\bunless\s*\(\s*-e\s*("[^"]*/Library/Receipts/[^"]*")\s*\)', r"if (! -e \1)", texto)


def _regras_do_script(texto: str, origem: str) -> list[dict]:
    """InstallationCheck/VolumeCheck (Perl). Só vira regra o `if (CheckVersion(...))` cujo
    bloco encerra com erro (EXIT_VALUE / exit); o resto fica como evidência. Erro que só vem de um
    `if` lá dentro não conta: no QuickTime 6.5.3, o "se for menor que 10.3" só envolve outra
    pergunta, e o pacote é justamente para o 10.2.8."""
    regras = []
    texto = _recibos_por_extenso(texto)
    for cond, corpo in _ifs(texto):
        sai_com_erro = bool(re.search(r"EXIT_VALUE\s*=|\bexit\s*\(\s*[1-9]|\bexit\s+[1-9]",
                                      _sem_blocos(corpo)))
        if "/Library/Receipts/" in cond:
            regras += _regras_recibo_perl(cond, sai_com_erro, origem)
            continue
        if "CheckVersion" not in cond:
            continue
        if len(_partes(cond, "&&")) > 1 and len(_partes(cond, "||")) == 1:
            continue  # "A && B": não dá para tirar uma recusa independente
        for parte in _partes(cond, "||"):
            simples = len(_partes(_sem_parenteses(parte), "&&")) == 1
            chamadas = _RE_CHECKVERSION.findall(parte)
            unica = re.match(r'^(!?)\s*CheckVersion\(.*\)$', _sem_parenteses(parte), re.S)
            for neg, plist, valor, chave, op in chamadas:
                sistema = chave == "ProductVersion" and ("SystemVersion" in plist or "SYSTEM_VERS" in plist)
                efeito = "exige" if neg else "recusa"
                if sistema and sai_com_erro and simples and unica and len(chamadas) == 1 and op in _OPS:
                    verbo = "exige" if efeito == "exige" else "recusa se"
                    regras.append({"tipo": "sistema", "chave": chave, "op": op, "valor": valor,
                                   "efeito": efeito, "alvo": plist, "origem": origem,
                                   "texto": f"{origem}: {verbo} {chave} {op} {valor}"})
                else:
                    regras.append({"tipo": "outro", "chave": chave, "op": op, "valor": valor,
                                   "origem": origem,
                                   "texto": f"{origem}: verifica {chave} {op} {valor}"
                                            + ("" if sistema else f" (em {plist})")})
    return regras


_RE_RECIBO_PERL = re.compile(
    r"""^(!?)\s*-[edf]\s+(["'])/Library/Receipts/([A-Za-z0-9 ._+\-]+?\.pkg)/?\2$""")


def _regra_recibo(alvo: str, existe: bool, origem: str) -> dict:
    return {"tipo": "recibo", "alvo": alvo, "existe": existe, "origem": origem,
            "texto": f"{origem}: {'exige' if existe else 'recusa se existir'} o recibo {alvo}"}


def _regras_recibo_perl(cond: str, sai_com_erro: bool, origem: str) -> list[dict]:
    """`if (-e "/Library/Receipts/X.pkg") { $EXIT_VALUE = ...; }` -> recusa se X existir;
    `if (! -e "...")` -> exige X. Só caminho literal, sem `&&`, e bloco que sai com erro: o que
    usa variável ou mistura condições fica só como evidência (recibos_citados)."""
    if not sai_com_erro or (len(_partes(cond, "&&")) > 1 and len(_partes(cond, "||")) == 1):
        return []
    partes = [_sem_parenteses(p) for p in _partes(cond, "||")]
    achados = [_RE_RECIBO_PERL.match(p) for p in partes]
    if not all(achados):
        return []  # alguma parte não é um teste de recibo simples: não dá para separar
    return [_regra_recibo(m.group(3), bool(m.group(1)), origem) for m in achados]


def _regras_ifrequirement(info: dict) -> list[dict]:
    regras = []
    for d in info.get("IFRequirementDicts") or []:
        if not isinstance(d, dict):
            continue
        spec, arg = d.get("SpecType"), str(d.get("SpecArgument") or "")
        prop, op, obj = d.get("SpecProperty"), d.get("TestOperator", "eq"), d.get("TestObject")
        nivel = d.get("Level", "requires")
        if spec == "plist" and "SystemVersion" in arg and prop == "ProductVersion":
            o = _OP_TEXTO.get(op, op)
            regras.append({"tipo": "sistema", "chave": "ProductVersion", "op": o,
                           "valor": str(obj), "efeito": "exige", "alvo": arg,
                           "origem": "IFRequirementDicts",
                           "texto": f"IFRequirementDicts ({nivel}): exige ProductVersion {o} {obj}"})
        elif spec in ("file", "receipt") or "/Receipts/" in arg:
            existe = bool(obj) if op in ("eq", "=", "==") else not bool(obj)
            regras.append({"tipo": "recibo", "alvo": arg.rsplit("/", 1)[-1], "existe": existe,
                           "origem": "IFRequirementDicts",
                           "texto": f"IFRequirementDicts ({nivel}): "
                                    f"{'exige' if existe else 'recusa se existir'} {arg}"})
        else:
            regras.append({"tipo": "outro", "origem": "IFRequirementDicts",
                           "texto": f"IFRequirementDicts ({nivel}): {spec} {arg} {prop or ''} "
                                    f"{op} {obj}"})
    return regras


def _regras_distribution(texto: str) -> list[dict]:
    """Distribution / .dist (JavaScript do Installer). Só conta o que bloqueia a instalação:

      * funções declaradas em <installation-check> / <volume-check> e as que elas chamam sem
        condição (needsCombo, alreadyInstalled etc. só decidem se o Software Update MOSTRA o
        item; a função chamada dentro de um `if` só roda em parte dos sistemas);
      * `if (...) { return false; }` simples (sem outro `if` dentro), no nível de cima da
        função: um `if` dentro de outro bloco (o "se for Leopard, exige 10.5.5" de um .dist
        que também atende o Tiger), um `else if`, ou um que vem depois de um `return true`
        antecipado ("do 10.5.8 ao 10.6 serve") só vale para parte dos sistemas;
      * comparações sobre a versão do sistema de destino; cada parte de um `||` é uma
        recusa. Condição com `&&`, ou que não dá para entender, vira só evidência.
    """
    t = html.unescape(texto)
    funcoes = {}
    for m in re.finditer(r"function\s+(\w+)\s*\([^)]*\)\s*\{", t):
        a = m.end() - 1
        b = _fecha(t, a, "{", "}")
        if b > a:
            funcoes[m.group(1)] = t[a + 1:b]
    portas = re.findall(r"<(?:installation-check|volume-check)\s+script\s*=\s*['\"]\s*(\w+)\s*\(", t)
    vistas, fila = set(), list(portas)
    while fila:
        nome = fila.pop(0)
        if nome in vistas or nome not in funcoes:
            continue
        vistas.add(nome)
        fila += [c for c in _chamadas_sem_condicao(funcoes[nome]) if c in funcoes]
    regras, ignoradas = [], 0
    for nome in sorted(vistas):
        # recusas de versão dentro de outro bloco: só evidência (valem para parte dos sistemas)
        ignoradas += (sum(1 for cond, corpo in _ifs(funcoes[nome])
                          if _RE_RETURN_FALSE.search(corpo) and re.search(_ALVO_JS, cond))
                      - sum(1 for cond, corpo, _ in _ifs_de_cima(funcoes[nome])
                            if _RE_RETURN_FALSE.search(corpo) and re.search(_ALVO_JS, cond)))
        aceitou_antes = False  # um `return true` antecipado: o que vem depois é condicional
        for cond, corpo, eh_else in _ifs_de_cima(funcoes[nome]):
            if _RE_RETURN_TRUE.search(corpo):
                aceitou_antes = True
                continue
            if not _RE_RETURN_FALSE.search(corpo) or re.search(r"\bif\s*\(", corpo):
                continue
            if eh_else or aceitou_antes:
                ignoradas += bool(re.search(_ALVO_JS, cond))
                continue
            if len(_partes(cond, "&&")) > 1 and len(_partes(cond, "||")) == 1:
                ignoradas += "ProductVersion" in cond
                continue
            for parte in _partes(cond, "||"):
                if len(_partes(_sem_parenteses(parte), "&&")) > 1:
                    ignoradas += "ProductVersion" in parte
                    continue
                rec = _RE_RECIBO_JS.match(_sem_parenteses(parte))
                if rec:
                    # if (!...receiptForIdentifier('X')) return false -> exige X; sem "!" -> recusa
                    regras.append(_regra_recibo(rec.group(2), bool(rec.group(1)),
                                                f"Distribution:{nome}()"))
                    continue
                cmp = _comparacao_sistema(parte)
                if not cmp:
                    ignoradas += bool(re.search(_ALVO_JS, parte))
                    continue
                rel, valor = cmp
                regras.append({"tipo": "sistema", "chave": "ProductVersion", "op": rel,
                               "valor": valor, "efeito": "recusa", "alvo": "Distribution",
                               "origem": f"Distribution:{nome}()",
                               "texto": f"Distribution ({nome}): recusa se ProductVersion {rel} {valor}"})
    if ignoradas:
        regras.append({"tipo": "outro", "origem": "Distribution",
                       "texto": f"Distribution: {ignoradas} condição(ões) de versão compostas não "
                                "foram avaliadas (só evidência)"})
    return regras


def _regra_quicktime(textos: list[str], arquivos: dict) -> list[dict]:
    """O pacote confere a versão do QuickTime (iPhoto 7.1.5, iDVD 7.0.4...) ou do iCal antes de
    instalar? Então o update dele vem antes. O próprio QuickTime não conta."""
    return [{"tipo": tipo, "origem": "verificação do pacote",
             "texto": f"confere a versão {nome} antes de instalar"}
            for tipo, (arquivo, marcas, nome) in CONFERIDOS.items()
            if arquivo not in arquivos and any(m in t for t in textos for m in marcas)]


def _ficha_bundle(pkg: Path, raiz: Path) -> dict:
    c = pkg / "Contents"
    info = carregar_plist(c / "Info.plist") if (c / "Info.plist").exists() else \
        carregar_plist(pkg / "Info.plist")
    res = c / "Resources"
    ficha = {"nome": pkg.name, "caminho": str(pkg.relative_to(raiz)).replace("\\", "/"),
             "formato": "bundle", "identificador": info.get("CFBundleIdentifier"),
             "versao": info.get("CFBundleShortVersionString") or info.get("CFBundleVersion"),
             "data_build": str(info.get("IFPkgBuildDate") or "") or None,
             "arquivos": {}, "regras": _regras_ifrequirement(info), "recibos_citados": [],
             "mensagens": [], "readme": "", "subpacotes": [], "scripts": _scripts_bundle(res), "partes": []}
    for b in [c / "Archive.bom"] + sorted(c.glob("*.bom")) + sorted(res.glob("*.bom")):
        if b.is_file():
            try:
                ficha["arquivos"].update(arquivos_do_bom(b))
            except Exception as e:  # BOM corrompido não derruba a análise
                ficha["mensagens"].append(f"BOM ilegível ({b.name}): {e}")
    for nome in ("InstallationCheck", "VolumeCheck"):
        s = res / nome
        if s.is_file():
            t = ler_texto(s)
            ficha["regras"] += _regras_do_script(t, nome)
            ficha["recibos_citados"] += _RE_RECIBO.findall(t)
    ficha["regras"] += _regra_quicktime(
        [ler_texto(s) for s in [*sorted(c.glob("*.dist")), res / "InstallationCheck", res / "VolumeCheck"]
         if s.is_file() and not s.name.startswith("._")], ficha["arquivos"])
    for lp in _recursos_ingles(res):
        for nome in ("InstallationCheck.strings", "VolumeCheck.strings", "IFRequirement.strings"):
            s = lp / nome
            if s.is_file():
                for msg in re.findall(r'"\d+"\s*=\s*"([^"]+)"', ler_texto(s)):
                    if msg not in ficha["mensagens"]:
                        ficha["mensagens"].append(msg)
        for nome in ("ReadMe.rtf", "ReadMe.html", "ReadMe.txt", "Read Me.rtf", "Welcome.rtf",
                     "Welcome.html", "Welcome.txt"):
            s = lp / nome
            if s.is_file() and len(ficha["readme"]) < 20000:
                ficha["readme"] += ("\n\n" if ficha["readme"] else "") + ler_texto(s)
        for s in sorted(lp.glob("ReadMe.rtfd/*.rtf")) + sorted(lp.glob("Welcome.rtfd/*.rtf")):
            if len(ficha["readme"]) < 20000:
                ficha["readme"] += "\n\n" + ler_texto(s)
    subs = sorted(set(list((c / "Packages").glob("*.pkg")) + list(res.glob("*.pkg")) +
                      list((c / "Packages").glob("*.mpkg"))))
    donos = [set(ficha["arquivos"])]  # de quem é cada arquivo: o próprio pacote e cada parte
    for sp in subs:
        if sp.is_dir():
            sf = _ficha_bundle(sp, raiz)
            donos.append(set(sf["arquivos"]))
            ficha["subpacotes"].append({k: sf[k] for k in ("nome", "identificador", "versao")})
            ficha["arquivos"].update(sf["arquivos"])
            # A versão de sistema que uma parte exige vale só para ela (ver ficha_no_sistema).
            do_sistema = [r for r in sf["regras"] if r.get("tipo") == "sistema"]
            ficha["regras"] += [r for r in sf["regras"] if r.get("tipo") != "sistema"]
            if do_sistema:
                ficha["partes"].append({"nome": sp.name, "arquivos": donos[-1], "regras": [
                    {**r, "texto": f"{sp.name}: {r['texto']}"} for r in do_sistema]})
            ficha["partes"] += [{**p, "arquivos": set(p["arquivos"])} for p in sf["partes"]]
            ficha["recibos_citados"] += sf["recibos_citados"]
            ficha["scripts"].update({f"{sp.name}/{k}": v for k, v in sf["scripts"].items()})
    for p in ficha["partes"]:  # arquivo que outra parte também traz não some com esta
        outros = set().union(*(d for d in donos if not p["arquivos"] <= d))
        p["arquivos"] = sorted(p["arquivos"] - outros)
    ficha["recibos_citados"] = sorted(set(ficha["recibos_citados"]))
    return ficha


def _ficha_flat(produto: Path, raiz: Path) -> dict:
    ficha = {"nome": produto.name, "caminho": str(produto.relative_to(raiz)).replace("\\", "/"),
             "formato": "flat", "identificador": None, "versao": None, "data_build": None,
             "arquivos": {}, "regras": [], "recibos_citados": [], "mensagens": [],
             "readme": "", "subpacotes": [], "scripts": {}}
    dist = produto / "Distribution"
    if dist.is_file():
        t = ler_texto(dist)
        ficha["regras"] += _regras_distribution(t)
        ficha["recibos_citados"] += re.findall(r"receiptForIdentifier\(\s*['\"]([^'\"]+)", t)
        ficha["mensagens"] += [m for m in re.findall(r"system\.localizedString(?:WithFormat)?\("
                                                     r"['\"]([^'\"]+)", t)][:10]
    for pi in sorted(produto.rglob("PackageInfo")):
        comp = pi.parent
        t = ler_texto(pi)
        ident = re.search(r'identifier="([^"]+)"', t)
        ver = re.search(r'\sversion="([^"]+)"', t)
        sub = {"nome": comp.name, "identificador": ident.group(1) if ident else None,
               "versao": ver.group(1) if ver else None}
        ficha["subpacotes"].append(sub)
        ficha["identificador"] = ficha["identificador"] or sub["identificador"]
        ficha["versao"] = ficha["versao"] or sub["versao"]
        ficha["scripts"].update({f"{comp.name}/{k}": v for k, v in _scripts_flat(comp).items()})
        b = comp / "Bom"
        if b.is_file():
            try:
                ficha["arquivos"].update(arquivos_do_bom(b))
            except Exception as e:
                ficha["mensagens"].append(f"BOM ilegível ({comp.name}): {e}")
    res = produto / "Resources"
    for lp in _recursos_ingles(res):
        for nome in ("ReadMe.rtf", "ReadMe.html", "ReadMe.txt", "Welcome.rtf", "Welcome.html"):
            s = lp / nome
            if s.is_file() and len(ficha["readme"]) < 20000:
                ficha["readme"] += ("\n\n" if ficha["readme"] else "") + ler_texto(s)
    return ficha


def achar_pacotes(raizes: list[Path], abridor: Abridor) -> list[dict]:
    fichas, vistos = [], set()
    pendentes = list(raizes)
    while pendentes:
        raiz = pendentes.pop(0)
        if not raiz.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(raiz, followlinks=False):
            d = Path(dirpath)
            if d.suffix in (".pkg", ".mpkg") and (d / "Contents").is_dir():
                if d.resolve() not in vistos and not any(p.suffix in (".pkg", ".mpkg")
                                                         for p in d.parents):
                    vistos.add(d.resolve())
                    fichas.append(_ficha_bundle(d, raiz))
                dirnames[:] = []  # o bundle já trata os subpacotes
                continue
            if "Distribution" in filenames or ("PackageInfo" in filenames and
                                               not (d.parent / "Distribution").exists()):
                if d.resolve() not in vistos:
                    vistos.add(d.resolve())
                    fichas.append(_ficha_flat(d, raiz))
                dirnames[:] = []
                continue
            for f in filenames:
                p = d / f
                if p.suffix in (".pkg", ".mpkg") and p.is_file() and tipo_arquivo(p) == "xar":
                    try:
                        pendentes += abridor.abrir(p, 1)
                    except ErroAnalise:
                        pass
    return fichas


def analisar_arquivo(arquivo: Path, trabalho: Path) -> dict:
    """Abre um arquivo baixado e devolve a ficha consolidada (todos os pacotes dele)."""
    abridor = Abridor(trabalho)
    try:
        raizes = [arquivo] if arquivo.is_dir() else abridor.abrir(arquivo)
        pacotes = achar_pacotes(raizes, abridor)
    finally:
        abridor.fechar()
    if not pacotes:
        raise ErroAnalise("nenhum pacote de instalação (.pkg/.mpkg) dentro do arquivo")
    ficha = {"pacotes": [{k: p[k] for k in ("nome", "formato", "identificador", "versao",
                                           "data_build", "subpacotes")} for p in pacotes],
             "arquivos": {}, "regras": [], "recibos_citados": [], "mensagens": [], "readme": "",
             "scripts": {}, "partes": []}
    for p in pacotes:
        ficha["arquivos"].update(p["arquivos"])
        ficha["scripts"].update({f"{p['nome']}/{k}": v for k, v in p.get("scripts", {}).items()})
        for r in p["regras"]:
            if r not in ficha["regras"]:
                ficha["regras"].append(r)
        ficha["partes"] += p.get("partes", [])
        ficha["recibos_citados"] += p["recibos_citados"]
        ficha["mensagens"] += [m for m in p["mensagens"] if m not in ficha["mensagens"]]
        if p["readme"] and len(ficha["readme"]) < 20000:
            ficha["readme"] += ("\n\n" if ficha["readme"] else "") + p["readme"]
    ficha["recibos_citados"] = sorted(set(ficha["recibos_citados"]))
    ficha["mencoes"] = sorted(set(m.strip() for m in _RE_MENCAO.findall(ficha["readme"])))[:20]
    ficha["frases_substituicao"] = [f.strip() for f in _RE_FRASE_SUBST.findall(ficha["readme"])][:8]
    ficha["data_pacote"] = max((v[0] for v in ficha["arquivos"].values()), default=0)
    return ficha


# ======================================================================================
# Cálculo da rota
# ======================================================================================
def _cobre(mt: int, ck: int, outro) -> bool:
    """O arquivo (mt, ck) de um pacote está no outro em versão igual ou mais nova?"""
    if outro is None:
        return False
    mt_b, ck_b = outro
    return mt_b > mt or (mt_b == mt and (ck_b == ck or not ck or not ck_b))


def cobertura(a: dict, b: dict) -> tuple[bool, int, int]:
    """(b cobre a?, arquivos de a, arquivos de a presentes em b com data >=)."""
    fa, fb = a.get("arquivos") or {}, b.get("arquivos") or {}
    if not fa:
        return False, 0, 0
    ok = sum(1 for p, (mt, ck) in fa.items() if _cobre(mt, ck, fb.get(p)))
    return ok == len(fa), len(fa), ok


def _mais_velhos(a: dict, b: dict) -> int:
    """Quantos arquivos de `a` são versões mais antigas (e diferentes) dos mesmos arquivos em `b`."""
    fa, fb = a.get("arquivos") or {}, b.get("arquivos") or {}
    return sum(1 for p in (fa if len(fa) <= len(fb) else fb)
               if p in fa and p in fb and fa[p][0] < fb[p][0] and fa[p][1] != fb[p][1])


def _so_falta_idioma(a: dict, combo: dict) -> bool:
    """O Combo já traz `a`, em parte mais novo, e só não repete textos de idioma (.lproj)?"""
    fb = combo.get("arquivos") or {}
    return _mais_velhos(a, combo) > 0 and all(
        ".lproj/" in p or _cobre(mt, ck, fb.get(p)) for p, (mt, ck) in a["arquivos"].items())


def _eh_combo(item: dict) -> bool:
    texto = f"{item.get('id', '')} {item.get('nome_oficial', '')} {item.get('arquivo_destino', '')}"
    return item.get("categoria") == "Sistema e Combos" and bool(re.search(r"combo", texto, re.I))


def _nomes_pacote(ficha: dict) -> set[str]:
    """Nomes que podem aparecer num recibo (/Library/Receipts/<nome>) ou identificadores."""
    nomes = set()
    for p in ficha.get("pacotes", []):
        for x in [p] + list(p.get("subpacotes") or []):
            if x.get("nome"):
                nomes.add(x["nome"].lower())
            if x.get("identificador"):
                nomes.add(x["identificador"].lower())
    return nomes


def na_rota_principal(e: dict) -> bool:
    """Sistema, segurança e Java; ou um opcional que um deles exige (por recibo)."""
    return e["item"].get("categoria") in CATEGORIAS_ROTA or bool(e.get("exigido_pela_rota"))


def calcular_rota(entradas: list[dict], versao: str) -> list[dict]:
    """entradas: [{"item": item_do_catalogo, "ficha": ficha | None, "erro": str | None}].

    Preenche em cada entrada: "decisao", "motivo", "coberto_por" (ids separados por " + "),
    "cobertos_por" (lista), "ordem", "evidencias", "exigido_pela_rota" e "concorda_catalogo".
    Função pura (sem arquivos), fácil de testar.

    Regras, na ordem:
      1. o Combo é avaliado contra o sistema BASE (ele leva base -> final);
      2. pacote que não instala no sistema final: vai antes do Combo se instala na base
         (e não está dentro do Combo), senão fica fora;
      3. pacote cujos arquivos estão TODOS em outro pacote da rota, com data igual ou
         mais nova, é pulado (aponta para quem fica);
      4. cobertura combinada: pacote cujos arquivos estão TODOS na SOMA dos pacotes que
         ficam também é pulado, do mais antigo para o mais novo, um de cada vez (um pacote
         pulado nunca cobre outro, então dois pacotes não se eliminam um ao outro). Só se
         os scripts de instalação dele também vierem iguais nesses pacotes;
      5. um pacote de sistema/segurança/Java só é coberto por outro dessas categorias;
      6. pacote que se recusa a instalar quando o recibo de outro existe é pulado em
         favor desse outro;
      7. pacote exigido (por recibo) por outro que fica na rota volta para a rota, se ele
         instala; e a ordem final é topológica: o exigido vem antes de quem o exige;
      8. quem traz a versão mais antiga de um arquivo vem antes de quem traz a mais nova,
         mesmo sendo opcional (o AirPort 4.2 antes do Security Update que corrige o AirPort):
         o Instalador grava por cima sem comparar, e a ordem errada desfaz a correção;
      9. opcional que o Combo já traz, em parte mais novo, faltando só textos de idioma, é
         pulado (o iChat AV 2.1 depois do 10.3.9 voltaria o iChat para uma versão antiga);
     10. opcional que o catálogo diz ser a versão velha de outro opcional da rota é pulado (o
         QuickTime 7.4.5 quando o 7.5 também está na pasta).
    """
    base, final = VERSAO_BASE[versao], VERSAO_FINAL[versao]
    ok = []
    for e in entradas:
        e.update({"decisao": None, "motivo": "", "coberto_por": None, "cobertos_por": None,
                  "ordem": None, "evidencias": [], "concorda_catalogo": None,
                  "exigido_pela_rota": False})
        if not e.get("ficha"):
            e["decisao"], e["motivo"] = NAO_ANALISADO, e.get("erro") or "não foi possível abrir"
            continue
        e["combo"] = _eh_combo(e["item"])
        f, avisos = ficha_no_sistema(e["ficha"], base if e["combo"] else final)
        e["ficha"] = f
        e["evidencias"] += avisos
        e["instala_base"], e["motivos_base"] = instala_em(f, base)
        e["instala_final"], e["motivos_final"] = instala_em(f, final)
        e["na_rota_final"] = e["instala_base"] if e["combo"] else e["instala_final"]
        e["nomes"] = _nomes_pacote(f)
        e["evidencias"].append(f"{len(f.get('arquivos') or {})} arquivo(s) no BOM")
        for r in f.get("regras", []):
            if r.get("tipo") in ("sistema", "recibo"):
                e["evidencias"].append(r["texto"])
        if f.get("scripts"):
            e["evidencias"].append("scripts de instalação: " + ", ".join(sorted(f["scripts"])[:6]))
        proprio = (e["item"].get("nome_oficial") or "").lower()
        outros = [m for m in f.get("mencoes") or [] if m.lower() not in proprio]
        if outros:
            e["evidencias"].append("ReadMe cita: " + "; ".join(outros[:6]))
        if f.get("frases_substituicao"):
            e["evidencias"].append("ReadMe: " + " / ".join(f["frases_substituicao"][:2]))
        if f.get("recibos_citados"):
            e["evidencias"].append("recibos citados: " + ", ".join(f["recibos_citados"][:6]))
        ok.append(e)

    def da_rota(o):
        return o["item"].get("categoria") in CATEGORIAS_ROTA

    def pode_cobrir(a, b):
        # Um opcional (que o usuário talvez não instale) não pode ser a razão de pular um
        # pacote de sistema, segurança ou Java. E quem o catálogo diz ser a versão velha de `a`
        # não o cobre (senão os dois firmwares do Power Mac G5 se dispensavam um ao outro).
        return (b is not a and (da_rota(b) or not da_rota(a))
                and b["item"].get("substituido_por") != a["item"]["id"])

    def scripts(o):
        return o["ficha"].get("scripts") or {}

    cobertores = [e for e in ok if e["na_rota_final"]]
    for e in ok:
        e["_cob"] = [o for o in cobertores if pode_cobrir(e, o) and cobertura(e["ficha"], o["ficha"])[0]]

    def preferencia(x):
        return (0 if x["item"].get("decisao") == "INSTALAR" else 1,
                0 if x["item"].get("tipo_fonte") == "apple_oficial" else 1,
                -x["ficha"].get("data_pacote", 0), x["item"]["id"])

    def escolher(cands):
        return sorted(cands, key=lambda o: (0 if o.get("combo") else 1,
                                            o["ficha"].get("data_pacote", 0), o["item"]["id"]))[0]

    def nome(o):
        return o["item"].get("nome_oficial") or o["item"]["id"]

    # Pacotes idênticos (um cobre o outro e vice-versa): fica só o preferido.
    for e in ok:
        iguais = [o for o in e["_cob"] if e in o["_cob"]]
        if iguais:
            melhor = sorted([e] + iguais, key=preferencia)[0]
            if melhor is not e:
                e["decisao"], e["coberto_por"] = PULAR_IDENTICO, melhor["item"]["id"]
                e["cobertos_por"] = [melhor["item"]["id"]]
                e["motivo"] = f"é uma cópia de {nome(melhor)} (os mesmos arquivos)"

    for e in ok:
        if e["decisao"]:
            continue
        f = e["ficha"]
        estritos = [o for o in e["_cob"] if e not in o["_cob"]]
        combos = [o for o in estritos if o.get("combo")]
        if e["combo"]:
            if e["instala_base"]:
                e["decisao"], e["motivo"] = INSTALAR, f"o Combo: atualiza o sistema {base} para o {final}"
            else:
                e["decisao"] = NAO_INSTALA
                e["motivo"] = "; ".join(e["motivos_base"][:3]) or "não instala no sistema base"
            continue
        if not e["instala_final"]:
            if combos:
                alvo = escolher(combos)
                e["decisao"], e["coberto_por"] = PULAR_COMBO, alvo["item"]["id"]
                e["cobertos_por"] = [alvo["item"]["id"]]
                e["motivo"] = f"já vem dentro do {nome(alvo)}"
            elif e["instala_base"]:
                e["decisao"] = ANTES_COMBO
                e["motivo"] = ("só aceita ser instalado antes do Combo (não instala no " + final
                               + "; " + "; ".join(e["motivos_final"][:2]) + ")")
            else:
                e["decisao"] = NAO_INSTALA
                e["motivo"] = "; ".join(e["motivos_final"][:3])
            continue
        if not f.get("arquivos"):
            e["decisao"] = SEM_ARQUIVOS
            e["motivo"] = "o pacote não informa a lista de arquivos, então não dá para comparar"
            continue
        if estritos:
            alvo = escolher([o for o in estritos if not any(x for x in o["_cob"] if o not in x["_cob"])]
                            or estritos)
            _, total, _ = cobertura(f, alvo["ficha"])
            e["coberto_por"] = alvo["item"]["id"]
            e["cobertos_por"] = [alvo["item"]["id"]]
            e["decisao"] = PULAR_COMBO if alvo.get("combo") else PULAR_COBERTO
            e["motivo"] = (f"já vem dentro do {nome(alvo)}: os {total} arquivo(s) dele estão lá, "
                           "em versão igual ou mais nova")
            proprios = set(scripts(e).values()) - set(scripts(alvo).values())
            if proprios:
                nomes_s = sorted(n for n, h in scripts(e).items() if h in proprios)
                e["evidencias"].append(
                    f"atenção: tem script(s) de instalação que o {nome(alvo)} não traz igual "
                    f"({', '.join(nomes_s[:4])}); um pacote cumulativo costuma refazer esse trabalho")
            continue
        contido = next((o for o in cobertores if o["combo"] and not da_rota(e)
                        and _so_falta_idioma(f, o["ficha"])), None)
        if contido:
            e["decisao"], e["coberto_por"] = PULAR_COMBO, contido["item"]["id"]
            e["cobertos_por"] = [contido["item"]["id"]]
            e["motivo"] = (f"o {nome(contido)} já traz este programa, com "
                           f"{_mais_velhos(f, contido['ficha'])} arquivo(s) mais novos; só não repete "
                           "textos de idioma, que vêm do sistema base. Instalar depois do Combo "
                           "voltaria esses arquivos para uma versão antiga")
            continue
        novo = next((o for o in cobertores if o["item"]["id"] == e["item"].get("substituido_por")
                     and not da_rota(e) and not da_rota(o)), None)
        if novo:
            e["decisao"], e["coberto_por"] = PULAR_COBERTO, novo["item"]["id"]
            e["cobertos_por"] = [novo["item"]["id"]]
            e["motivo"] = f"o {nome(novo)}, que também está na pasta, é a versão mais nova do mesmo programa"
            continue
        e["decisao"] = INSTALAR
        e["motivo"] = "nenhum outro pacote baixado traz tudo o que ele instala"

    # Cobertura combinada (regra 4): do mais antigo para o mais novo, um de cada vez, contra
    # os pacotes que AINDA ficam. Como quem sai nunca cobre ninguém e cada arquivo de quem sai
    # está num que fica com data >=, nenhum arquivo se perde (vale por transitividade).
    def fica_e_cobre(o):
        return o["decisao"] == INSTALAR and o["na_rota_final"] and bool(o["ficha"].get("arquivos"))

    candidatos = sorted((e for e in ok if e["decisao"] == INSTALAR and not e.get("combo")
                         and e["ficha"].get("arquivos")),
                        key=lambda x: (x["ficha"].get("data_pacote", 0),
                                       1 if x["item"].get("decisao") == "INSTALAR" else 0,
                                       x["item"]["id"]))
    for e in candidatos:
        outros = [o for o in ok if o is not e and fica_e_cobre(o) and pode_cobrir(e, o)]
        if len(outros) < 2:
            continue
        quem = {}
        for p, (mt, ck) in e["ficha"]["arquivos"].items():
            c = [o for o in outros if _cobre(mt, ck, o["ficha"]["arquivos"].get(p))]
            if not c:
                break
            quem[p] = c
        else:
            restante, escolhidos = set(quem), []
            while restante:  # poucos pacotes para explicar: o que cobre mais primeiro
                melhor = max(outros, key=lambda o: (sum(1 for p in restante if o in quem[p]),
                                                    1 if o.get("combo") else 0,
                                                    o["ficha"].get("data_pacote", 0), o["item"]["id"]))
                feitos = {p for p in restante if melhor in quem[p]}
                escolhidos.append((melhor, len(feitos)))
                restante -= feitos
            lista = " + ".join(f"{nome(o)} ({n} arquivo(s))" for o, n in escolhidos)
            disponiveis = {h for o in outros for h in scripts(o).values()}
            faltam = sorted(n for n, h in scripts(e).items() if h not in disponiveis)
            if faltam:
                e["motivo"] = ("os arquivos dele já vêm em outros pacotes, mas ele tem script de "
                               "instalação próprio: instale por segurança")
                e["evidencias"].append(
                    f"todos os arquivos estão na soma de: {lista}; mas nenhum deles traz igual o(s) "
                    f"script(s) {', '.join(faltam[:4])}, que podem fazer trabalho fora do BOM")
                continue
            ids = [o["item"]["id"] for o, _ in escolhidos]
            e["coberto_por"], e["cobertos_por"] = " + ".join(ids), ids
            e["decisao"] = PULAR_COMBO if all(o.get("combo") for o, _ in escolhidos) else PULAR_COBERTO
            e["motivo"] = (f"já vem na soma de: {lista}. Cada um dos {len(quem)} arquivo(s) dele "
                           "está em um desses pacotes, em versão igual ou mais nova")

    # Regras de recibo (IFRequirementDicts / InstallationCheck / Distribution).
    por_nome = {}
    for o in ok:
        for n in o["nomes"]:
            por_nome.setdefault(n, o)

    def fica(o):
        return o["decisao"] in (INSTALAR, ANTES_COMBO, SEM_ARQUIVOS)

    def recibos(e, existe):
        for r in e["ficha"].get("regras", []):
            if r.get("tipo") == "recibo" and r.get("existe") is existe:
                outro = por_nome.get(str(r.get("alvo", "")).lower())
                if outro and outro is not e:
                    yield outro

    for e in ok:
        for outro in recibos(e, False):
            if fica(e) and fica(outro):
                e["decisao"], e["coberto_por"] = PULAR_COBERTO, outro["item"]["id"]
                e["cobertos_por"] = [outro["item"]["id"]]
                e["motivo"] = f"ele mesmo não aceita ser instalado depois do {nome(outro)}"
    mudou = True
    while mudou:
        mudou = False
        for e in ok:
            if not fica(e):
                continue
            for outro in recibos(e, True):
                if fica(outro):
                    continue
                if outro["na_rota_final"]:
                    outro["decisao"] = INSTALAR
                    outro["motivo"] = f"precisa estar instalado antes do {nome(e)}"
                elif outro.get("instala_base") and not outro.get("combo"):
                    outro["decisao"] = ANTES_COMBO
                    outro["motivo"] = (f"precisa estar instalado antes do {nome(e)}, e só aceita "
                                       "ser instalado antes do Combo")
                else:  # não instala nem antes nem depois do Combo: não dá para trazer de volta
                    aviso = (f"exige o recibo do {nome(outro)}, que não instala no {base} nem no "
                             f"{final}: o Instalador pode recusar este pacote")
                    if aviso not in e["evidencias"]:
                        e["evidencias"].append(aviso)
                    continue
                outro["coberto_por"] = outro["cobertos_por"] = None
                mudou = True

    # Dependências entre os que ficam (o exigido vem antes de quem o exige).
    nos = [x for x in ok if fica(x)]
    deps = {x["item"]["id"]: {o["item"]["id"] for o in recibos(x, True) if fica(o)} for x in nos}
    por_id = {x["item"]["id"]: x for x in nos}
    principal = {i for i, x in por_id.items() if da_rota(x)}
    mudou = True
    while mudou:  # um opcional exigido pela rota passa a fazer parte dela
        mudou = False
        for i in list(principal):
            novos = deps.get(i, set()) - principal
            if novos:
                principal |= novos
                mudou = True
    for i, x in por_id.items():
        x["exigido_pela_rota"] = i in principal and not da_rota(x)

    # Regra 8: entre os que vêm depois do Combo, antes[x] = {quem tem de vir antes: nº de arquivos}.
    def fase(x):
        return 0 if x["decisao"] == ANTES_COMBO else (1 if x.get("combo") else 2)
    antes = {i: {} for i in por_id}
    depois = [x for x in nos if fase(x) == 2]
    for n, a in enumerate(depois):
        for b in depois[n + 1:]:
            ab, ba = _mais_velhos(a["ficha"], b["ficha"]), _mais_velhos(b["ficha"], a["ficha"])
            if ab > ba:
                antes[b["item"]["id"]][a["item"]["id"]] = ab
            elif ba > ab:
                antes[a["item"]["id"]][b["item"]["id"]] = ba

    # O QuickTime vem antes de quem confere a versão dele, a não ser que desfaça arquivos dele
    # (e o iCal, idem).
    for q in depois:
        for tipo, (arquivo, _, _) in CONFERIDOS.items():
            if arquivo not in (q["ficha"].get("arquivos") or {}):
                continue
            for x in depois:
                i, j = x["item"]["id"], q["item"]["id"]
                if i != j and i not in antes[j] and any(
                        r.get("tipo") == tipo for r in x["ficha"].get("regras", [])):
                    deps[i].add(j)

    # Opcional que precisa vir antes de algum pacote da rota principal: logo depois do Combo.
    cedo, fila = set(), list(principal)
    while fila:
        i = fila.pop()
        for j in (deps[i] | set(antes[i])) - principal - cedo:
            cedo.add(j)
            fila.append(j)

    # Ordem: antes do Combo → Combo → opcionais que vêm cedo → rota principal → opcionais, cada
    # grupo pela data dos arquivos, mas sempre com o que vem antes na frente (topológica).
    def chave(x):
        i = x["item"]["id"]
        grupo = 0 if i in cedo else (1 if i in principal else 2)
        return (fase(x), grupo, x["ficha"].get("data_pacote", 0), i)
    feitos, n = set(), 0
    while len(feitos) < len(nos):
        restam = [x for x in nos if x["item"]["id"] not in feitos]
        livres = [x for x in restam if not (deps[x["item"]["id"]] - feitos)]
        prontos = [x for x in livres if not (set(antes[x["item"]["id"]]) - feitos)]
        if not livres:  # ciclo de recibos: quebra pela ordem normal e registra
            x = min(restam, key=chave)
            outros_ids = sorted(deps[x["item"]["id"]] - feitos)
            x["evidencias"].append("dependência circular de recibos com " + ", ".join(
                nome(por_id[i]) for i in outros_ids) + ": a ordem segue a data dos pacotes")
        elif not prontos:  # ciclo só de datas de arquivos: o que desfaz menos arquivos primeiro
            x = min(livres, key=lambda x: (fase(x), sum(
                v for i, v in antes[x["item"]["id"]].items() if i not in feitos), chave(x)))
        else:
            x = min(prontos, key=chave)
        n += 1
        x["ordem"] = n
        feitos.add(x["item"]["id"])

    for x in nos:  # explica por que um opcional vem cedo
        i = x["item"]["id"]
        alvos = sorted(((antes[j][i], por_id[j]) for j in principal if i in antes[j]
                        and x["ordem"] < por_id[j]["ordem"]), key=lambda v: (-v[0], v[1]["ordem"]))
        if i in cedo and alvos:
            x["motivo"] += ("; se for usar, instale agora: depois ele poria arquivos antigos por cima de "
                            + ", ".join(f"{nome(o)} ({q} arquivo(s))" for q, o in alvos[:4]))

    # Confere o resultado: algum arquivo termina mais antigo do que já esteve?
    novo, ultimo = {}, {}
    for x in sorted(nos, key=lambda x: x["ordem"]):
        for p, (mt, ck) in (x["ficha"].get("arquivos") or {}).items():
            ultimo[p] = (mt, ck, x)
            if p not in novo or mt > novo[p][0]:
                novo[p] = (mt, ck, x)
    perdas = {}
    for p, (mt, ck, x) in ultimo.items():
        if mt < novo[p][0] and ck != novo[p][1]:
            par = (x["item"]["id"], novo[p][2]["item"]["id"])
            perdas[par] = perdas.get(par, 0) + 1
    for (i, j), q in sorted(perdas.items()):
        por_id[i]["evidencias"].append(
            f"atenção: deixa {q} arquivo(s) em versão mais antiga que a do {nome(por_id[j])}")
    for e in entradas:
        for k in ("_cob", "nomes"):
            e.pop(k, None)
        equivalentes = DECISAO_CATALOGO_EQUIVALENTE.get(e["decisao"])
        e["concorda_catalogo"] = None if equivalentes is None or e["item"].get("avulso") else (e["item"].get("decisao") in equivalentes)
    return entradas


# ======================================================================================
# Execução sobre a pasta de destino
# ======================================================================================
def _chave_cache(rel: str, st) -> str:
    return f"{rel}|{st.st_size}|{st.st_mtime_ns}"


_EXT_INSTALADOR = (".dmg", ".pkg", ".tar", ".tar.gz", ".tgz", ".zip")
_LIMITE_AVULSO = 2_000_000_000  # maior que isto é disco de instalação, não update
_RE_VERSAO_NO_CAMINHO = re.compile(r"(?<![\d.])10\.([0-5])(?!\d)")
_RE_DISCO = re.compile(r"^(OSInstall|Essentials|EssentialSystemSoftware|BaseSystem)\.m?pkg$", re.I)


def _chave_nome(nome: str) -> str:
    """Nome de arquivo sem maiúsculas, espaços nem pontuação ("Java 1.4.2.dmg" = "java142.dmg")."""
    return re.sub(r"[^a-z0-9]", "", nome.lower())


_RE_EXTENSOES = re.compile(r"(\.(dmg|m?pkg|tar|gz|tgz|zip|bin|smi|img))+$")
_EMBALAGEM_TAR = 10240  # quanto o .tar da Apple é maior que o .pkg.tar que vem dentro dele


def _eh_pasta_pacote(p: Path) -> bool:
    """Um .pkg/.mpkg antigo é uma pasta (o Finder mostra como arquivo)."""
    return p.name.lower().endswith((".pkg", ".mpkg")) and (p / "Contents").is_dir()


def _estado(p: Path):
    """stat() de um arquivo; numa pasta de pacote, a soma dos tamanhos e a data mais nova."""
    if not p.is_dir():
        return p.stat()
    fichas = [f.stat() for f in p.rglob("*") if f.is_file()]
    return SimpleNamespace(st_size=sum(s.st_size for s in fichas),
                           st_mtime_ns=max((s.st_mtime_ns for s in fichas), default=0))


class Reconhecedor:
    """Diz qual item do catálogo um arquivo da pasta é, mesmo já descompactado.

    O update "Keynote2.0.2.tar" da Apple traz dentro "Keynote2.0.2.pkg.tar", que traz a pasta
    "Keynote2.0.2.pkg". O Mac abre essas embalagens sozinho, e a pasta do usuário fica com as
    versões de dentro."""

    def __init__(self, itens: list[dict]):
        self.por_nome: dict[str, list] = {}
        self.por_raiz: dict[str, list] = {}
        for it in itens:
            if it.get("decisao") == "EXCLUIR — SERVER":
                continue
            nomes = {n for n in (it.get("arquivo_esperado"), it.get("arquivo_destino"))
                     if n and n.lower().endswith(_EXT_INSTALADOR)}
            for tabela, chaves in ((self.por_nome, {_chave_nome(n) for n in nomes}),
                                   (self.por_raiz, {self._raiz(n) for n in nomes})):
                for c in chaves:
                    tabela.setdefault(c, []).append(it)

    @staticmethod
    def _raiz(nome: str) -> str:
        return _chave_nome(_RE_EXTENSOES.sub("", nome.lower()))

    def candidatos(self, nome: str, tamanho: int | None, versao: str | None = None) -> list[dict]:
        """Itens possíveis. `tamanho` None = pasta de pacote; `versao` = a do caminho, se houver."""
        def da_versao(lista):
            return [it for it in lista if versao in (None, it.get("os_codigo"))]
        exatos = da_versao(self.por_nome.get(_chave_nome(nome), []))
        if exatos and tamanho is not None:
            return [it for it in exatos if it.get("tamanho_bytes") == tamanho] or exatos
        mesma_raiz = da_versao(self.por_raiz.get(self._raiz(nome), []))
        if tamanho is None:
            return mesma_raiz
        if nome.lower().endswith((".pkg.tar", ".mpkg.tar")):
            return [it for it in mesma_raiz if it.get("tamanho_bytes") == tamanho + _EMBALAGEM_TAR]
        # Outra embalagem (X11User.dmg = X11User.pkg) só vale se o app não baixa o item: um link
        # de mesmo nome e outro formato costuma ser outra versão.
        return [it for it in mesma_raiz if not it.get("download_direto")]


def _item_avulso(rel: str) -> dict:
    """Item provisório para um instalador da pasta que o catálogo não conhece."""
    nome = rel.rsplit("/", 1)[-1]
    if re.search(r"sec(urity)?[ _-]?upd", nome, re.I):
        categoria = "Segurança"
    elif re.search(r"java", nome, re.I):
        categoria = "Java e Runtimes"
    elif re.search(r"mac ?os ?x ?upd", nome, re.I):
        categoria = "Sistema e Combos"
    else:
        categoria = "Aplicativos"
    m = _RE_VERSAO_NO_CAMINHO.search(rel)
    return {"id": f"pasta:{rel}", "os_codigo": f"10.{m.group(1)}" if m else None,
            "os_nome": "sua pasta", "categoria": categoria, "decisao": None, "avulso": True,
            "nome_oficial": nome, "arquivo_destino": nome, "caminho_relativo": rel}


def listar_pacotes(base: Path, itens: list[dict], versoes=None) -> list[tuple[dict, Path]]:
    """Instaladores que já estão na pasta: [(item, caminho)]. Nada é movido nem alterado.

    Entram os baixados pelo app (no caminho do catálogo), os que o app não tem de onde baixar
    mas estão na pasta com o nome do catálogo, em qualquer subpasta, e os que o catálogo não
    conhece (item com "avulso": True)."""
    base, versoes = Path(base), set(versoes or VERSAO_FINAL)
    achados, no_lugar, usados = [], set(), set()
    for it in itens:
        if not it.get("caminho_relativo"):
            continue
        p = base.joinpath(*it["caminho_relativo"].split("/"))
        if p.is_file():
            no_lugar.add(it["caminho_relativo"].lower())
            usados.add((_chave_nome(p.name), p.stat().st_size))
            if it.get("os_codigo") in versoes:
                achados.append((it, p))
    com_arquivo = {it["id"] for it, _ in achados}
    reconhecedor = Reconhecedor(itens)
    for raiz, pastas, nomes in os.walk(base):
        pacotes = {p for p in pastas if _eh_pasta_pacote(Path(raiz) / p)}
        pastas[:] = sorted(p for p in pastas if not p.startswith(".") and p not in pacotes)
        for nome in sorted(nomes + list(pacotes)):
            p = Path(raiz) / nome
            rel = p.relative_to(base).as_posix()
            if nome.startswith(".") or rel.lower() in no_lugar or not (
                    nome in pacotes or nome.lower().endswith(_EXT_INSTALADOR)):
                continue
            try:
                if p.is_symlink() or not (nome in pacotes or p.is_file()):
                    continue
                tamanho = _estado(p).st_size
                chave = (_chave_nome(nome), tamanho)
            except OSError:
                continue
            if chave in usados:  # outra cópia do mesmo arquivo
                continue
            usados.add(chave)
            avulso = _item_avulso(rel)
            todos = reconhecedor.candidatos(nome, None if nome in pacotes else tamanho,
                                            avulso["os_codigo"])
            cands = [it for it in todos if it["id"] not in com_arquivo]
            if todos and not cands and (nome in pacotes or nome.lower().endswith((".pkg.tar", ".mpkg.tar"))
                                        or any(it.get("tamanho_bytes") == tamanho for it in todos)):
                continue  # o mesmo update de novo, em outra embalagem
            if len(cands) > 1 and nome not in pacotes and any(it.get("sha1") for it in cands):
                # Mesmo nome, versões diferentes (2007-004 v1.0 e v1.1): a soma da Apple decide.
                soma = _hashes(p, lambda: False)[0]
                cands = [it for it in cands if (it.get("sha1") or "").lower() == soma] or cands
            if len(cands) == 1:  # sem a soma, com dois candidatos não dá para saber
                com_arquivo.add(cands[0]["id"])
                if cands[0].get("os_codigo") in versoes:
                    achados.append(({**cands[0], "arquivo_destino": nome, "caminho_relativo": rel}, p))
            elif avulso["os_codigo"] is None or avulso["os_codigo"] in versoes:
                achados.append(({**avulso, "candidatos": cands}, p))
    return achados


# Tudo o que pode ser um instalador antigo, mesmo o que o app não sabe abrir.
_EXT_INVENTARIO = _EXT_INSTALADOR + (".iso", ".cdr", ".toast", ".img", ".smi", ".bin", ".hqx",
                                     ".sit", ".sitx", ".gz", ".mpkg")
TEM_LINK, FALTA_LINK, FORA_CATALOGO = ("o app já baixa", "o app conhece, mas não tem de onde baixar",
                                       "o catálogo não conhece este arquivo")


def _hashes(p: Path, cancelar) -> tuple[str, str]:
    h1, h256 = hashlib.sha1(), hashlib.sha256()
    with open(p, "rb") as f:
        while bloco := f.read(4 << 20):
            if cancelar():
                return "", ""
            h1.update(bloco)
            h256.update(bloco)
    return h1.hexdigest(), h256.hexdigest()


def inventariar(base: Path, itens: list[dict], presentes: list[tuple[dict, Path]], cache: dict,
                cancelar=lambda: False, avisar=lambda rel: None, sobre: dict | None = None) -> list[dict]:
    """Lista todos os instaladores da pasta, para saber o que existe nela e falta no catálogo.

    Só caminhos relativos à pasta (nada de nome de usuário). O SHA-1/SHA-256 é calculado só no que
    o app não sabe baixar; `cache` ({chave: [sha1, sha256]}) evita repetir a conta. `sobre`
    ({caminho: texto}) é o que o próprio instalador diz de si, para os que o catálogo não descreve."""
    base, reconhecedor = Path(base), Reconhecedor(itens)
    de_quem = {p: it for it, p in presentes}
    por_caminho = {it["caminho_relativo"].lower(): it for it in itens if it.get("caminho_relativo")}
    por_sha1 = {it["sha1"].lower(): it for it in itens if it.get("sha1")}
    linhas = []
    for raiz, pastas, nomes in os.walk(base):
        pacotes = [p for p in pastas if p.lower().endswith((".pkg", ".mpkg"))]
        pastas[:] = sorted(p for p in pastas if not p.startswith(".") and p not in pacotes)
        for nome in sorted(pacotes + nomes):
            p = Path(raiz) / nome
            if cancelar():
                return linhas
            if nome.startswith(".") or not nome.lower().endswith(_EXT_INVENTARIO) or p.is_symlink():
                continue
            rel = p.relative_to(base).as_posix()
            it = de_quem.get(p) or por_caminho.get(rel.lower()) or {}
            if not it:  # cópia de um update que já entrou na lista em outra embalagem
                cands = reconhecedor.candidatos(nome, None if p.is_dir() else p.stat().st_size,
                                                _item_avulso(rel)["os_codigo"])
                it = cands[0] if len(cands) == 1 else {}
            avulso = not it or it.get("avulso")
            situacao = FORA_CATALOGO if avulso else TEM_LINK if it.get("download_direto") else FALTA_LINK
            linha = {"arquivo": rel, "tamanho_bytes": "", "situacao": situacao,
                     "versao": it.get("os_codigo") or "", "id_catalogo": "" if avulso else it["id"],
                     "nome_catalogo": "" if avulso else it.get("nome_oficial"),
                     "o_que_e": it.get("descricao") or (sobre or {}).get(rel, ""), "sha1": "", "sha256": ""}
            linhas.append(linha)
            if p.is_dir():
                if situacao != TEM_LINK:
                    linha["situacao"] += " (pasta de pacote, sem SHA)"
                continue
            try:
                st = p.stat()
                linha["tamanho_bytes"] = st.st_size
                if situacao != TEM_LINK:
                    chave = _chave_cache(rel, st)
                    if chave not in cache:
                        avisar(rel)
                        par = _hashes(p, cancelar)
                        if not par[0]:
                            return linhas
                        cache[chave] = list(par)
                    linha["sha1"], linha["sha256"] = cache[chave]
                    igual = por_sha1.get(linha["sha1"])  # conhecido, só que com outro nome
                    if igual:
                        linha.update(id_catalogo=igual["id"], nome_catalogo=igual.get("nome_oficial"),
                                     versao=igual.get("os_codigo") or "",
                                     situacao=TEM_LINK if igual.get("download_direto") else FALTA_LINK)
            except OSError as e:
                linha["situacao"] += f" (não consegui ler: {e.strerror})"
    return linhas


def _recusar_avulso(item: dict, tamanho: int) -> str | None:
    if re.search(r"srvr|server", item["nome_oficial"], re.I):
        return "é do Mac OS X Server"
    if tamanho > _LIMITE_AVULSO:
        return "é grande demais para ser um update; parece um disco de instalação"
    return None


def _sobre_si(ficha: dict) -> str:
    """O que o próprio instalador diz de si: nome, versão e o começo do LeiaMe."""
    p = ficha["pacotes"][0]
    nome = " ".join(str(x) for x in (p.get("nome"), p.get("versao")) if x)
    leia = re.sub(r"\s+", " ", ficha.get("readme") or "").strip()
    return f"{nome} ({p.get('identificador') or 'sem identificador'})" + (f": {leia[:300]}" if leia else "")


def _versoes_aceitas(ficha: dict) -> list[str]:
    """Sistemas em que o pacote instala em alguma versão (o 2005-001 só aceita o 10.3.7)."""
    def pontos(v):
        ultimo = int(VERSAO_FINAL[v].split(".")[2])
        return {VERSAO_BASE[v], *(f"{v}.{n}" for n in range(1, ultimo + 1))}
    return [v for v in VERSAO_FINAL
            if any(instala_em(ficha_no_sistema(ficha, s)[0], s)[0] for s in pontos(v))]


def _situar_avulso(item: dict, ficha: dict, nomes_so: dict,
                   da_pasta: str | None = None) -> tuple[dict | None, str | None]:
    """Descobre a versão do sistema do avulso. Devolve (item pronto, None) ou (None, motivo).

    `da_pasta` é a versão da maioria dos outros instaladores: desempata o que serve em várias."""
    if any(_RE_DISCO.match(n) for p in ficha["pacotes"]
           for n in [p["nome"] or ""] + [s.get("nome") or "" for s in p.get("subpacotes") or []]):
        return None, "é um disco de instalação do sistema: ele vem antes de tudo, não é um update"
    v = item["os_codigo"]
    if not v:
        serve = _versoes_aceitas(ficha)
        if da_pasta in serve:
            serve = [da_pasta]
        if len(serve) != 1:
            return None, ("não consegui descobrir de qual versão do Mac OS X ele é; ponha-o numa "
                          "pasta com o número da versão no nome (ex.: 10.3)")
        v = serve[0]
    do_catalogo = [c for c in item.get("candidatos") or [] if c.get("os_codigo") == v]
    if len(do_catalogo) == 1:
        return {**do_catalogo[0], "arquivo_destino": item["arquivo_destino"],
                "caminho_relativo": item["caminho_relativo"]}, None
    return {**item, "os_codigo": v, "os_nome": nomes_so.get(v) or v}, None


def analisar_pasta(base: Path, itens: list[dict], versoes=None, progresso=lambda *a: None,
                   cancelar=lambda: False) -> dict:
    """Analisa os instaladores que estão em `base` (ver listar_pacotes). Devolve o resultado."""
    base = Path(base)
    versoes = set(versoes or VERSAO_FINAL)
    cache_path = base / NOME_CACHE
    cache, hashes = {}, {}
    if cache_path.is_file():
        try:
            c = json.loads(cache_path.read_text(encoding="utf-8"))
            if c.get("versao") == VERSAO_CACHE:
                cache, hashes = c.get("fichas", {}), c.get("hashes", {})
        except (OSError, ValueError):
            cache, hashes = {}, {}
    presentes = listar_pacotes(base, itens, versoes)
    nomes_so = {it.get("os_codigo"): it.get("os_nome") for it in itens}
    resultado = {"base": str(base), "gerado_em": time.strftime("%Y-%m-%d %H:%M"),
                 "plataforma": sys.platform, "versoes": {}, "nao_baixados": {}, "fora_da_rota": []}
    entradas_por_versao: dict[str, list] = {v: [] for v in sorted(versoes, key=vtupla)}
    novo_cache, finais, sobre, indecisos = {}, {}, {}, []
    with tempfile.TemporaryDirectory(prefix="rota_limpa_") as tmp:
        for n, (it, p) in enumerate(presentes, 1):
            if cancelar():
                break
            progresso(n, len(presentes), it)
            st = _estado(p)
            recusa = _recusar_avulso(it, st.st_size) if it.get("avulso") else None
            if recusa:
                resultado["fora_da_rota"].append({"arquivo": it["caminho_relativo"], "motivo": recusa})
                continue
            chave = _chave_cache(it["caminho_relativo"], st)
            entrada = {"item": it, "ficha": None, "erro": None}
            if cache.get(chave, {}).get("ficha"):  # só sucesso fica no cache
                entrada["ficha"] = cache[chave]["ficha"]
            else:
                trabalho = Path(tmp) / f"a{n}"
                trabalho.mkdir()
                try:
                    entrada["ficha"] = analisar_arquivo(p, trabalho)
                except (ErroAnalise, OSError, subprocess.SubprocessError, tarfile.TarError,
                        zipfile.BadZipFile, ValueError) as e:
                    entrada["erro"] = str(e) or e.__class__.__name__
                finally:
                    shutil.rmtree(trabalho, ignore_errors=True)
            if entrada["ficha"]:
                # Falhas NÃO entram no cache: podem ser do ambiente (sem 7-Zip, hdiutil
                # ocupado...) e devem ser tentadas de novo na próxima análise.
                novo_cache[chave] = {"ficha": entrada["ficha"]}
            if it.get("avulso"):
                if not entrada["ficha"]:
                    resultado["fora_da_rota"].append({"arquivo": it["caminho_relativo"],
                                                      "motivo": entrada["erro"]})
                    continue
                sobre[it["caminho_relativo"]] = _sobre_si(entrada["ficha"])
                item, recusa = _situar_avulso(it, entrada["ficha"], nomes_so)
                if item is None:
                    indecisos.append((entrada, p))
                    continue
                finais[p] = entrada["item"] = it = item
            if it["os_codigo"] in versoes:
                entradas_por_versao[it["os_codigo"]].append(entrada)
    contagem = sorted(((len(e), v) for v, e in entradas_por_versao.items() if e), reverse=True)
    maioria = contagem[0][1] if contagem and (len(contagem) == 1 or contagem[0][0] > contagem[1][0]) else None
    supostos = []
    for entrada, p in indecisos:
        item, recusa = _situar_avulso(entrada["item"], entrada["ficha"], nomes_so, maioria)
        if item is None:
            resultado["fora_da_rota"].append({"arquivo": entrada["item"]["caminho_relativo"], "motivo": recusa})
            continue
        finais[p] = entrada["item"] = item
        entradas_por_versao[maioria].append(entrada)
        supostos.append(entrada)
    presentes = [(finais.get(p, it), p) for it, p in presentes]
    resultado["inventario"] = inventariar(
        base, itens, presentes, hashes, cancelar,
        lambda rel: progresso(len(presentes), len(presentes) or 1, {
            "id": rel, "os_nome": "log da pasta", "arquivo_destino": f"conferindo {rel}"}), sobre)
    try:
        guardar = {k: v for k, v in cache.items() if v.get("ficha")}
        guardar.update(novo_cache)
        cache_path.write_text(json.dumps({"versao": VERSAO_CACHE, "fichas": guardar, "hashes": hashes}),
                              encoding="utf-8")
    except OSError:
        pass
    baixados = {it["id"] for it, _ in presentes}
    for v, entradas in entradas_por_versao.items():
        if not entradas:
            continue
        resultado["versoes"][v] = calcular_rota(entradas, v)
        resultado["nao_baixados"][v] = sum(
            1 for it in itens if it.get("os_codigo") == v and it.get("download_direto")
            and it["id"] not in baixados)
    for e in supostos:
        e["evidencias"].append("aceita mais de uma versão do Mac OS X; entrou nesta porque é a da "
                               "maioria dos instaladores da pasta")
    return resultado


# ======================================================================================
# Relatórios
# ======================================================================================
def _linha_resumo(e: dict) -> dict:
    it = e["item"]
    return {
        "versao": it.get("os_nome"), "ordem": e.get("ordem") or "", "id": it["id"],
        "nome": it.get("nome_oficial"), "o_que_e": it.get("descricao") or "",
        "arquivo": it.get("caminho_relativo"),
        "categoria": it.get("categoria"), "decisao_calculada": e["decisao"],
        "motivo": e.get("motivo"), "coberto_por": e.get("coberto_por") or "",
        "decisao_catalogo": ROTULO_CATALOGO.get(it.get("decisao"), it.get("decisao")),
        "concorda_catalogo": "" if e.get("concorda_catalogo") is None else
        ("SIM" if e["concorda_catalogo"] else "NÃO"),
        "evidencias": " | ".join(e.get("evidencias") or []),
    }


def gravar_relatorios(resultado: dict, base: Path) -> dict[str, Path]:
    base = Path(base)
    linhas = [_linha_resumo(e) for v in resultado["versoes"].values() for e in v]
    # CSV
    buf = io.StringIO()
    campos = list(linhas[0].keys()) if linhas else ["versao"]
    w = csv.DictWriter(buf, fieldnames=campos, delimiter=";", lineterminator="\n")
    w.writeheader()
    for l in linhas:
        w.writerow(l)
    caminho_csv = base / NOME_CSV
    caminho_csv.write_bytes(("\ufeff" + buf.getvalue()).encode("utf-8"))  # sem newline=: Python 3.9
    # Inventário: o que existe na pasta, para completar o catálogo
    buf = io.StringIO()
    inventario = resultado.get("inventario") or []
    w = csv.DictWriter(buf, delimiter=";", lineterminator="\n", fieldnames=[
        "arquivo", "tamanho_bytes", "situacao", "versao", "id_catalogo", "nome_catalogo", "o_que_e",
        "sha1", "sha256"])
    w.writeheader()
    w.writerows(inventario)
    caminho_inv = base / NOME_INVENTARIO
    caminho_inv.write_bytes(("\ufeff" + buf.getvalue()).encode("utf-8"))
    # JSON (sem as listas completas de arquivos, para ficar leve)
    leve = {"base": resultado["base"], "gerado_em": resultado["gerado_em"],
            "plataforma": resultado["plataforma"], "nao_baixados": resultado["nao_baixados"],
            "fora_da_rota": resultado.get("fora_da_rota", []),
            "versoes": {}}
    for v, entradas in resultado["versoes"].items():
        leve["versoes"][v] = []
        for e in entradas:
            f = e.get("ficha") or {}
            leve["versoes"][v].append({
                **_linha_resumo(e), "regras": f.get("regras", []),
                "mensagens": f.get("mensagens", []), "pacotes": f.get("pacotes", []),
                "n_arquivos": len(f.get("arquivos") or {}), "mencoes": f.get("mencoes", [])})
    caminho_json = base / NOME_JSON
    caminho_json.write_text(json.dumps(leve, ensure_ascii=False, indent=1), encoding="utf-8")
    import instalador  # aqui dentro: o instalador importa este módulo
    scripts = instalador.gravar_scripts(resultado, base)
    resultado["scripts"] = {v: c.name for v, c in scripts.items()}
    assistente = instalador.copiar_assistente(base) if scripts else None
    resultado["assistente"] = assistente.name if assistente else None
    caminho_html = base / NOME_HTML
    caminho_html.write_text(_html(resultado), encoding="utf-8")
    return {"html": caminho_html, "csv": caminho_csv, "json": caminho_json,
            "inventario": caminho_inv, "scripts": scripts, "assistente": assistente}


def _raros(resultado: dict) -> list[dict]:
    return [x for x in resultado.get("inventario") or [] if not x["situacao"].startswith(TEM_LINK)]


def _html(resultado: dict) -> str:
    esc = html.escape
    partes = [
        "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'>",
        "<title>O que instalar — Mac OS X 10.0 a 10.5</title><style>",
        "body{font-family:-apple-system,Helvetica,Arial,sans-serif;max-width:1100px;margin:24px auto;"
        "padding:0 16px;color:#1d1d1f;line-height:1.45}h1{font-size:24px}h2{margin-top:36px;"
        "border-bottom:2px solid #d2d2d7;padding-bottom:4px}h3{font-size:16px;margin-top:22px}"
        "table{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0}"
        "th,td{border:1px solid #d2d2d7;padding:5px 7px;text-align:left;vertical-align:top}"
        "th{background:#f5f5f7}.ok{color:#1a7f37}.pular{color:#6e6e73}.alerta{color:#b3261e}"
        ".nota{background:#f5f5f7;border-radius:8px;padding:10px 14px;font-size:13px}"
        "code{font-size:12px}</style></head><body>",
        "<h1>O que instalar, e em que ordem</h1>",
        f"<p>Gerado em {esc(resultado['gerado_em'])} sobre <code>{esc(resultado['base'])}</code>.</p>",
        "<div class='nota'>Este relatório faz o que a Atualização de Software da Apple fazia: "
        "olha os pacotes que você baixou e diz o que instalar, em que ordem, e o que não precisa. "
        "<b>Instale de cima para baixo</b>, depois de instalar o sistema base. Para decidir, o app "
        "abriu cada pacote (sem instalar nada): um pacote não precisa ser instalado quando <b>todos</b> os "
        "arquivos dele já vêm num pacote mais novo, ou na soma dos pacotes que ficam (e os "
        "scripts de instalação dele também), ou quando ele não aceita ser instalado nessa "
        "versão do sistema. Um pacote que outro exige vem sempre antes dele, e quem traz arquivos mais "
        "antigos vem antes de quem traz os mais novos. A coluna <i>Catálogo</i> mostra o que o projeto dizia antes; "
        "<span class='alerta'>diferente</span> marca onde os pacotes mostram outra coisa. Entram "
        "todos os instaladores que estão nesta pasta, inclusive os que o app não baixou.</div>",
    ]
    for v, entradas in resultado["versoes"].items():
        nome = entradas[0]["item"].get("os_nome") if entradas else v
        rota = sorted([e for e in entradas if e.get("ordem")], key=lambda e: e["ordem"])
        pular = [e for e in entradas if e["decisao"] in (PULAR_COBERTO, PULAR_COMBO, PULAR_IDENTICO,
                                                          NAO_INSTALA)]
        falhas = [e for e in entradas if e["decisao"] == NAO_ANALISADO]
        diverge = [e for e in entradas if e.get("concorda_catalogo") is False]
        partes.append(f"<h2>{esc(nome)} <small>(sistema final {esc(VERSAO_FINAL[v])})</small></h2>")
        partes.append(f"<p>{len(entradas)} pacote(s) verificado(s): <b>instalar {len(rota)}</b>, "
                      f"não precisa {len(pular)}"
                      + (f", não consegui abrir {len(falhas)}" if falhas else "")
                      + (f", <span class='alerta'>{len(diverge)} diferente(s) do catálogo</span>"
                         if diverge else "")
                      + f". Ainda não baixados: {resultado['nao_baixados'].get(v, 0)}.</p>")
        script = (resultado.get("scripts") or {}).get(v)
        if script:
            if v in ("10.0", "10.1"):
                como = ("O comando de instalação automática só chegou no Mac OS X 10.2. Neste "
                        "sistema, o arquivo abre cada pacote na ordem desta lista e espera você "
                        "terminar no Instalador da Apple.")
            else:
                como = ("Ele pede a senha de administrador uma vez e instala tudo na ordem desta "
                        "lista, sem abrir o Instalador. Reinicia 1 vez depois do Combo (aí é só "
                        "abrir o arquivo de novo, que ele continua) e 1 vez no fim. Firmwares "
                        "ficam de fora: faça à mão.")
            partes.append(f"<div class='nota'><b>Instalar sozinho no Mac antigo:</b> leve esta pasta "
                          f"para o Mac com o {esc(nome)} e dê dois cliques em <code>{esc(script)}</code>. "
                          f"{como} Se o Mac não deixar abrir, no Terminal digite <code>sh</code>, "
                          "um espaço, arraste o arquivo para a janela e aperte Enter. Para só ver o "
                          f"que ele faria: <code>sh {esc(script)} --simular</code>."
                          + (f" <b>Prefere uma janela de Mac?</b> No Mac antigo (10.2 a 10.5), dê dois "
                             f"cliques em <code>{esc(resultado['assistente'])}</code>: ele cria o "
                             "<i>Assistente de Updates</i> nesta pasta e o abre (precisa das ferramentas "
                             "de desenvolvedor da Apple daquela versão, como o Xcode Tools 1.5 no Panther)."
                             if resultado.get("assistente") and v not in ("10.0", "10.1") else "")
                          + "</div>")
        blocos = [(k, list(g)) for k, g in groupby(rota, key=na_rota_principal)]
        for n, (da_principal, grupo) in enumerate(blocos):
            if da_principal:
                titulo = ("Instale nesta ordem — sistema, segurança e Java"
                          if not any(k for k, _ in blocos[:n]) else "Continue a instalação")
            elif n < len(blocos) - 1:
                titulo = "Opcionais que precisam vir agora — só os que você usa"
            else:
                titulo = "Opcionais — só se você usa esses programas ou aparelhos"
            partes.append(f"<h3>{esc(titulo)}</h3><table><tr><th>#</th><th>Pacote</th>"
                          "<th>Arquivo</th><th>Por quê</th><th>Catálogo</th></tr>")
            for e in grupo:
                it = e["item"]
                cat = esc(ROTULO_CATALOGO.get(it.get("decisao"), it.get("decisao") or ""))
                if e.get("concorda_catalogo") is False:
                    cat = f"<span class='alerta'>{cat} — diferente</span>"
                partes.append(f"<tr><td>{e['ordem']}</td><td class='ok'><b>{esc(it.get('nome_oficial') or it['id'])}</b>"
                              f"<br>{esc(it.get('descricao') or '')}"
                              f"<br><small>{esc(e['decisao'])}</small></td>"
                              f"<td><code>{esc(it.get('arquivo_destino') or '')}</code></td>"
                              f"<td>{esc(e['motivo'])}<br><small>{esc(' · '.join(e['evidencias']))}</small></td>"
                              f"<td>{cat}</td></tr>")
            partes.append("</table>")
        if pular:
            partes.append("<h3>Não precisa instalar</h3><table><tr><th>Pacote</th><th>Arquivo</th>"
                          "<th>Motivo</th><th>Catálogo</th></tr>")
            for e in sorted(pular, key=lambda x: x["item"]["id"]):
                it = e["item"]
                cat = esc(ROTULO_CATALOGO.get(it.get("decisao"), it.get("decisao") or ""))
                if e.get("concorda_catalogo") is False:
                    cat = f"<span class='alerta'>{cat} — diferente</span>"
                partes.append(f"<tr><td class='pular'><b>{esc(it.get('nome_oficial') or it['id'])}</b>"
                              f"<br>{esc(it.get('descricao') or '')}"
                              f"<br><small>{esc(e['decisao'])}</small></td>"
                              f"<td><code>{esc(it.get('arquivo_destino') or '')}</code></td>"
                              f"<td>{esc(e['motivo'])}<br><small>{esc(' · '.join(e['evidencias']))}</small></td>"
                              f"<td>{cat}</td></tr>")
            partes.append("</table>")
        if falhas:
            partes.append("<h3>Não consegui abrir</h3><ul>")
            for e in falhas:
                partes.append(f"<li><b>{esc(e['item'].get('nome_oficial') or e['item']['id'])}</b> "
                              f"(<code>{esc(e['item'].get('arquivo_destino') or '')}</code>): "
                              f"{esc(e['motivo'])}</li>")
            partes.append("</ul>")
    raros = _raros(resultado)
    if raros:
        partes.append(f"<h2>Você tem {len(raros)} arquivo(s) que o app não sabe baixar</h2><p>Para "
                      f"ajudar a completar o catálogo, envie o arquivo <code>{NOME_INVENTARIO}</code>, "
                      "que está nesta mesma pasta.</p><ul>")
        partes += [f"<li><code>{esc(x['arquivo'])}</code>"
                   + (f": {esc(x['nome_catalogo'])}" if x["nome_catalogo"] else "") + "</li>"
                   for x in raros]
        partes.append("</ul>")
    if resultado.get("fora_da_rota"):
        partes.append("<h2>Outros arquivos da pasta</h2><p>Não entraram na ordem acima:</p><ul>")
        partes += [f"<li><code>{esc(x['arquivo'])}</code>: {esc(x['motivo'])}</li>"
                   for x in resultado["fora_da_rota"]]
        partes.append("</ul>")
    partes.append("</body></html>")
    return "\n".join(partes)


def resumo_texto(resultado: dict) -> str:
    linhas = []
    for v, entradas in resultado["versoes"].items():
        nome = entradas[0]["item"].get("os_nome") if entradas else v
        rota = sorted([e for e in entradas if e.get("ordem")], key=lambda e: e["ordem"])
        pular = [e for e in entradas if e["decisao"] in (PULAR_COBERTO, PULAR_COMBO, PULAR_IDENTICO,
                                                          NAO_INSTALA)]
        falhas = [e for e in entradas if e["decisao"] == NAO_ANALISADO]
        div = sum(1 for e in entradas if e.get("concorda_catalogo") is False)
        linhas.append(f"== {nome}: instalar {len(rota)}, não precisa {len(pular)}"
                      + (f", não consegui abrir {len(falhas)}" if falhas else "")
                      + (f", {div} diferente(s) do catálogo" if div else ""))
        for e in rota:
            linhas.append(f"   {e['ordem']:>3}. {e['item'].get('nome_oficial')}  [{e['decisao']}]")
        for e in pular:
            linhas.append(f"   não precisa: {e['item'].get('nome_oficial')} — {e['motivo']}")
        for e in falhas:
            linhas.append(f"   não consegui abrir: {e['item'].get('nome_oficial')} — {e['motivo']}")
    raros = _raros(resultado)
    if raros:
        linhas.append(f"== {len(raros)} arquivo(s) da pasta que o app não sabe baixar "
                      f"(lista em {NOME_INVENTARIO}):")
        linhas += [f"   {x['arquivo']}" + (f" — {x['nome_catalogo']}" if x["nome_catalogo"] else "")
                   for x in raros]
    for x in resultado.get("fora_da_rota", []):
        linhas.append(f"   fora da ordem: {x['arquivo']} — {x['motivo']}")
    return "\n".join(linhas)
