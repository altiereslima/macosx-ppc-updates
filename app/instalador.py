"""Gera o INSTALAR_<versão>.command: o instalador que roda no PRÓPRIO Mac antigo.

O app (Python 3, com janela) roda no Mac novo, que baixa os arquivos por HTTPS. A instalação
acontece no Mac PowerPC, onde não há Python 3 nem Tk. Por isso o "Instalar Tudo" é um script
de /bin/sh puro, gravado junto do passo a passo, que usa só o que o próprio Mac OS X traz:
`installer`, `hdiutil`, `tar`, `sudo` e `shutdown`.

O que o script faz:
  * confere a versão do sistema (sw_vers ou SystemVersion.plist) e recusa outra versão;
  * pede a senha de administrador uma vez só (roda inteiro com `sudo`);
  * instala na ordem calculada pelo "Ver o Que Instalar" (rota_limpa.calcular_rota), que já
    põe na frente quem traz a versão mais antiga de cada arquivo;
  * Combo: instala o que precisa vir antes dele e o Combo, e pede para reiniciar; depois do
    reinício, rodar o script de novo continua daí (ele anota o que já foi feito);
  * todo o resto vai em sequência, sem reiniciar no meio; reinicia uma vez no fim;
  * para no primeiro erro de um item essencial; erro num opcional só é registrado;
  * firmware nunca é instalado pelo script (sempre à mão, seguindo as instruções da Apple);
  * grava o registro em /Library/Logs/MacOSXUpdatesInstaller.log (abre no Console).

O comando `installer` só existe a partir do Mac OS X 10.2 (página de manual do installer,
seção HISTORY). No 10.0 e no 10.1 o script entra no modo guiado: abre cada pacote na ordem
no Instalador da Apple e espera o usuário terminar.

O texto do script é ASCII (sem acentos): o Terminal do 10.0–10.3 nem sempre usa UTF-8.
Os caminhos dos arquivos ficam exatamente como estão na pasta.
"""
from __future__ import annotations

import os
import re
import time
import unicodedata
from pathlib import Path

import rota_limpa as rl

PREFIXO = "INSTALAR_"
SUFIXO = ".command"
MODO_GUIADO = {"10.0", "10.1"}          # sem /usr/sbin/installer
EXT_MANUAL = (".bin", ".smi", ".hqx", ".sit", ".sea", ".img")  # imagens antigas (MacBinary etc.)


def nome_script(versao: str, nome_so: str) -> str:
    """INSTALAR_10.3_Panther.command"""
    resto = nome_so.split(" ", 1)[1] if " " in nome_so else ""
    return f"{PREFIXO}{versao}{'_' + _ascii(resto).replace(' ', '_') if resto else ''}{SUFIXO}"


def _ascii(texto: str) -> str:
    texto = (texto or "").replace("—", "-").replace("–", "-").replace("’", "'").replace("…", "...")
    texto = texto.replace("→", "->")
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.encode("ascii", "replace").decode("ascii").replace("\n", " ")


def _q(texto: str) -> str:
    """Aspas simples do sh."""
    return "'" + texto.replace("'", "'\\''") + "'"


def eh_firmware(item: dict) -> bool:
    texto = f"{item.get('id', '')} {item.get('nome_oficial', '')}".lower()
    return "-fw-" in texto or "firmware" in texto


def registro_da_apple(ficha: dict | None) -> tuple[str, str, str]:
    """(recibo, versão, data) para saber se o pacote já está no Mac, mesmo instalado por outro meio.

    O Instalador da Apple deixa em /Library/Receipts uma cópia do pacote sem os arquivos. O nome
    só não basta: Helium.pkg serve a três updates, por isso vale também a versão. A data só entra
    quando nem o nome nem a versão distinguem (vários pacotes se dizem "1.0")."""
    pacotes = (ficha or {}).get("pacotes") or []
    if len(pacotes) == 1 and pacotes[0].get("formato") == "flat" \
            and str(pacotes[0].get("identificador")).startswith("com.apple."):
        return pacotes[0]["identificador"], "", ""  # 10.5: pergunta-se ao pkgutil, pelo nome
    if len(pacotes) != 1 or not str(pacotes[0].get("nome")).endswith((".pkg", ".mpkg")):
        return "", "", ""
    versao = re.match(r"[\d.]*", str(pacotes[0].get("versao") or "")).group(0).strip(".")
    data = re.sub(r"\D", "", str(pacotes[0].get("data_build") or ""))[:14]
    if re.search(r"\d", pacotes[0]["nome"]) or versao not in ("1", "1.0", "1.0.0"):
        data = ""
    if not versao and not re.search(r"\d", pacotes[0]["nome"]):
        return "", "", ""  # nome genérico e nenhuma versão para comparar
    return pacotes[0]["nome"], versao, data


def programa_itunes(ficha: dict | None) -> tuple[str, str, str, str]:
    """O iTunes diz a própria versão, e o DVD do iLife põe um antigo por cima: vale a do disco."""
    pacotes = (ficha or {}).get("pacotes") or []
    versao = str(pacotes[0].get("versao") or "") if len(pacotes) == 1 else ""
    if re.fullmatch(r"\d+(\.\d+)+", versao) and pacotes[0].get("nome") == "iTunes.mpkg":
        return ("/Applications/iTunes.app", "", versao, "0")
    return ("", "", "", "")


def atropela(e: dict, depois: list[dict]) -> str:
    """Os ids da rota que vêm depois de `e` e trazem versão mais nova de algum arquivo dele. Se um
    deles já estava no Mac quando `e` entrou, ele precisa ir de novo: senão fica o arquivo antigo."""
    meus = (e.get("ficha") or {}).get("arquivos") or {}
    return " ".join(o["item"]["id"] for o in depois if not eh_firmware(o["item"]) and not o.get("combo")
                    and any(p in meus and dados[0] > meus[p][0] and dados[1] != meus[p][1]
                            for p, dados in ((o.get("ficha") or {}).get("arquivos") or {}).items()))


def passos_da_versao(entradas: list[dict], versao: str | None = None) -> list[dict]:
    """Os pacotes que a rota manda instalar, na ordem dela, com a fase de cada um.

    Firmware é sempre à mão. Imagem antiga (.bin, .smi...) só é à mão no modo silencioso: o
    `hdiutil` não as abre, mas no modo guiado (10.0/10.1) o Finder abre."""
    passos = []
    guiado = versao in MODO_GUIADO
    rota = sorted((e for e in entradas if e.get("ordem")), key=lambda e: e["ordem"])
    for n, e in enumerate(rota):
        it = e["item"]
        rel = it.get("caminho_relativo") or ""
        if e["decisao"] == rl.ANTES_COMBO:
            fase = "antes"
        elif e.get("combo"):
            fase = "combo"
        else:
            fase = "depois"
        manual = eh_firmware(it) or (not guiado and rel.lower().endswith(EXT_MANUAL))
        passos.append({
            "fase": "manual" if manual and fase == "depois" else fase,
            "essencial": fase in ("antes", "combo") or rl.na_rota_principal(e),
            "id": it["id"], "nome": it.get("nome_oficial") or Path(rel).name, "arquivo": rel,
            "firmware": eh_firmware(it), "programa": programa_itunes(e.get("ficha")),
            "registro": registro_da_apple(e.get("ficha")) if fase != "combo" else ("", "", ""),
            "depois_dele": atropela(e, rota[n + 1:]) if fase == "depois" and not eh_firmware(it) else "",
        })
    return passos


