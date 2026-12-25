# Base de conhecimento — Mac OS X PowerPC 10.0 a 10.3

**Edição:** 1.0.0  
**Data de geração:** 23/12/2026  
**Escopo:** Mac OS X Client para PowerPC; pacotes PPC ou Universal que incluam PPC. Mac OS X Server, Intel-only e firmwares de hardware não aplicável ficam fora da rota principal.

## Conteúdo

| Arquivo | Conteúdo |
|---|---|
| `10.0-Cheetah.md` | Inventário, builds, pacotes independentes, matriz e instalação do Cheetah. |
| `10.1-Puma.md` | Inventário, duas variantes 7-18-02, segurança, networking e rota do Puma. |
| `10.2-Jaguar.md` | G3/G4 versus G5, builds 6R73/6S90, cadeia de segurança e aplicativos. |
| `10.3-Panther.md` | Combo 10.3.9, patches 2005–2007, Java, Safari, QuickTime e iTunes. |
| `MASTER-UNIFICADA.md` | Uma única versão Markdown com as quatro fichas, histórico, fontes e preservação. |
| `HISTORICO-DECISOES.md` | Correções feitas ao longo da conversa e decisão prevalente. |
| `FONTES-E-METODO.md` | Fontes primárias, contemporâneas, critérios de evidência e limitações. |
| `PRESERVACAO.md` | Plano recomendado para não perder a pesquisa nem os instaladores. |
| `INVENTARIO-GERAL.csv` | Pesquisa tabular de pacotes e decisões. |
| `BASE-DE-DADOS.json` | Exportação estruturada. |
| `knowledge_base.sqlite` | Base relacional consultável (sistemas, pacotes, etapas e fontes). |
| `ROTAS-INSTALACAO.csv` | Exportação tabular da ordem de instalação por sistema/rota. |
| `CONSULTAS-UTEIS.sql` | Exemplos prontos para pesquisar o banco SQLite. |
| `CHECKSUMS.sha256` | Hashes SHA-256 dos arquivos incluídos. |
| `MODELO-MANIFESTO-INSTALADORES.csv` | Modelo para catalogar os DMGs, PKGs, mídias e firmwares originais que você arquivar. |
| `MODELO-REGISTRO-UPDATE.md` | Ficha padronizada para documentar novas atualizações sem perder dependências e evidências. |
| `VERIFICAR-INTEGRIDADE.sh` / `.ps1` | Scripts para validar os hashes em macOS/Linux e Windows. |

## Como interpretar as decisões

- **INSTALAR:** integra a rota recomendada para o cenário especificado.
- **PULAR / INCORPORADO:** não instalar separadamente na rota descrita porque foi substituído ou incorporado por um pacote posterior identificado.
- **CONDICIONAL:** depende de aplicativo, hardware ou uso específico.
- **EXCLUIR:** variante incompatível com o escopo (por exemplo, Server em rota Client).
- **VERIFICAR RECEIPT:** conferir a presença do recibo do pacote exato; não aceitar recibos de variantes parecidas.
- **DOCUMENTALMENTE CONSOLIDADO:** a decisão está definida a partir das referências identificadas, mas a base não afirma que todos os DMGs/PKGs foram submetidos a análise binária.

## Regra central de integridade

Uma data posterior ou um número maior de versão não prova incorporação. A base só classifica um pacote como incorporado quando há declaração do fabricante, nota do pacote ou evidência documental específica. Quando a documentação é insuficiente, o texto preserva a incerteza em vez de inventar uma relação.

## Cenário padrão das quatro fichas

Instalação limpa do Mac OS X Client PowerPC e atualização até a última versão geral de cada ramo, seguida das atualizações de segurança e aplicativos ainda aplicáveis. Para Jaguar, a rota depende da geração de hardware. Para Panther, a rota pós-10.3.9 tem longa cadeia de Security Updates.

## Limite desta edição

Este pacote consolida tudo o que foi discutido nesta conversa e acrescenta verificações documentais que corrigiram alguns pontos. Não substitui a inspeção dos instaladores originais (DMG, PKG, Distribution, BOM e receipts). A lista é o inventário de pacotes identificados no projeto, não uma afirmação de que cada driver, firmware ou software publicado entre 2001 e 2007 tenha sido localizado.
