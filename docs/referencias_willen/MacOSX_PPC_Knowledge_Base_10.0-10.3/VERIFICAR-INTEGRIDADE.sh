#!/bin/sh
# Execute na pasta extraída da base de conhecimento.
set -eu
if [ ! -f "CHECKSUMS.sha256" ]; then
  echo "ERRO: CHECKSUMS.sha256 não encontrado. Execute este script na pasta raiz do pacote." >&2
  exit 2
fi
if command -v shasum >/dev/null 2>&1; then
  shasum -a 256 -c CHECKSUMS.sha256
elif command -v sha256sum >/dev/null 2>&1; then
  sha256sum -c CHECKSUMS.sha256
else
  echo "ERRO: instale shasum ou sha256sum para validar os arquivos." >&2
  exit 3
fi