# --------------------------------------------------------------------------------------
# O script. Só sh do Bourne: nada de `local`, `[[`, arrays, `$(( ))` ou `echo -e`, para valer
# no sh do 10.0 ao 10.5. Variáveis das funções têm prefixo próprio (são globais).
_CABECALHO = """#!/bin/sh
# {nome_arquivo}
# Gerado pelo Baixador de Updates do Mac OS X PowerPC em {gerado_em}.
# Instala os updates do Mac OS X {nome_so} que estao nesta pasta, na ordem certa.
#
# COMO USAR, NO MAC ANTIGO:
#   1. Deixe este arquivo na mesma pasta dos instaladores (pode ser a pasta inteira copiada
#      do outro Mac, ou tudo baixado para a mesma pasta pelo Compartilhar na Rede).
#   2. De dois cliques neste arquivo. Se o Mac nao deixar abrir, abra o Terminal
#      (Aplicativos > Utilitarios), digite  sh  e um espaco, arraste este arquivo para a
#      janela do Terminal e aperte Enter.
#   3. Digite a senha de administrador quando ele pedir (uma vez so).
#
# Para so ver o que ele faria, sem instalar nada:  sh {nome_arquivo} --simular
# Registro: /Library/Logs/MacOSXUpdatesInstaller.log (abre no Console).

VERSAO_ALVO={versao}
NOME_SISTEMA={nome_sistema}
VERSAO_BASE={base}
VERSAO_FINAL={final}
MODO={modo}
LISTA_PRONTA={pronta}
"""

