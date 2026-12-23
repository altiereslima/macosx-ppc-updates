# Preservação e prevenção de perda de conhecimento

A base já é entregue em formatos humano-legíveis e legíveis por máquina. Para evitar perda da pesquisa, preservar em conjunto os documentos e os instaladores originais.

## 1. O que guardar

1. Os quatro arquivos Markdown individuais (uma ficha para cada versão do Mac OS X).
2. `HISTORICO-DECISOES.md`, `FONTES-E-METODO.md` e `README.md`.
3. `INVENTARIO-GERAL.csv`, `BASE-DE-DADOS.json` e `knowledge_base.sqlite`.
4. Os DMGs, PKGs, imagens de instalação, atualizadores, firmwares e ferramentas originais, sempre sem modificá-los.
5. Readme, license, Distribution, BOM, PackageInfo, receipts e notas de lançamento de cada pacote.
6. Evidência do sistema após instalação: `sw_vers`, `system_profiler`, `java -version`, lista de receipts e build.

## 2. Estratégia 3-2-1

- Manter pelo menos **3 cópias** do conjunto.
- Usar pelo menos **2 tipos de armazenamento** diferentes (por exemplo, SSD local e HD externo/NAS).
- Manter **1 cópia fora do local principal** (cloud/armazenamento externo seguro).

Não manter a única cópia em um único computador, em uma pasta sincronizada sem histórico ou somente dentro de uma conversa.

## 3. Integridade dos instaladores

Para cada arquivo histórico, registrar:

- Nome original exato e nome do produto Apple.
- Sistema-alvo e versão mínima/máxima declarada.
- Client/Server e arquitetura (PPC, Universal com PPC, Intel-only).
- Data de publicação e URL/arquivo de origem.
- Tamanho do arquivo.
- SHA-256 calculado localmente.
- Hash publicado pela Apple, se houver.
- Resultado de verificação de assinatura/receipt, quando disponível.
- Build do sistema antes e depois da aplicação.

Exemplo para gerar hash SHA-256 em macOS:

```bash
shasum -a 256 "Nome-do-Atualizador.dmg"
```

Em Windows PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 .\Nome-do-Atualizador.dmg
```

Não renomear o arquivo original de forma destrutiva. Usar pastas com nomes e manifestos; guardar uma cópia imutável de origem e outra cópia de trabalho.

## 4. Versionamento da pesquisa

- Manter os Markdown, CSV e JSON em um repositório Git.
- Cada alteração de decisão deve gerar um commit com motivo, fonte e data.
- Criar tags para versões estáveis: `kb-1.0.0`, `kb-1.1.0` etc.
- Nunca apagar a decisão antiga sem registrá-la em `HISTORICO-DECISOES.md`.
- Se for usada uma cópia remota privada, habilitar autenticação forte e manter também backup offline.

## 5. Padrão de pasta recomendado para os instaladores

```text
MacOSX-PPC-Archive/
  10.0-Cheetah/
    Install-Media/
    System-Combo/
    Security/
    Applications/
    Drivers-Firmware/
    Receipts-Readmes/
    manifest.csv
  10.1-Puma/
    Install-Media/
    System-Combo/
    Security/
    Applications/
    Drivers-Firmware/
    Receipts-Readmes/
    manifest.csv
  10.2-Jaguar/
    Install-Media/
    System-Combo-G3-G4/
    System-Updates-G5/
    Security-Client/
    Applications/
    Drivers-Firmware/
    Receipts-Readmes/
    manifest.csv
  10.3-Panther/
    Install-Media/
    System-Combo-Client/
    Security-Client/
    Java/
    Safari-QuickTime-iTunes/
    Drivers-Firmware/
    Receipts-Readmes/
    manifest.csv
```

## 6. Procedimento para cada nova auditoria

1. Abrir a ficha do sistema e sua matriz de incorporação.
2. Consultar primeiro a fonte primária Apple aplicável ao pacote.
3. Confirmar a variante Client e PPC no README/Distribution.
4. Verificar pré-requisitos e ordem de instalação.
5. Registrar se a relação é `INCLUÍDO`, `SUBSTITUÍDO`, `INDEPENDENTE`, `CONDICIONAL` ou `NÃO COMPROVADO`.
6. Adicionar a fonte ao registro, com URL e data consultada.
7. Atualizar Markdown, CSV, JSON e SQLite em conjunto.
8. Atualizar versão e changelog.
9. Recalcular SHA-256 e criar novo ZIP/TAR.GZ.
10. Testar a restauração a partir de uma das cópias de backup.

## 7. Por que manter vários formatos

- **Markdown:** leitura, comparação e edição humana; fácil de migrar para Git, Obsidian, Logseq ou outro editor. Mantenha as quatro fichas e a `MASTER-UNIFICADA.md` (conveniência de pesquisa; edite prioritariamente as fichas individuais).
- **CSV:** pesquisa rápida em Planilhas/Excel/LibreOffice; fácil importação.
- **JSON:** intercâmbio com scripts e aplicações.
- **SQLite:** banco local pesquisável, com tabelas relacionais de sistemas, pacotes, ordem e fontes. Use `CONSULTAS-UTEIS.sql` para começar.
- **CSV de rotas:** `ROTAS-INSTALACAO.csv` abre diretamente em Excel/Planilhas e mantém a sequência numerada sem depender do Markdown.
- **ZIP/TAR.GZ:** transporte e cópia integral do conjunto.
- **SHA-256:** verificação se um arquivo foi alterado ou corrompido.

## 8. Ferramentas práticas incluídas

- `MODELO-MANIFESTO-INSTALADORES.csv`: registre o nome original do pacote, variante Client/Server, arquitetura, tamanho, SHA-256, URL, requisitos e receipts.
- `MODELO-REGISTRO-UPDATE.md`: ficha pronta para auditar novas atualizações, incorporando conteúdo, dependências, evidências e decisão final.
- `VERIFICAR-INTEGRIDADE.sh`: execute com `sh VERIFICAR-INTEGRIDADE.sh` no macOS/Linux.
- `VERIFICAR-INTEGRIDADE.ps1`: execute no PowerShell a partir da pasta raiz extraída no Windows.
- **Git:** mantenha os arquivos de conhecimento versionados; crie commits por correção, não sobrescreva a decisão antiga sem atualizar `HISTORICO-DECISOES.md`.
- **Backup 3-2-1:** três cópias, dois meios distintos e uma cópia fora do local principal; teste a restauração periodicamente.

## 9. Regra final

O arquivo de conhecimento e os instaladores são duas coisas diferentes. Esta base preserva as decisões e a estrutura técnica; os instaladores precisam ser arquivados separadamente, com hashes e comprovantes. Não contar com a disponibilidade futura de links históricos da Apple.
