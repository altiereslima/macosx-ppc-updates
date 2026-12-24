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
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.encode("ascii", "replace").decode("ascii").replace("\n", " ")


def _q(texto: str) -> str:
    """Aspas simples do sh."""
    return "'" + texto.replace("'", "'\\''") + "'"


def eh_firmware(item: dict) -> bool:
    texto = f"{item.get('id', '')} {item.get('nome_oficial', '')}".lower()
    return "-fw-" in texto or "firmware" in texto


def passos_da_versao(entradas: list[dict], versao: str | None = None) -> list[dict]:
    """Os pacotes que a rota manda instalar, na ordem dela, com a fase de cada um.

    Firmware é sempre à mão. Imagem antiga (.bin, .smi...) só é à mão no modo silencioso: o
    `hdiutil` não as abre, mas no modo guiado (10.0/10.1) o Finder abre."""
    passos = []
    guiado = versao in MODO_GUIADO
    for e in sorted((e for e in entradas if e.get("ordem")), key=lambda e: e["ordem"]):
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
            "firmware": eh_firmware(it),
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
"""

_MOTOR = r"""
SIMULAR=0; LISTA=0; AUTO=0; COM_OPC=0
for o_arg in "$@"; do
  case "$o_arg" in
    --simular) SIMULAR=1 ;;
    --lista) LISTA=1 ;;            # lista para o Assistente (janela): uma linha por item
    --automatico) AUTO=1 ;;        # sem perguntas, com marcas @@ para o Assistente
    --com-opcionais) COM_OPC=1 ;;  # no --automatico, instala tambem os opcionais
  esac
done

SCRIPT="$0"
case "$SCRIPT" in /*) ;; *) SCRIPT="`pwd`/$SCRIPT" ;; esac
PASTA=`dirname "$SCRIPT"`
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
# (reiniciar e abrir de novo), 4 falta o Combo.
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

ja_feito() {
  grep -x "$1" "$ESTADO" > /dev/null 2>&1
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
trap limpar 0
trap 'limpar; exit 1' 1 2 15

# Acha o arquivo: no caminho original, ou pelo nome em qualquer subpasta (copias "achatadas"),
# ou ja aberto pelo Mac (X.tar -> X.pkg.tar, X.pkg ou X.mpkg).
achar_arquivo() {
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

# A lista e percorrida varias vezes; ACAO diz o que fazer com cada passo.
N_ANTES=0; N_COMBO=0; N_ESS=0; N_OPC=0; N_MANUAL=0; N_PEND=0
FEITOS=0; FALHAS=0; PULADOS=0; ATUAL_N=0; TOTAL_N=0; QUER_OPC=0; PAROU=0; PAROU_EM=''
passo() {
  s_fase=$1; s_ess=$2; s_id=$3; s_nome=$4; s_arq=$5
  case "$ACAO" in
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
      echo "   - [$s_tipo] $s_nome" ;;
    listar_manual)
      if [ "$s_fase" = manual ]; then echo "   - $s_nome ($s_arq)"; fi ;;
    lista_maquina)
      s_feito=0
      if ja_feito "$s_id"; then s_feito=1; fi
      if [ "$s_fase" != depois ] && [ "$s_fase" != manual ] && [ "$ATUAL" = "$VERSAO_FINAL" ]; then s_feito=1; fi
      s_achado=`achar_arquivo "$s_arq"`
      printf 'ITEM\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$s_fase" "$s_ess" "$s_id" "$s_nome" "$s_arq" "$s_achado" "$s_feito" ;;
    antes|combo|depois)
      if [ "$s_fase" != "$ACAO" ]; then return 0; fi
      if [ $PAROU = 1 ]; then return 0; fi
      if [ "$s_ess" != 1 ] && [ $QUER_OPC != 1 ]; then return 0; fi
      if ja_feito "$s_id"; then return 0; fi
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
        marca OK "$s_id"
      elif [ "$s_ess" = 1 ] && [ "$s_fase" != antes ]; then
        diga "   ERRO: nao consegui instalar $s_nome."
        diga "   Veja o motivo no registro: $LOG"
        diga "   Depois de resolver, rode este arquivo de novo: ele continua deste ponto."
        FALHAS=`soma $FALHAS`; PAROU=1; PAROU_EM="$s_nome"
        marca FALHOU "$s_id"
      else
        diga "   Nao instalou (talvez nao sirva para este Mac, ou o programa nao esteja instalado). Sigo com os proximos."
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
  printf 'SISTEMA\t%s\t%s\t%s\t%s\n' "$ATUAL" "$VERSAO_ALVO" "$VERSAO_FINAL" "$MODO"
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
  if [ $AUTO = 1 ]; then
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


def gerar_script(versao: str, nome_so: str, passos: list[dict], gerado_em: str | None = None) -> str:
    base, final = rl.VERSAO_BASE[versao], rl.VERSAO_FINAL[versao]
    nome_arquivo = nome_script(versao, nome_so)
    cab = _CABECALHO.format(
        nome_arquivo=nome_arquivo, gerado_em=gerado_em or time.strftime("%Y-%m-%d %H:%M"),
        nome_so=_ascii(nome_so), versao=_q(versao), nome_sistema=_q("Mac OS X " + _ascii(nome_so)),
        base=_q(base), final=_q(final),
        modo=_q("guiado" if versao in MODO_GUIADO else "silencioso"))
    linhas = ["", "# fase  essencial  id  nome  arquivo (relativo a esta pasta)", "lista() {"]
    for p in passos:
        linhas.append(f"  passo {p['fase']} {1 if p['essencial'] else 0} {_q(p['id'])} "
                      f"{_q(_ascii(p['nome']))} {_q(p['arquivo'])}")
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


def copiar_assistente(base: Path) -> Path | None:
    """Põe em `base` o "Compilar o Assistente.command" e o código (Assistente_codigo/)."""
    cmd = KIT_ORIGEM / NOME_COMPILAR
    src = KIT_ORIGEM / "AssistenteUpdates"
    if not cmd.is_file() or not all((src / n).is_file() for n in ARQUIVOS_CODIGO):
        return None
    destino = Path(base) / PASTA_CODIGO
    destino.mkdir(exist_ok=True)
    for n in ARQUIVOS_CODIGO:  # fim de linha do Mac (LF), mesmo vindo de um Windows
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
        for n in ARQUIVOS_CODIGO:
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