_MOTOR = r"""
SIMULAR=0; LISTA=0; AUTO=0; COM_OPC=0; PASTA_OUTRA=''; ESCOLHIDOS=''
for o_arg in "$@"; do
  case "$o_arg" in
    --simular) SIMULAR=1 ;;
    --lista) LISTA=1 ;;            # lista para o Assistente (janela): uma linha por item
    --automatico) AUTO=1 ;;        # sem perguntas, com marcas @@ para o Assistente
    --com-opcionais) COM_OPC=1 ;;  # no --automatico, instala tambem os opcionais
    --escolhidos=*) ESCOLHIDOS=`echo "$o_arg" | sed 's/^--escolhidos=//'` ;;  # so estes: id,id,id
    --pasta=*) PASTA_OUTRA=`echo "$o_arg" | sed 's/^--pasta=//'` ;;  # onde estao os updates
  esac
done

SCRIPT="$0"
case "$SCRIPT" in /*) ;; *) SCRIPT="`pwd`/$SCRIPT" ;; esac
PASTA=`dirname "$SCRIPT"`
if [ -n "$PASTA_OUTRA" ]; then PASTA="$PASTA_OUTRA"; fi
cd "$PASTA" || exit 1
PASTA=`pwd`

if [ $SIMULAR = 1 ]; then
  DIR_LOG="${TMPDIR:-/tmp}"
elif [ "$MODO" = guiado ]; then
  DIR_LOG="$HOME/Library/Logs"
  mkdir -p "$DIR_LOG" 2>/dev/null
else
  DIR_LOG=/Library/Logs
fi
LOG="$DIR_LOG/MacOSXUpdatesInstaller.log"
ESTADO="$DIR_LOG/MacOSXUpdatesInstaller-$VERSAO_ALVO.feitos"
if [ -n "$ARQUIVO_ESTADO" ] && { [ $SIMULAR = 1 ] || [ -n "$TESTE_INSTALLER" ]; }; then
  ESTADO="$ARQUIVO_ESTADO"; LOG="$ARQUIVO_ESTADO.log"
fi
TRAB="/tmp/mac_updater_work.$$"
VOLUME=''
# Para os testes automaticos: um "installer" de mentira no lugar do verdadeiro.
INSTALLER=/usr/sbin/installer
if [ -n "$TESTE_INSTALLER" ]; then INSTALLER="$TESTE_INSTALLER"; fi
RECIBOS=/Library/Receipts
if [ -n "$TESTE_RECIBOS" ] && [ -n "$TESTE_INSTALLER" ]; then RECIBOS="$TESTE_RECIBOS"; fi
RAIZ=''
if [ -n "$TESTE_RAIZ" ] && [ -n "$TESTE_INSTALLER" ]; then RAIZ="$TESTE_RAIZ"; fi

diga() {
  echo "$*"
  echo "`date '+%Y-%m-%d %H:%M:%S'` $*" >> "$LOG" 2>/dev/null
}

# pergunta "texto" resposta_no_automatico(s/n)
pergunta() {
  printf '%s ' "$1"
  if [ $AUTO = 1 ]; then
    echo "$2"
    p_resp="$2"
  else
    read p_resp
  fi
  case "$p_resp" in s|S|sim|Sim|SIM|y|Y|yes) return 0 ;; esac
  return 1
}

# Marcas para o Assistente (so no --automatico): @@ITEM n total nome, @@OK id, @@FALHOU id,
# @@FIM codigo mensagem. Codigos: 0 concluido, 1 erro, 2 nada a fazer, 3 Combo instalado
# (reiniciar e abrir de novo), 4 falta o Combo, 5 nao consegui baixar, 6 sem espaco. Ao baixar:
# @@BAIXANDO n total nome e @@PROGRESSO bytes total.
marca() {
  if [ $AUTO = 1 ]; then
    m_tipo=$1; shift
    printf '@@%s' "$m_tipo"
    for m_x in "$@"; do printf '\t%s' "$m_x"; done
    printf '\n'
  fi
}

terminar() {
  marca FIM "$1" "$2"
  exit "$1"
}

versao_sistema() {
  if [ -n "$VERSAO_DE_TESTE" ] && { [ $SIMULAR = 1 ] || [ -n "$TESTE_INSTALLER" ]; }; then
    echo "$VERSAO_DE_TESTE"; return
  fi
  v_v=`sw_vers -productVersion 2>/dev/null`
  if [ -z "$v_v" ]; then
    v_v=`sed -n '/<key>ProductVersion<\/key>/{n;s/.*<string>\(.*\)<\/string>.*/\1/p;}' /System/Library/CoreServices/SystemVersion.plist 2>/dev/null`
  fi
  echo "$v_v"
}

# O texto da chave $1 no arquivo de propriedades $2.
valor_do_plist() {
  sed -n "/<key>$1<\\/key>/{n;s/.*<[a-z]*>\\(.*\\)<\\/[a-z]*>.*/\\1/p;}" "$2" 2>/dev/null
}

# A versao do programa em $1 (vazio se nao da para saber). O GarageBand 1 escreve
# "GarageBand 1.1.0 (26)": vale so o numero.
versao_do_programa() {
  p_v=`valor_do_plist CFBundleShortVersionString "$1/Contents/Info.plist"`
  if [ -z "$p_v" ]; then
    p_v=`defaults read "$1/Contents/Info" CFBundleShortVersionString 2>/dev/null`
  fi
  if [ -z "$p_v" ]; then
    p_v=`valor_do_plist CFBundleVersion "$1/Contents/Info.plist"`
  fi
  echo "$p_v" | sed -e 's/^[^0-9]*//' -e 's/[^0-9.].*$//'
}

# A versao $1 e igual ou mais nova que a $2?
versao_serve() {
  echo "$1 $2" | awk '{ split($1, a, "."); split($2, b, ".")
    for (i = 1; i <= 4; i++) { if (a[i] + 0 > b[i] + 0) exit 0; if (a[i] + 0 < b[i] + 0) exit 1 }
    exit 0 }'
}

# O programa que este update atualiza esta neste Mac? Na mesma familia: o update do iPhoto 7 nao
# serve no 6, e o iPhoto 6.0.6 pede ao menos o 6.0.5 (familia "6.0.5"). Varios caminhos separados
# por | : basta um. (O proprio instalador do iTunes traz o programa inteiro: s_exige=0.)
programa_serve() {
  if [ -z "$s_prog" ] || [ "$s_exige" != 1 ]; then return 0; fi
  p_resto="$s_prog"
  while [ -n "$p_resto" ]; do
    p_um=${p_resto%%|*}
    case "$p_resto" in *"|"*) p_resto=${p_resto#*|} ;; *) p_resto='' ;; esac
    if [ ! -d "$RAIZ$p_um" ]; then continue; fi
    if [ -z "$s_familia" ]; then return 0; fi
    p_f=`versao_do_programa "$RAIZ$p_um"`
    if [ -z "$p_f" ]; then return 0; fi
    if [ "${p_f%%.*}" = "${s_familia%%.*}" ] && versao_serve "$p_f" "$s_familia"; then return 0; fi
  done
  return 1
}

# O registro que o Instalador da Apple deixou ($1) e deste pacote ou de um mais novo?
# Mesma versao com data mais antiga (varios pacotes se dizem "1.0") nao serve.
registro_serve() {
  case "$1" in
    com.apple.*)  # pacote do 10.5 em arquivo unico: o registro fica no banco do pkgutil
      if [ -n "$TESTE_RECIBOS" ] && [ -n "$TESTE_INSTALLER" ]; then test -f "$RECIBOS/$1"; return $?; fi
      /usr/sbin/pkgutil --pkg-info "$1" > /dev/null 2>&1; return $? ;;
  esac
  if [ -z "$1" ] || [ ! -d "$RECIBOS/$1" ]; then return 1; fi
  if [ -z "$2" ]; then return 0; fi
  r_v=`versao_do_programa "$RECIBOS/$1"`
  if [ -z "$r_v" ]; then
    # Registro sem versao legivel: o nome so basta quando traz numeros (SecUpd2004-09-07Jag.pkg).
    case "$1" in *[0-9]*) return 0 ;; esac
    return 1
  fi
  versao_serve "$r_v" "$2" || return 1
  if versao_serve "$2" "$r_v" && [ -n "$3" ]; then
    r_d=`valor_do_plist IFPkgBuildDate "$RECIBOS/$1/Contents/Info.plist" | sed 's/[^0-9]//g' | cut -c1-14`
    if [ -n "$r_d" ]; then versao_serve "$r_d" "$3"; return $?; fi
  fi
  return 0
}

ja_feito() {
  # Com programa conhecido, quem manda e a versao que esta no disco: o DVD do iLife, por
  # exemplo, poe um iTunes antigo por cima do novo.
  if [ -n "$s_final" ]; then
    f_v=`versao_do_programa "$RAIZ$s_prog"`
    if [ -n "$f_v" ]; then versao_serve "$f_v" "$s_final"; return $?; fi
    if [ ! -d "$RAIZ$s_prog" ]; then return 1; fi
  fi
  # O recibo que o Instalador da Apple deixa tambem vale (update feito antes, por outro meio).
  if registro_serve "$s_rec" "$s_rver" "$s_rdata"; then return 0; fi
  grep -x "$1" "$ESTADO" > /dev/null 2>&1
}

# Os que o pacote recusou: a janela mostra isso, em vez de oferecer de novo como se nada fosse.
falhou_antes() {
  grep -x "$1" "$ESTADO.falhas" > /dev/null 2>&1
}

marcar_falha() {
  falhou_antes "$1" || echo "$1" >> "$ESTADO.falhas" 2>/dev/null
}

marcar_feito() {
  echo "$1" >> "$ESTADO" 2>/dev/null
}

soma() {
  expr "$1" + 1
}

limpar() {
  if [ -n "$VOLUME" ]; then
    hdiutil detach "$VOLUME" > /dev/null 2>&1 || hdiutil detach "$VOLUME" -force > /dev/null 2>&1
    VOLUME=''
  fi
  rm -rf "$TRAB" 2>/dev/null
}
limpar_tudo() {
  limpar
  if [ -n "$INDICE" ]; then rm -rf "$TRAB.idx" 2>/dev/null; fi
}
INDICE=''
trap limpar_tudo 0
trap 'limpar_tudo; exit 1' 1 2 15

# ---- Lista pronta (LISTA_PRONTA=1): a lista vem com o Assistente e a pasta e a que a pessoa
# escolheu, com os arquivos em qualquer lugar dela. Opcional que nao esta na pasta nao aparece;
# o que o catalogo manda sempre instalar (Combo e seguranca), se faltar, e baixado; o opcional que
# da para baixar e oferecido, e so vem se a pessoa marcar.
# ACHADOS guarda os ids que estao na pasta; JA_ESTAVAM, os que ja estavam instalados no comeco.
ACHADOS=' '; JA_ESTAVAM=' '; REFAZER=' '

tamanho_de() {
  ls -ln "$1" 2>/dev/null | awk 'NR == 1 { print $5 }'
}

fazer_indice() {
  mkdir "$TRAB.idx" || exit 1
  INDICE="$TRAB.idx/arquivos"
  find "$PASTA/" -maxdepth 5 \( -name '*.pkg' -o -name '*.mpkg' \) -prune -print -o \( -name '*.tar' -o -name '*.dmg' \) -print 2>/dev/null > "$INDICE"
}

# O arquivo do passo atual: com o nome da lista ou o nome original da Apple, inteiro (mesmo
# tamanho) ou ja aberto pelo Mac (X.tar -> X.pkg.tar, 10240 bytes menor, ou X.pkg).
achar_no_indice() {
  n_a=${s_arq##*/}; n_b=${s_url##*/}
  n_c=${n_a%.tar}; n_d=${n_b%.tar}
  awk -F/ -v l="$n_a/$n_b/$n_c.pkg.tar/$n_d.pkg.tar/$n_c.mpkg.tar/$n_d.mpkg.tar/$n_c.dmg/$n_d.dmg/$n_c.pkg/$n_d.pkg/$n_c.mpkg/$n_d.mpkg" '
    BEGIN { n = split(l, v, "/") }
    { for (i = 1; i <= n; i++) if (v[i] != "" && $NF == v[i]) { print; break } }' "$INDICE" > "$INDICE.1"
  while read n_x; do
    case "$n_x" in
      */.pkg|*/.mpkg|*/.dmg|*/.tar) continue ;;
      *.pkg.tar|*.mpkg.tar) n_t=`expr "$s_tam" - 10240` ;;
      */"$n_a"|*/"$n_b") n_t=$s_tam ;;
      */"$n_c.dmg"|*/"$n_d.dmg") if [ $s_ess$s_baixa != 11 ]; then continue; fi; n_t='' ;;
      *) n_t='' ;;
    esac
    if [ -z "$s_tam" ] || [ -z "$n_t" ] || [ "`tamanho_de "$n_x"`" = "$n_t" ]; then
      echo "$n_x"; return 0
    fi
  done < "$INDICE.1"
  return 1
}

esta_na_pasta() {
  case "$ACHADOS" in *" $1 "*) return 0 ;; esac
  return 1
}

ja_estava() {
  case "$JA_ESTAVAM" in *" $1 "*) return 0 ;; esac
  return 1
}

# Este ja estava instalado, mas um que entrou agora trouxe arquivos mais antigos por cima?
precisa_refazer() {
  case "$REFAZER" in *" $1 "*) return 0 ;; esac
  return 1
}

# Falta e da para baixar? (no sistema final o Combo nao faz mais falta)
vai_baixar() {
  if [ $LISTA_PRONTA != 1 ] || [ $s_baixa != 1 ]; then return 1; fi
  if [ "$s_fase" = manual ] || esta_na_pasta "$s_id" || ja_feito "$s_id"; then return 1; fi
  if [ "$s_fase" != depois ] && [ "$ATUAL" = "$VERSAO_FINAL" ]; then return 1; fi
  return 0
}

megas() {
  expr \( "${1:-0}" + 500000 \) / 1000000
}

sha1_de() {
  if [ -x /usr/bin/openssl ]; then
    /usr/bin/openssl sha1 "$1" | sed 's/^.*= *//'
  else
    shasum "$1" 2>/dev/null | awk '{ print $1 }'
  fi
}

# Quantos MB livres ha no disco da pasta (vazio se nao da para saber).
megas_livres() {
  df -k "$PASTA" 2>/dev/null | tail -1 | awk '{
    for (i = NF; i > 1; i--) if ($i ~ /^[0-9]+%$/) { printf "%d\n", $(i - 1) / 1000; exit } }'
}

# O endereco do passo atual, na tentativa $1. O archive.org as vezes manda para um servidor que so
# fala o https de hoje: pergunta a ele quais guardam o arquivo (d1 e d2) e vai direto num deles.
endereco() {
  case "$s_url" in
    http://archive.org/download/*)
      e_resto=${s_url#http://archive.org/download/}
      e_item=${e_resto%%/*}
      e_pasta=`resposta_do_archive "$e_item/dir"`
      if [ "$1" = 2 ]; then e_no=`resposta_do_archive "$e_item/d2"`; else e_no=`resposta_do_archive "$e_item/d1"`; fi
      if [ -n "$e_pasta" ] && [ -n "$e_no" ]; then
        echo "http://$e_no$e_pasta/${e_resto#*/}"; return
      fi ;;
  esac
  echo "$s_url"
}

resposta_do_archive() {
  curl -f -s "http://archive.org/metadata/$1" 2>> "$LOG" | sed -e 's/\\//g' -e 's/.*"result" *: *"//' -e 's/".*//' | head -1
}

# Baixa o arquivo do passo atual para a pasta escolhida. A conexao do Mac antigo nao garante quem
# esta do outro lado, por isso so vale se o tamanho e o SHA-1 forem os da lista.
baixar_um() {
  b_opc=''
  case "$s_url" in
    https:*)
      # O servidor de downloads da Apple ainda fala a criptografia do 10.2, mas o Mac antigo nao
      # conhece os certificados de hoje: -k nao os confere. Quem garante o arquivo e o SHA-1.
      if curl --help 2>&1 | grep insecure > /dev/null; then b_opc=-k; fi ;;
  esac
  b_dest="$PASTA/${s_arq##*/}"
  b_parte="$b_dest.baixando"
  marca BAIXANDO "$BAIXAR_N" "$BAIXAR_TOTAL" "$s_nome"
  diga "Baixando $BAIXAR_N de $BAIXAR_TOTAL: $s_nome (`megas "$s_tam"` MB)"
  if touch "$b_parte" 2>/dev/null; then :; else
    diga "   Nao consigo gravar na pasta $PASTA. Escolha uma pasta do disco deste Mac."
    return 1
  fi
  for b_vez in 1 2 3; do
    b_tem=`tamanho_de "$b_parte"`
    if [ "${b_tem:-0}" -gt "$s_tam" ]; then rm -f "$b_parte"; b_tem=0; fi
    if [ "${b_tem:-0}" -lt "$s_tam" ]; then
      b_url=`endereco $b_vez`
      curl $b_opc -f -s -S -L -C "${b_tem:-0}" -o "$b_parte" "$b_url" 2>> "$LOG" &
      b_pid=$!
      while kill -0 $b_pid 2>/dev/null; do
        sleep 2
        b_tem=`tamanho_de "$b_parte"`
        marca PROGRESSO "${b_tem:-0}" "$s_tam"
        if [ $AUTO != 1 ]; then printf '\r   %s de %s MB ' "`megas "$b_tem"`" "`megas "$s_tam"`"; fi
      done
      wait $b_pid
      if [ $AUTO != 1 ]; then echo ""; fi
    fi
    if [ "`tamanho_de "$b_parte"`" = "$s_tam" ]; then
      if [ "`sha1_de "$b_parte"`" = "$s_sha" ]; then
        mv "$b_parte" "$b_dest" || return 1
        b_dono=`ls -ldn "$PASTA" | awk '{ print $3 }'`
        chown "$b_dono" "$b_dest" 2>/dev/null
        echo "$b_dest" >> "$INDICE"
        ACHADOS="$ACHADOS$s_id "
        diga "   Baixado e conferido (SHA-1 certo)."
        return 0
      fi
      diga "   O arquivo veio diferente do original da Apple. Apaguei e vou baixar de novo."
      rm -f "$b_parte"
    fi
  done
  diga "   Nao consegui baixar. Confira se este Mac esta na internet e tente de novo: ele"
  diga "   continua de onde parou."
  return 1
}

# Acha o arquivo: no caminho original, ou pelo nome em qualquer subpasta (copias "achatadas"),
# ou ja aberto pelo Mac (X.tar -> X.pkg.tar, X.pkg ou X.mpkg).
achar_arquivo() {
  if [ $LISTA_PRONTA = 1 ]; then achar_no_indice; return $?; fi
  if [ -e "$PASTA/$1" ]; then echo "$PASTA/$1"; return 0; fi
  a_b=`basename "$1"`
  a_s=`echo "$a_b" | sed 's/\.tar$//'`
  for a_n in "$a_b" "$a_s.pkg.tar" "$a_s.pkg" "$a_s.mpkg"; do
    for a_c in "$PASTA/$a_n" "$PASTA"/*/"$a_n" "$PASTA"/*/*/"$a_n" "$PASTA"/*/*/*/"$a_n"; do
      if [ -e "$a_c" ]; then echo "$a_c"; return 0; fi
    done
  done
  return 1
}

# O pacote principal de um volume ou pasta: .mpkg antes de .pkg, no topo ou numa subpasta.
achar_pacote() {
  for k_c in "$1"/*.mpkg "$1"/*.pkg "$1"/*/*.mpkg "$1"/*/*.pkg; do
    if [ -e "$k_c" ]; then echo "$k_c"; return 0; fi
  done
  return 1
}

# Monta o .dmg. Nao redireciona a saida: se a imagem tiver contrato de licenca, ele aparece
# aqui e quem aceita (Y) e voce. O volume novo e o que aparece em /Volumes depois do attach.
montar() {
  VOLUME=''
  mkdir -p "$TRAB"
  ls -1 /Volumes > "$TRAB/antes" 2>/dev/null
  if hdiutil help 2>&1 | grep -- -nobrowse > /dev/null; then m_opc=-nobrowse; else m_opc=''; fi
  if [ $AUTO = 1 ]; then
    # O usuario ja aceitou os contratos na janela do Assistente; aqui so os confirma.
    yes | hdiutil attach "$1" $m_opc >> "$LOG" 2>&1 || return 1
  else
    hdiutil attach "$1" $m_opc || return 1
  fi
  ls -1 /Volumes > "$TRAB/depois" 2>/dev/null
  comm -13 "$TRAB/antes" "$TRAB/depois" > "$TRAB/novos"
  while read m_v; do
    if [ -z "$VOLUME" ]; then VOLUME="/Volumes/$m_v"; fi
    if achar_pacote "/Volumes/$m_v" > /dev/null; then VOLUME="/Volumes/$m_v"; fi
  done < "$TRAB/novos"
  if [ -z "$VOLUME" ]; then
    diga "   A imagem ja estava aberta. Ejete-a no Finder e rode este arquivo de novo."
    return 1
  fi
  return 0
}

# Abre o arquivo e deixa em PACOTE o .pkg/.mpkg a instalar.
preparar() {
  PACOTE=''
  case "$1" in
    *.dmg)
      montar "$1" || return 1
      PACOTE=`achar_pacote "$VOLUME"` ;;
    *.tar|*.tgz|*.tar.gz)
      rm -rf "$TRAB/tar"
      mkdir -p "$TRAB/tar"
      case "$1" in
        *.tar) (cd "$TRAB/tar" && tar -xf "$1") || return 1 ;;
        *) (cd "$TRAB/tar" && tar -xzf "$1") || return 1 ;;
      esac
      PACOTE=`achar_pacote "$TRAB/tar"`
      if [ -z "$PACOTE" ]; then
        for t_t in "$TRAB/tar"/*.tar "$TRAB/tar"/*/*.tar; do
          if [ -e "$t_t" ]; then (cd "`dirname "$t_t"`" && tar -xf "$t_t") || return 1; fi
        done
        PACOTE=`achar_pacote "$TRAB/tar"`
      fi ;;
    *.pkg|*.mpkg)
      PACOTE="$1" ;;
  esac
  if [ -z "$PACOTE" ]; then
    diga "   Nao achei o pacote de instalacao dentro de `basename "$1"`."
    return 1
  fi
  return 0
}

# Instala um item. Devolve 0 se instalou, 1 se falhou.
instalar() {
  i_arq=`achar_arquivo "$3"`
  if [ -z "$i_arq" ] && [ $SIMULAR = 1 ] && vai_baixar; then
    diga "   (simulado) baixaria e instalaria: $s_url"
    return 0
  fi
  if [ -z "$i_arq" ]; then
    diga "   Arquivo nao encontrado nesta pasta: $3"
    return 1
  fi
  if [ $SIMULAR = 1 ]; then
    diga "   (simulado) abriria `basename "$i_arq"` e rodaria: installer -pkg <pacote> -target /"
    return 0
  fi
  preparar "$i_arq" || { limpar; return 1; }
  diga "   Pacote: `basename "$PACOTE"` (pode levar alguns minutos)"
  echo "----- $2: installer -pkg $PACOTE -target /" >> "$LOG"
  "$INSTALLER" -pkg "$PACOTE" -target / >> "$LOG" 2>&1
  i_ok=$?
  limpar
  return $i_ok
}

# Modo guiado (10.0 e 10.1): abre o arquivo no Finder/Instalador e espera.
abrir_guiado() {
  g_arq=`achar_arquivo "$3"`
  if [ -z "$g_arq" ]; then
    diga "   Arquivo nao encontrado nesta pasta: $3"
    return 1
  fi
  if [ $SIMULAR = 1 ]; then
    diga "   (simulado) abriria `basename "$g_arq"`"
  else
    open "$g_arq"
  fi
  echo "   Abri `basename "$g_arq"`. Se abrir uma janela com o pacote, de dois cliques nele."
  echo "   Siga o Instalador ate o fim. Se ele obrigar a reiniciar, reinicie e abra este"
  echo "   arquivo de novo; no pacote que voce ja instalou, aperte so Enter para pular."
  pergunta "   Terminou? Digite s e Enter (ou so Enter para pular este):" n
}

# Com --escolhidos (as caixas marcadas no Assistente), so entra o que esta nela.
foi_escolhido() {
  if [ -z "$ESCOLHIDOS" ]; then return 0; fi
  case ",$ESCOLHIDOS," in *",$1,"*) return 0 ;; esac
  return 1
}

# A lista e percorrida varias vezes; ACAO diz o que fazer com cada passo.
N_ANTES=0; N_COMBO=0; N_ESS=0; N_OPC=0; N_MANUAL=0; N_PEND=0
FEITOS=0; FALHAS=0; PULADOS=0; ATUAL_N=0; TOTAL_N=0; QUER_OPC=0; PAROU=0; PAROU_EM=''
passo() {
  s_fase=$1; s_ess=$2; s_id=$3; s_nome=$4; s_arq=$5; s_url=$6; s_tam=$7; s_sha=$8; s_rec=$9
  # Na lista pronta: 1 = essencial, 2 = essencial que o app baixa se faltar, 0 = opcional,
  # 3 = opcional que da para baixar. O ${10} (se_falta) sao os pacotes mais
  # novos que trazem tudo o que este traz: com eles na pasta, este nao precisa.
  # ${11} a ${14}: o programa que ele atualiza, a familia, a versao em que fica e se o exige.
  # ${15} e ${16}: a versao e a data do pacote, para comparar com o registro da Apple ($9).
  # ${17}: os que vem depois e trazem versoes mais novas dos mesmos arquivos.
  s_prog=${11}; s_familia=${12}; s_final=${13}; s_exige=${14}; s_rver=${15}; s_rdata=${16}
  # ${18}: de quem ele e so um pedaco (os do iTunes no 10.5): vai junto, sem aparecer na lista.
  s_depois=${17}; s_junto=${18}; s_baixa=0
  case "$s_ess" in
    2) s_ess=1; s_baixa=1 ;;
    3) s_ess=0; s_baixa=1 ;;
  esac
  if [ "$ACAO" = indexar ]; then
    if [ $LISTA_PRONTA = 1 ] && achar_no_indice > /dev/null; then ACHADOS="$ACHADOS$s_id "; fi
    if ja_feito "$s_id"; then JA_ESTAVAM="$JA_ESTAVAM$s_id "; fi
    return 0
  fi
  if [ $LISTA_PRONTA = 1 ]; then
    if esta_na_pasta "$s_id"; then
      :
    elif [ $s_baixa = 1 ]; then
      # Opcional so e baixado se a pessoa marcou; sem marcar, so aparece na lista.
      if [ "$s_ess" != 1 ] && [ -z "$ESCOLHIDOS" ]; then
        case "$ACAO" in lista_maquina) ;; *) return 0 ;; esac
      fi
    else
      return 0
    fi
    if [ -n "${10}" ]; then
      s_dispensa=1
      for s_x in ${10}; do esta_na_pasta "$s_x" || ja_estava "$s_x" || s_dispensa=0; done
      if [ $s_dispensa = 1 ]; then return 0; fi
    fi
    if programa_serve; then :; else
      case "$ACAO" in
        listar) echo "   - [fora     ] $s_nome (o programa dele nao esta neste Mac)" ;;
        lista_maquina) printf 'FORA\t%s\t%s\t%s\n' "$s_id" "$s_nome" "$s_prog" ;;
      esac
      return 0
    fi
  fi
  if [ "$ACAO" = lista_maquina ]; then
    if [ -n "$s_junto" ]; then return 0; fi
  else
    foi_escolhido "${s_junto:-$s_id}" || precisa_refazer "$s_id" || return 0
  fi
  case "$ACAO" in
    contar_baixar)
      if vai_baixar; then
        BAIXAR_TOTAL=`soma $BAIXAR_TOTAL`
        s_mb=`megas "$s_tam"`
        BAIXAR_MB=`expr $BAIXAR_MB + $s_mb + 1`
      fi ;;
    baixar)
      if [ -z "$PAROU_EM" ] && vai_baixar; then
        BAIXAR_N=`soma $BAIXAR_N`
        if baixar_um; then :
        elif [ "$s_ess" = 1 ]; then PAROU_EM="$s_nome"
        else diga "   E opcional: sigo sem ele."; fi
      fi ;;
    contar)
      if [ "$s_fase" != manual ]; then
        if ja_feito "$s_id"; then
          :
        elif [ "$s_fase" = depois ] || [ "$ATUAL" != "$VERSAO_FINAL" ]; then
          N_PEND=`soma $N_PEND`
        fi
      fi
      case "$s_fase" in
        antes) N_ANTES=`soma $N_ANTES` ;;
        combo) N_COMBO=`soma $N_COMBO` ;;
        manual) N_MANUAL=`soma $N_MANUAL` ;;
        depois) if [ "$s_ess" = 1 ]; then N_ESS=`soma $N_ESS`; else N_OPC=`soma $N_OPC`; fi ;;
      esac ;;
    listar)
      if [ "$s_fase" = manual ]; then return 0; fi
      if [ "$s_ess" = 1 ]; then s_tipo='essencial'; else s_tipo='opcional '; fi
      if ja_feito "$s_id"; then s_tipo='ja feito '; fi
      if [ "$s_fase" != depois ] && [ "$ATUAL" = "$VERSAO_FINAL" ]; then s_tipo='ja feito '; fi
      if vai_baixar; then
        echo "   - [$s_tipo] $s_nome (vai baixar, `megas "$s_tam"` MB)"
      else
        echo "   - [$s_tipo] $s_nome"
      fi ;;
    listar_manual)
      if [ "$s_fase" = manual ]; then echo "   - $s_nome ($s_arq)"; fi ;;
    lista_maquina)
      s_feito=0
      if ja_feito "$s_id"; then s_feito=1; fi
      if [ "$s_fase" != depois ] && [ "$s_fase" != manual ] && [ "$ATUAL" = "$VERSAO_FINAL" ]; then s_feito=1; fi
      if [ $s_feito = 0 ] && falhou_antes "$s_id"; then s_feito=2; fi
      s_achado=`achar_arquivo "$s_arq"`
      s_falta=''
      if vai_baixar; then s_falta=$s_tam; fi
      printf 'ITEM\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$s_fase" "$s_ess" "$s_id" "$s_nome" "$s_arq" "$s_achado" "$s_feito" "$s_falta" ;;
    antes|combo|depois)
      if [ "$s_fase" != "$ACAO" ]; then return 0; fi
      if [ $PAROU = 1 ]; then return 0; fi
      if precisa_refazer "$s_id"; then
        if achar_arquivo "$s_arq" > /dev/null; then :; else
          diga "   ATENCAO: instale de novo o $s_nome, que nao esta nesta pasta: um dos que entraram"
          diga "   agora trouxe arquivos mais antigos que os dele."
          return 0
        fi
        TOTAL_N=`soma $TOTAL_N`
        diga ""
        diga "O proximo ja estava instalado. Vai de novo, para as versoes mais novas ficarem por cima."
      else
        if [ "$s_ess" != 1 ] && [ $QUER_OPC != 1 ]; then return 0; fi
        if ja_feito "$s_id"; then return 0; fi
      fi
      ATUAL_N=`soma $ATUAL_N`
      diga ""
      marca ITEM "$ATUAL_N" "$TOTAL_N" "$s_nome"
      diga "Instalando $ATUAL_N de $TOTAL_N: $s_nome"
      if [ "$MODO" = guiado ]; then
        if abrir_guiado "$s_fase" "$s_nome" "$s_arq"; then
          marcar_feito "$s_id"; FEITOS=`soma $FEITOS`
        else
          PULADOS=`soma $PULADOS`
        fi
        return 0
      fi
      if instalar "$s_fase" "$s_nome" "$s_arq"; then
        diga "   Concluido."
        marcar_feito "$s_id"; FEITOS=`soma $FEITOS`
        for s_x in $s_depois; do
          if ja_estava "$s_x"; then REFAZER="$REFAZER$s_x "; fi
        done
        marca OK "$s_id"
      elif [ "$s_ess" = 1 ] && [ "$s_fase" != antes ] && [ $LISTA_PRONTA$s_baixa != 10 ]; then
        diga "   ERRO: nao consegui instalar $s_nome."
        diga "   Veja o motivo no registro: $LOG"
        diga "   Depois de resolver, rode este arquivo de novo: ele continua deste ponto."
        marcar_falha "$s_id"
        FALHAS=`soma $FALHAS`; PAROU=1; PAROU_EM="$s_nome"
        marca FALHOU "$s_id"
      else
        diga "   Nao instalou (talvez nao sirva para este Mac, ou o programa nao esteja instalado). Sigo com os proximos."
        marcar_falha "$s_id"
        FALHAS=`soma $FALHAS`
        marca FALHOU "$s_id"
      fi ;;
  esac
}

reiniciar() {
  if [ $SIMULAR = 1 ]; then diga "(simulado) reiniciaria o Mac agora"; return 0; fi
  if [ "$MODO" = guiado ]; then
    echo "Reinicie pelo menu Apple > Reiniciar."
    return 0
  fi
  diga "Reiniciando..."
  /sbin/shutdown -r now
}

# ---------------------------------------------------------------- inicio
ATUAL=`versao_sistema`
echo ""
echo "=== Instalador de updates do $NOME_SISTEMA ==="
echo "Este Mac: Mac OS X ${ATUAL:-desconhecido}. Pasta: $PASTA"
if [ $SIMULAR = 1 ]; then echo "(SIMULACAO: nada sera instalado)"; fi
case "$ATUAL" in
  "$VERSAO_ALVO"|"$VERSAO_ALVO".*) ;;
  *)
    echo "Este instalador e para o $NOME_SISTEMA. Use o arquivo INSTALAR_ da versao deste Mac."
    if [ $LISTA = 1 ]; then printf 'ERRO\tversao\t%s\t%s\n' "$ATUAL" "$VERSAO_ALVO"; fi
    terminar 1 "versao errada" ;;
esac

if [ $LISTA = 1 ]; then
  if [ $LISTA_PRONTA = 1 ]; then fazer_indice; ACAO=indexar; lista; fi
  # "escolher": este script aceita --escolhidos (os gravados ate a versao 1.7 do app, nao).
  printf 'SISTEMA\t%s\t%s\t%s\t%s\tescolher\n' "$ATUAL" "$VERSAO_ALVO" "$VERSAO_FINAL" "$MODO"
  ACAO=lista_maquina; lista
  exit 0
fi

if [ $AUTO = 1 ] && [ "$MODO" = guiado ]; then
  echo "No Mac OS X $ATUAL nao ha instalacao automatica: use este arquivo no Terminal."
  terminar 1 "sem instalacao automatica no $ATUAL"
fi

if [ "$MODO" = silencioso ] && [ $SIMULAR = 0 ] && [ -z "$TESTE_INSTALLER" ] && [ "`id -u`" != 0 ]; then
  if [ $AUTO = 1 ]; then terminar 1 "precisa rodar como administrador"; fi
  echo ""
  echo "Ele precisa da senha de administrador deste Mac (pede uma vez so)."
  exec sudo /bin/sh "$SCRIPT" "$@"
  exit 1
fi
if [ $AUTO = 1 ] && [ $COM_OPC = 1 ]; then QUER_OPC=1; fi
if [ -n "$ESCOLHIDOS" ]; then QUER_OPC=1; fi

if [ $LISTA_PRONTA = 1 ]; then fazer_indice; fi
ACAO=indexar; lista
ACAO=contar; lista
diga "Inicio: Mac OS X $ATUAL, modo $MODO"
echo ""
echo "Na pasta ha, na ordem de instalacao:"
ACAO=listar; lista
if [ $N_MANUAL -gt 0 ]; then
  echo ""
  echo "Ficam de fora (faca a mao, seguindo as instrucoes da Apple):"
  ACAO=listar_manual; lista
fi
echo ""
if [ $N_PEND = 0 ]; then
  diga "Tudo desta lista ja foi instalado neste Mac. Nada a fazer."
  terminar 2 "nada a fazer"
fi
if [ "$MODO" = guiado ]; then
  echo "O Mac OS X $ATUAL nao tem instalacao automatica (o comando installer so existe a"
  echo "partir do 10.2). Vou abrir cada pacote na ordem; instale cada um no Instalador da"
  echo "Apple e volte para esta janela."
else
  echo "Os pacotes serao instalados sem abrir o Instalador e sem reiniciar no meio. Ao"
  echo "continuar, voce aceita os contratos de licenca da Apple de cada pacote (o instalador"
  echo "automatico nao os mostra)."
fi
pergunta "Comecar? Digite s e Enter:" s || { echo "Nada foi instalado."; terminar 2 "cancelado"; }

# Lista pronta: baixa primeiro tudo o que falta; so depois comeca a instalar.
BAIXAR_N=0; BAIXAR_TOTAL=0; BAIXAR_MB=0
ACAO=contar_baixar; lista
if [ $BAIXAR_TOTAL -gt 0 ] && [ $SIMULAR = 0 ]; then
  LIVRES=`megas_livres`
  if [ -n "$LIVRES" ] && [ "$LIVRES" -lt "$BAIXAR_MB" ]; then
    diga "Faltam uns $BAIXAR_MB MB para baixar, e o disco desta pasta so tem $LIVRES MB livres."
    terminar 6 "$BAIXAR_MB MB (livres: $LIVRES MB)"
  fi
  ACAO=baixar; lista
  if [ -n "$PAROU_EM" ]; then terminar 5 "$PAROU_EM"; fi
fi

# Etapa 1: o Combo (e o que so instala antes dele), se o sistema ainda nao esta no final.
if [ "$ATUAL" != "$VERSAO_FINAL" ]; then
  if [ $N_COMBO -gt 0 ]; then
    TOTAL_N=`expr $N_ANTES + $N_COMBO`
    QUER_OPC=1
    ACAO=antes; lista
    ACAO=combo; lista
    if [ $PAROU = 1 ]; then terminar 1 "$PAROU_EM"; fi
    diga ""
    diga "O sistema foi atualizado para o $VERSAO_FINAL. O Mac precisa reiniciar 1 vez agora."
    diga "Depois de reiniciar, de dois cliques de novo neste arquivo para instalar o resto."
    if pergunta "Reiniciar agora? Digite s e Enter:" n; then reiniciar; fi
    terminar 3 "$VERSAO_FINAL"
  fi
  echo ""
  echo "ATENCAO: o Combo do $VERSAO_FINAL nao esta nesta pasta, e este Mac esta no $ATUAL."
  echo "Varios updates so instalam no $VERSAO_FINAL: o certo e baixar o Combo e rodar de novo."
  pergunta "Continuar mesmo assim? Digite s e Enter:" n || terminar 4 "$VERSAO_FINAL"
fi

# Etapa 2: todo o resto, em sequencia.
if [ $N_OPC -gt 0 ]; then
  echo ""
  if [ $AUTO = 1 ] || [ -n "$ESCOLHIDOS" ]; then
    :
  elif pergunta "Instalar tambem os opcionais da lista ($N_OPC: programas e drivers, so servem se voce os usa)? Digite s e Enter:" n; then
    QUER_OPC=1
  fi
fi
TOTAL_N=$N_ESS
if [ $QUER_OPC = 1 ]; then TOTAL_N=`expr $N_ESS + $N_OPC`; fi
ATUAL_N=0
ACAO=depois; lista
if [ $PAROU = 1 ]; then terminar 1 "$PAROU_EM"; fi

if [ "$VERSAO_ALVO" = 10.5 ] && [ "$MODO" = silencioso ] && [ -x /usr/bin/update_dyld_shared_cache ]; then
  diga "Atualizando o cache do sistema (deixa a inicializacao mais rapida)..."
  if [ $SIMULAR = 1 ]; then diga "(simulado) update_dyld_shared_cache -force"; else /usr/bin/update_dyld_shared_cache -force >> "$LOG" 2>&1; fi
fi

diga ""
diga "Pronto: $FEITOS instalado(s), $FALHAS com problema, $PULADOS pulado(s)."
if [ $N_MANUAL -gt 0 ]; then
  diga "Lembre de fazer a mao, se servirem para este Mac:"
  ACAO=listar_manual; lista
fi
if [ $FEITOS -gt 0 ]; then
  if pergunta "Reiniciar agora? Digite s e Enter (ou so Enter para reiniciar depois):" n; then reiniciar; fi
fi
terminar 0 "$FEITOS instalado(s), $FALHAS com problema"
"""


