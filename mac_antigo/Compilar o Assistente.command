#!/bin/sh
# Compilar o Assistente.command
# De dois cliques neste arquivo NO MAC ANTIGO (Mac OS X 10.2 a 10.5). Ele compila o
# "Assistente de Updates.app" nesta mesma pasta e ja o abre.
#
# Se o Mac nao deixar abrir: abra o Terminal (Aplicativos > Utilitarios), digite  sh  e um
# espaco, arraste este arquivo para a janela e aperte Enter.
#
# Precisa das ferramentas de desenvolvedor da Apple instaladas (so uma vez):
#   10.2 Jaguar:  December 2002 Developer Tools     10.4 Tiger:   Xcode 2.5
#   10.3 Panther: Xcode Tools 1.5                   10.5 Leopard: Xcode 3.1.4

cd "`dirname "$0"`" || exit 1
AQUI=`pwd`
APP="$AQUI/Assistente de Updates.app"

# O codigo fica em Assistente_codigo/ (ou solto nesta pasta, se tudo veio para a mesma pasta).
SRC=''
for d in "$AQUI/Assistente_codigo" "$AQUI/AssistenteUpdates" "$AQUI"; do
  if [ -f "$d/main.m" ] && [ -f "$d/Info.plist" ]; then SRC="$d"; break; fi
done
if [ -z "$SRC" ]; then
  echo "Nao achei o codigo do Assistente (main.m e Info.plist) junto deste arquivo."
  echo "Copie de novo a pasta inteira que o app do Mac novo preparou."
  exit 1
fi

CC=''
# COMPILADOR_TESTE so existe para o teste automatico (simula um compilador).
for c in $COMPILADOR_TESTE /usr/bin/gcc /usr/bin/cc; do
  if [ -x "$c" ]; then CC="$c"; break; fi
done
if [ -z "$CC" ]; then
  echo "Este Mac ainda nao tem as ferramentas de desenvolvedor da Apple (o compilador)."
  echo "Instale uma vez e depois de dois cliques de novo neste arquivo:"
  echo "  10.2 Jaguar:  December 2002 Developer Tools"
  echo "  10.3 Panther: Xcode Tools 1.5 (arquivo XcodeTools1.5_CD.dmg)"
  echo "  10.4 Tiger:   Xcode 2.5"
  echo "  10.5 Leopard: Xcode 3.1.4"
  exit 1
fi

echo "Compilando o Assistente de Updates com $CC ..."
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources" || exit 1
cp "$SRC/Info.plist" "$APP/Contents/Info.plist" || exit 1
printf 'APPL????' > "$APP/Contents/PkgInfo"
# As listas prontas (ordem de instalacao de cada versao), para o Assistente nao depender do Mac novo.
for l in "$SRC"/LISTA_10.*.sh; do
  if [ -f "$l" ]; then cp "$l" "$APP/Contents/Resources/" || exit 1; fi
done
# ALVO_MINIMO e NAO_ABRIR so existem para o teste automatico num Mac atual.
MACOSX_DEPLOYMENT_TARGET="${ALVO_MINIMO:-10.2}"
export MACOSX_DEPLOYMENT_TARGET
# As mensagens do compilador ficam tambem num arquivo de texto, para mandar a quem cuida do
# projeto se der erro (o Safari do Mac antigo nao abre o GitHub; leve o arquivo ao Mac novo).
RELATO="$AQUI/Erro ao compilar o Assistente.txt"
rm -f "$RELATO"
{
  echo "Compilar o Assistente - `date`"
  echo "Sistema: Mac OS X `sw_vers -productVersion 2>/dev/null` (build `sw_vers -buildVersion 2>/dev/null`), `uname -p`"
  echo "Compilador: $CC - `$CC --version 2>&1 | head -1`"
  echo "Codigo: $SRC"
  echo ""
} > "$RELATO.tmp"
if "$CC" -O2 -o "$APP/Contents/MacOS/AssistenteUpdates" "$SRC/main.m" -framework Cocoa -framework Security >> "$RELATO.tmp" 2>&1; then
  sed -n '6,$p' "$RELATO.tmp"
  rm -f "$RELATO.tmp"
  echo ""
  echo "Pronto: \"Assistente de Updates\" foi criado nesta pasta. Abrindo..."
  if [ -z "$NAO_ABRIR" ]; then open "$APP"; fi
  exit 0
fi
cat "$RELATO.tmp"
mv "$RELATO.tmp" "$RELATO"
rm -rf "$APP"
echo ""
echo "A compilacao falhou. As mensagens acima foram gravadas no arquivo"
echo "  \"Erro ao compilar o Assistente.txt\""
echo "nesta mesma pasta. Mande esse arquivo para quem cuida do projeto."
exit 1
