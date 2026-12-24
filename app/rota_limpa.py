# -*- coding: utf-8 -*-
"""O que instalar (a "rota limpa" do projeto), calculado a partir dos pacotes já baixados.

Faz o papel que o Software Update da Apple fazia on-line: para cada versão do Mac OS X,
diz o que instalar depois do Combo, em que ordem, e o que pode ser pulado porque já
está dentro de outro pacote. Cada conclusão vem com a prova tirada dos próprios
pacotes:

  * Archive.bom / Bom     lista de arquivos (com data e checksum) que o pacote instala.
                          Se TODOS os arquivos do pacote A estão no pacote B com data
                          igual ou mais nova, B cobre A e A pode ser pulado.
  * InstallationCheck,    regras de versão do sistema (ex.: "recusa se ProductVersion <
    VolumeCheck,          10.3") e recibos citados. Um pacote que não instala no sistema
    IFRequirementDicts,   final (ex.: 10.3.9) fica fora da rota ou vai antes do Combo.
    Distribution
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
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
REPO_DIR = APP_DIR.parent

NOME_HTML = "O_QUE_INSTALAR.html"
NOME_CSV = "o_que_instalar.csv"
NOME_JSON = "o_que_instalar.json"
NOME_CACHE = ".analise_cache.json"
VERSAO_CACHE = 3  # aumente sempre que a leitura das fichas mudar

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
PULAR_COBERTO = "Pular — já incluído em outro"
PULAR_COMBO = "Pular — já vem no Combo"
PULAR_IDENTICO = "Pular — cópia repetida"
NAO_INSTALA = "Não instala nesta versão"
NAO_ANALISADO = "Não consegui abrir"
SEM_ARQUIVOS = "Instalar (sem lista de arquivos para comparar)"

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


# Só o que a análise precisa; o payload (Archive.pax.gz / Payload) nunca é extraído.
_PADROES_7Z = ["*.bom", "Bom", "*.plist", "InstallationCheck", "VolumeCheck", "*.strings",
               "*.rtf", "*.rtfd", "*.html", "*.htm", "*.txt", "Distribution", "PackageInfo",
               "*.dist", "*.info", "*.pkg", "*.mpkg"]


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

    def _rodar(self, cmd: list[str]) -> subprocess.CompletedProcess:
        return subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL,
                              timeout=TIMEOUT_FERRAMENTA)

    # ---------------------------------------------------------------- macOS
    def _hdiutil(self, arq: Path) -> Path:
        ponto = self._novo_dir("mnt")
        r = self._rodar(["hdiutil", "attach", "-readonly", "-nobrowse", "-noautoopen",
                         "-noverify", "-mountrandom", str(ponto), "-plist", str(arq)])
        if r.returncode != 0:
            msg = (r.stderr or b"").decode("utf-8", "replace").strip()
            if "license" in msg.lower() or "agreement" in msg.lower() or "SLA" in msg:
                raise ErroAnalise("a imagem tem contrato de licença e precisa ser aberta no "
                                  "Finder uma vez")
            raise ErroAnalise(f"hdiutil não abriu a imagem: {msg[:200] or r.returncode}")
        montados = []
        try:
            info = plistlib.loads(r.stdout)
            for ent in info.get("system-entities", []):
                mp = ent.get("mount-point")
                if mp:
                    montados.append(Path(mp))
        except Exception:
            pass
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
            cmd += [f"-ir!{p}" for p in _PADROES_7Z]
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
                self._rodar(["hdiutil", "detach", "-force", str(mp)])
            except Exception:
                pass
        self.montagens.clear()


# ======================================================================================
# Leitura dos pacotes (fichas)
# ======================================================================================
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


def _regras_do_script(texto: str, origem: str) -> list[dict]:
    """InstallationCheck/VolumeCheck (Perl). Só vira regra o `if (CheckVersion(...))` cujo
    bloco encerra com erro (EXIT_VALUE / exit); o resto fica como evidência."""
    regras = []
    for cond, corpo in _ifs(texto):
        if "CheckVersion" not in cond:
            continue
        sai_com_erro = bool(re.search(r"EXIT_VALUE\s*=|\bexit\s*\(\s*[1-9]|\bexit\s+[1-9]", corpo))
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

      * funções declaradas em <installation-check> / <volume-check> e as que elas chamam
        (needsCombo, alreadyInstalled etc. só decidem se o Software Update MOSTRA o item);
      * `if (...) { return false; }` simples (sem outro `if` dentro);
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
        fila += [c for c in re.findall(r"\b(\w+)\s*\(", funcoes[nome]) if c in funcoes]
    regras, ignoradas = [], 0
    for nome in sorted(vistas):
        for cond, corpo in _ifs(funcoes[nome]):
            if not _RE_RETURN_FALSE.search(corpo) or re.search(r"\bif\s*\(", corpo):
                continue
            if len(_partes(cond, "&&")) > 1 and len(_partes(cond, "||")) == 1:
                ignoradas += "ProductVersion" in cond
                continue
            for parte in _partes(cond, "||"):
                if len(_partes(_sem_parenteses(parte), "&&")) > 1:
                    ignoradas += "ProductVersion" in parte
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
             "mensagens": [], "readme": "", "subpacotes": []}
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
    for sp in subs:
        if sp.is_dir():
            sf = _ficha_bundle(sp, raiz)
            ficha["subpacotes"].append({k: sf[k] for k in ("nome", "identificador", "versao")})
            ficha["arquivos"].update(sf["arquivos"])
            ficha["regras"] += sf["regras"]
            ficha["recibos_citados"] += sf["recibos_citados"]
    ficha["recibos_citados"] = sorted(set(ficha["recibos_citados"]))
    return ficha


def _ficha_flat(produto: Path, raiz: Path) -> dict:
    ficha = {"nome": produto.name, "caminho": str(produto.relative_to(raiz)).replace("\\", "/"),
             "formato": "flat", "identificador": None, "versao": None, "data_build": None,
             "arquivos": {}, "regras": [], "recibos_citados": [], "mensagens": [],
             "readme": "", "subpacotes": []}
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
        raizes = abridor.abrir(arquivo)
        pacotes = achar_pacotes(raizes, abridor)
    finally:
        abridor.fechar()
    if not pacotes:
        raise ErroAnalise("nenhum pacote de instalação (.pkg/.mpkg) dentro do arquivo")
    ficha = {"pacotes": [{k: p[k] for k in ("nome", "formato", "identificador", "versao",
                                           "data_build", "subpacotes")} for p in pacotes],
             "arquivos": {}, "regras": [], "recibos_citados": [], "mensagens": [], "readme": ""}
    for p in pacotes:
        ficha["arquivos"].update(p["arquivos"])
        for r in p["regras"]:
            if r not in ficha["regras"]:
                ficha["regras"].append(r)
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
def cobertura(a: dict, b: dict) -> tuple[bool, int, int]:
    """(b cobre a?, arquivos de a, arquivos de a presentes em b com data >=)."""
    fa, fb = a.get("arquivos") or {}, b.get("arquivos") or {}
    if not fa:
        return False, 0, 0
    ok = 0
    for p, (mt, ck) in fa.items():
        outro = fb.get(p)
        if outro is None:
            continue
        mt_b, ck_b = outro
        if mt_b > mt or (mt_b == mt and (ck_b == ck or not ck or not ck_b)):
            ok += 1
    return ok == len(fa), len(fa), ok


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


def calcular_rota(entradas: list[dict], versao: str) -> list[dict]:
    """entradas: [{"item": item_do_catalogo, "ficha": ficha | None, "erro": str | None}].

    Preenche em cada entrada: "decisao", "motivo", "coberto_por", "ordem",
    "evidencias" e "concorda_catalogo". Função pura (sem arquivos), fácil de testar.

    Regras, na ordem:
      1. o Combo é avaliado contra o sistema BASE (ele leva base -> final);
      2. pacote que não instala no sistema final: vai antes do Combo se instala na base
         (e não está dentro do Combo), senão fica fora;
      3. pacote cujos arquivos estão TODOS em outro pacote da rota, com data igual ou
         mais nova, é pulado (aponta para quem fica);
      4. pacote que se recusa a instalar quando o recibo de outro existe é pulado em
         favor desse outro;
      5. pacote exigido (por recibo) por outro que fica na rota volta para a rota.
    """
    base, final = VERSAO_BASE[versao], VERSAO_FINAL[versao]
    ok = []
    for e in entradas:
        e.update({"decisao": None, "motivo": "", "coberto_por": None, "ordem": None,
                  "evidencias": [], "concorda_catalogo": None})
        if not e.get("ficha"):
            e["decisao"], e["motivo"] = NAO_ANALISADO, e.get("erro") or "não foi possível abrir"
            continue
        f = e["ficha"]
        e["combo"] = _eh_combo(e["item"])
        e["instala_base"], e["motivos_base"] = instala_em(f, base)
        e["instala_final"], e["motivos_final"] = instala_em(f, final)
        e["na_rota_final"] = e["instala_base"] if e["combo"] else e["instala_final"]
        e["nomes"] = _nomes_pacote(f)
        e["evidencias"].append(f"{len(f.get('arquivos') or {})} arquivo(s) no BOM")
        for r in f.get("regras", []):
            if r.get("tipo") == "sistema":
                e["evidencias"].append(r["texto"])
        proprio = (e["item"].get("nome_oficial") or "").lower()
        outros = [m for m in f.get("mencoes") or [] if m.lower() not in proprio]
        if outros:
            e["evidencias"].append("ReadMe cita: " + "; ".join(outros[:6]))
        if f.get("frases_substituicao"):
            e["evidencias"].append("ReadMe: " + " / ".join(f["frases_substituicao"][:2]))
        if f.get("recibos_citados"):
            e["evidencias"].append("recibos citados: " + ", ".join(f["recibos_citados"][:6]))
        ok.append(e)

    cobertores = [e for e in ok if e["na_rota_final"]]
    for e in ok:
        e["_cob"] = [o for o in cobertores if o is not e and cobertura(e["ficha"], o["ficha"])[0]]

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
            if alvo.get("combo"):
                e["decisao"] = PULAR_COMBO
                e["motivo"] = (f"já vem dentro do {nome(alvo)}: os {total} arquivo(s) dele estão lá, "
                               "em versão igual ou mais nova")
            else:
                e["decisao"] = PULAR_COBERTO
                e["motivo"] = (f"já vem dentro do {nome(alvo)}: os {total} arquivo(s) dele estão lá, "
                               "em versão igual ou mais nova")
            continue
        e["decisao"] = INSTALAR
        e["motivo"] = "nenhum outro pacote baixado traz tudo o que ele instala"

    # Regras de recibo (IFRequirementDicts / Distribution).
    por_nome = {}
    for o in ok:
        for n in o["nomes"]:
            por_nome.setdefault(n, o)
    fica = lambda o: o["decisao"] in (INSTALAR, ANTES_COMBO, SEM_ARQUIVOS)
    for e in ok:
        for r in e["ficha"].get("regras", []):
            if r.get("tipo") != "recibo":
                continue
            outro = por_nome.get(str(r.get("alvo", "")).lower())
            if not outro or outro is e:
                continue
            if r.get("existe") is False and fica(e) and fica(outro):
                e["decisao"], e["coberto_por"] = PULAR_COBERTO, outro["item"]["id"]
                e["motivo"] = f"ele mesmo não aceita ser instalado depois do {nome(outro)}"
    mudou = True
    while mudou:
        mudou = False
        for e in ok:
            if not fica(e):
                continue
            for r in e["ficha"].get("regras", []):
                if r.get("tipo") == "recibo" and r.get("existe") is True:
                    outro = por_nome.get(str(r.get("alvo", "")).lower())
                    if outro and outro is not e and not fica(outro):
                        outro["decisao"] = INSTALAR
                        outro["motivo"] = f"precisa estar instalado antes do {nome(e)}"
                        outro["coberto_por"] = None
                        mudou = True

    # Ordem: antes do Combo → Combo → demais pela data dos arquivos (mais antigos primeiro).
    def fase(e):
        if e["decisao"] == ANTES_COMBO:
            return 0
        return 1 if e.get("combo") else 2
    def grupo(e):  # rota principal primeiro, depois os opcionais
        return 0 if e["item"].get("categoria") in CATEGORIAS_ROTA else 1
    n = 0
    for e in sorted([x for x in ok if fica(x)],
                    key=lambda x: (fase(x), grupo(x), x["ficha"].get("data_pacote", 0),
                                   x["item"]["id"])):
        n += 1
        e["ordem"] = n
    for e in entradas:
        for k in ("_cob", "nomes"):
            e.pop(k, None)
        equivalentes = DECISAO_CATALOGO_EQUIVALENTE.get(e["decisao"])
        e["concorda_catalogo"] = None if equivalentes is None else (e["item"].get("decisao") in equivalentes)
    return entradas


# ======================================================================================
# Execução sobre a pasta de destino
# ======================================================================================
def _chave_cache(rel: str, st) -> str:
    return f"{rel}|{st.st_size}|{st.st_mtime_ns}"


def analisar_pasta(base: Path, itens: list[dict], versoes=None, progresso=lambda *a: None,
                   cancelar=lambda: False) -> dict:
    """Analisa os arquivos baixados de `itens` que estão em `base`. Devolve o resultado."""
    base = Path(base)
    versoes = set(versoes or VERSAO_FINAL)
    cache_path = base / NOME_CACHE
    cache = {}
    if cache_path.is_file():
        try:
            c = json.loads(cache_path.read_text(encoding="utf-8"))
            if c.get("versao") == VERSAO_CACHE:
                cache = c.get("fichas", {})
        except (OSError, ValueError):
            cache = {}
    presentes = []
    for it in itens:
        if it.get("os_codigo") not in versoes or not it.get("caminho_relativo"):
            continue
        p = base.joinpath(*it["caminho_relativo"].split("/"))
        if p.is_file():
            presentes.append((it, p))
    resultado = {"base": str(base), "gerado_em": time.strftime("%Y-%m-%d %H:%M"),
                 "plataforma": sys.platform, "versoes": {}, "nao_baixados": {}}
    entradas_por_versao: dict[str, list] = {v: [] for v in sorted(versoes, key=vtupla)}
    novo_cache = {}
    with tempfile.TemporaryDirectory(prefix="rota_limpa_") as tmp:
        for n, (it, p) in enumerate(presentes, 1):
            if cancelar():
                break
            progresso(n, len(presentes), it)
            st = p.stat()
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
            entradas_por_versao.setdefault(it["os_codigo"], []).append(entrada)
    try:
        guardar = {k: v for k, v in cache.items() if v.get("ficha")}
        guardar.update(novo_cache)
        cache_path.write_text(json.dumps({"versao": VERSAO_CACHE, "fichas": guardar}),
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
    return resultado


# ======================================================================================
# Relatórios
# ======================================================================================
def _linha_resumo(e: dict) -> dict:
    it = e["item"]
    return {
        "versao": it.get("os_nome"), "ordem": e.get("ordem") or "", "id": it["id"],
        "nome": it.get("nome_oficial"), "arquivo": it.get("caminho_relativo"),
        "categoria": it.get("categoria"), "decisao_calculada": e["decisao"],
        "motivo": e.get("motivo"), "coberto_por": e.get("coberto_por") or "",
        "decisao_catalogo": it.get("decisao"),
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
    caminho_csv.write_text("\ufeff" + buf.getvalue(), encoding="utf-8", newline="")
    # JSON (sem as listas completas de arquivos, para ficar leve)
    leve = {"base": resultado["base"], "gerado_em": resultado["gerado_em"],
            "plataforma": resultado["plataforma"], "nao_baixados": resultado["nao_baixados"],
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
    caminho_html = base / NOME_HTML
    caminho_html.write_text(_html(resultado), encoding="utf-8")
    return {"html": caminho_html, "csv": caminho_csv, "json": caminho_json}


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
        "olha os pacotes que você baixou e diz o que instalar, em que ordem, e o que pode pular. "
        "<b>Instale de cima para baixo</b>, depois de instalar o sistema base. Para decidir, o app "
        "abriu cada pacote (sem instalar nada): um pacote pode ser pulado quando <b>todos</b> os "
        "arquivos dele já vêm num pacote mais novo, ou quando ele não aceita ser instalado nessa "
        "versão do sistema. A coluna <i>Catálogo</i> mostra o que o projeto dizia antes; "
        "<span class='alerta'>diferente</span> marca onde os pacotes mostram outra coisa. Só "
        "entram os pacotes que estão nesta pasta.</div>",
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
                      f"pode pular {len(pular)}"
                      + (f", não consegui abrir {len(falhas)}" if falhas else "")
                      + (f", <span class='alerta'>{len(diverge)} diferente(s) do catálogo</span>"
                         if diverge else "")
                      + f". Ainda não baixados: {resultado['nao_baixados'].get(v, 0)}.</p>")
        for titulo, grupo in (("Instale nesta ordem — sistema, segurança e Java",
                               [e for e in rota if e["item"].get("categoria") in CATEGORIAS_ROTA]),
                              ("Opcionais — só se você usa esses programas ou aparelhos",
                               [e for e in rota if e["item"].get("categoria") not in CATEGORIAS_ROTA])):
            if not grupo:
                continue
            partes.append(f"<h3>{esc(titulo)}</h3><table><tr><th>#</th><th>Pacote</th>"
                          "<th>Arquivo</th><th>Por quê</th><th>Catálogo</th></tr>")
            for e in grupo:
                it = e["item"]
                cat = esc(it.get("decisao") or "")
                if e.get("concorda_catalogo") is False:
                    cat = f"<span class='alerta'>{cat} — diferente</span>"
                partes.append(f"<tr><td>{e['ordem']}</td><td class='ok'><b>{esc(it.get('nome_oficial') or it['id'])}</b>"
                              f"<br><small>{esc(e['decisao'])}</small></td>"
                              f"<td><code>{esc(it.get('arquivo_destino') or '')}</code></td>"
                              f"<td>{esc(e['motivo'])}<br><small>{esc(' · '.join(e['evidencias']))}</small></td>"
                              f"<td>{cat}</td></tr>")
            partes.append("</table>")
        if pular:
            partes.append("<h3>Pode pular</h3><table><tr><th>Pacote</th><th>Arquivo</th>"
                          "<th>Motivo</th><th>Catálogo</th></tr>")
            for e in sorted(pular, key=lambda x: x["item"]["id"]):
                it = e["item"]
                cat = esc(it.get("decisao") or "")
                if e.get("concorda_catalogo") is False:
                    cat = f"<span class='alerta'>{cat} — diferente</span>"
                partes.append(f"<tr><td class='pular'><b>{esc(it.get('nome_oficial') or it['id'])}</b>"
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
        linhas.append(f"== {nome}: instalar {len(rota)}, pode pular {len(pular)}"
                      + (f", não consegui abrir {len(falhas)}" if falhas else "")
                      + (f", {div} diferente(s) do catálogo" if div else ""))
        for e in rota:
            linhas.append(f"   {e['ordem']:>3}. {e['item'].get('nome_oficial')}  [{e['decisao']}]")
        for e in pular:
            linhas.append(f"   pode pular: {e['item'].get('nome_oficial')} — {e['motivo']}")
        for e in falhas:
            linhas.append(f"   não consegui abrir: {e['item'].get('nome_oficial')} — {e['motivo']}")
    return "\n".join(linhas)