def gerar_script(versao: str, nome_so: str, passos: list[dict], gerado_em: str | None = None,
                 pronta: bool = False) -> str:
    """`pronta`: a lista que vai dentro do Assistente e serve para qualquer pasta. Os passos dela
    trazem também baixa, url, tamanho, sha1 e se_falta (ver scripts/gerar_lista_pronta.py)."""
    base, final = rl.VERSAO_BASE[versao], rl.VERSAO_FINAL[versao]
    nome_arquivo = nome_script(versao, nome_so)
    cab = _CABECALHO.format(
        nome_arquivo=nome_arquivo, gerado_em=gerado_em or time.strftime("%Y-%m-%d %H:%M"),
        nome_so=_ascii(nome_so), versao=_q(versao), nome_sistema=_q("Mac OS X " + _ascii(nome_so)),
        base=_q(base), final=_q(final),
        modo=_q("guiado" if versao in MODO_GUIADO else "silencioso"), pronta=int(pronta))
    linhas = ["", "# fase  essencial  id  nome  arquivo (relativo a esta pasta)", "lista() {"]
    for p in passos:
        nivel = (2 if p["essencial"] else 3) if p.get("baixa") else int(bool(p["essencial"]))
        linhas.append(f"  passo {p['fase']} {nivel} {_q(p['id'])} "
                      f"{_q(_ascii(p['nome']))} {_q(p['arquivo'])}"
                      + "".join(f" {_q(str(x))}" for x in (
                          p.get("url", ""), p.get("tamanho", 0), p.get("sha1", ""),
                          (p.get("registro") or ("", "", ""))[0], p.get("se_falta", ""),
                          *(p.get("programa") or ("", "", "", "")),
                          *(p.get("registro") or ("", "", ""))[1:], p.get("depois_dele", ""),
                          p.get("junto", ""))))
    linhas.append("  :")
    linhas.append("}")
    return cab + "\n".join(linhas) + "\n" + _MOTOR


