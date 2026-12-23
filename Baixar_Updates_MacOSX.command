#!/usr/bin/env bash
# Lançador de duplo-clique (macOS) do Baixador de Updates Oficiais — Mac OS X 10.0 a 10.5 (PPC).
# Procura um Python 3 com interface gráfica (tkinter) e abre o app/baixador_macosx_ppc.py.
# Argumentos extras são repassados ao app (ex.: ./Baixar_Updates_MacOSX.command --dry-run).

cd "$(dirname "$0")" || exit 1
export TK_SILENCE_DEPRECATION=1

APP="app/baixador_macosx_ppc.py"
if [ ! -f "$APP" ]; then
  echo "Não encontrei $APP. Mantenha este arquivo na pasta principal do projeto."
  exit 1
fi

# Ordem de preferência: Python oficial (python.org), Homebrew e, por último, o do sistema.
CANDIDATOS=(
  "/Library/Frameworks/Python.framework/Versions/Current/bin/python3"
  "/opt/homebrew/bin/python3"
  "/usr/local/bin/python3"
  "$(command -v python3 2>/dev/null)"
)

PY=""
for c in "${CANDIDATOS[@]}"; do
  if [ -n "$c" ] && [ -x "$c" ] && "$c" -c "import tkinter" >/dev/null 2>&1; then
    PY="$c"
    break
  fi
done

if [ -z "$PY" ]; then
  MSG="Não encontrei um Python 3 com interface gráfica (tkinter). Instale o Python 3 oficial em https://www.python.org/downloads/macos/ e dê dois cliques neste arquivo de novo."
  echo "$MSG"
  osascript -e "display alert \"Python 3 não encontrado\" message \"$MSG\"" >/dev/null 2>&1
  exit 1
fi

echo "Usando $PY ($("$PY" --version 2>&1))"
echo "Abrindo o Baixador de Updates do Mac OS X PPC… (deixe esta janela do Terminal aberta)"
exec "$PY" "$APP" "$@"