def gravar_scripts(resultado: dict, base: Path) -> dict[str, Path]:
    """Um script por versão que tem algo a instalar. Apaga o script antigo de uma versão que
    foi analisada e não tem mais nada a instalar."""
    base = Path(base)
    gravados = {}
    for versao, entradas in resultado.get("versoes", {}).items():
        if versao not in rl.VERSAO_FINAL:
            continue
        nome_so = next((e["item"].get("os_nome") for e in entradas if e["item"].get("os_nome")
                        and e["item"].get("os_codigo") == versao), None) or versao
        alvo = base / nome_script(versao, nome_so)
        passos = passos_da_versao(entradas, versao)
        if not any(p["fase"] != "manual" for p in passos):
            for velho in base.glob(f"{PREFIXO}{versao}_*{SUFIXO}"):
                velho.unlink()
            continue
        # write_bytes: o newline= do write_text só existe a partir do Python 3.10, e o Mac
        # pode estar com o Python 3.9 da Apple. O texto já vem só com \n.
        alvo.write_bytes(gerar_script(versao, nome_so, passos, resultado.get("gerado_em"))
                         .encode("utf-8"))
        try:
            os.chmod(alvo, 0o755)
        except OSError:
            pass
        gravados[versao] = alvo
    return gravados


# O Assistente (janela nativa para o Mac antigo) vai junto, para compilar lá com um clique.
KIT_ORIGEM = rl.REPO_DIR / "mac_antigo"
NOME_COMPILAR = "Compilar o Assistente.command"
PASTA_CODIGO = "Assistente_codigo"
ARQUIVOS_CODIGO = ("main.m", "Info.plist")


def listas_prontas() -> list[str]:
    """As listas que vão dentro do Assistente (LISTA_10.4.sh...)."""
    return sorted(p.name for p in (KIT_ORIGEM / "AssistenteUpdates").glob("LISTA_10.*.sh"))


def copiar_assistente(base: Path) -> Path | None:
    """Põe em `base` o "Compilar o Assistente.command" e o código (Assistente_codigo/)."""
    cmd = KIT_ORIGEM / NOME_COMPILAR
    src = KIT_ORIGEM / "AssistenteUpdates"
    if not cmd.is_file() or not all((src / n).is_file() for n in ARQUIVOS_CODIGO):
        return None
    destino = Path(base) / PASTA_CODIGO
    destino.mkdir(exist_ok=True)
    for n in (*ARQUIVOS_CODIGO, *listas_prontas()):  # fim de linha do Mac (LF), mesmo vindo de um Windows
        (destino / n).write_bytes((src / n).read_bytes().replace(b"\r\n", b"\n"))
    alvo = Path(base) / NOME_COMPILAR
    alvo.write_bytes(cmd.read_bytes().replace(b"\r\n", b"\n"))
    try:
        os.chmod(alvo, 0o755)
    except OSError:
        pass
    return alvo


def kit_na_pasta(base: Path) -> dict[str, Path]:
    """Arquivos do Assistente já postos em `base`, pelo nome (para o Compartilhar na Rede)."""
    achados = {}
    cmd = Path(base) / NOME_COMPILAR
    if cmd.is_file():
        achados[cmd.name] = cmd
        for n in (*ARQUIVOS_CODIGO, *listas_prontas()):
            p = Path(base) / PASTA_CODIGO / n
            if p.is_file():
                achados[n] = p
    return achados


def scripts_na_pasta(base: Path) -> dict[str, Path]:
    """Scripts já gravados em `base`, por versão (para o Compartilhar na Rede)."""
    achados = {}
    for p in Path(base).glob(f"{PREFIXO}*{SUFIXO}"):
        m = re.match(rf"{PREFIXO}(10\.\d)(?:_|{re.escape(SUFIXO)})", p.name)
        if m and p.is_file():
            achados[m.group(1)] = p
    return achados
