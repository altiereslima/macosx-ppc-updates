# Fontes e método de auditoria

## Hierarquia de evidências

1. **Fonte primária Apple:** Technical Notes, TIL/Knowledge Base, APPL(E)-SA, notas do instalador, README, Distribution e página oficial de download.
2. **Fonte contemporânea técnica:** artigo publicado na época do pacote, conferindo a variante Client/Server, os requisitos e a data do evento.
3. **Fonte técnica secundária:** reconstruções de builds, Java version tables e arquivos comunitários, usadas para localizar/triangular dados, não para substituir um README Apple disponível.
4. **Decisão consolidada na conversa:** informação validada no processo do projeto, mas ainda marcada como tal quando não houve inspeção binária do instalador.

## Critério de incorporação

Uma atualização só é considerada incorporada quando a documentação do fabricante ou a nota específica da atualização permite essa conclusão. “Mais nova”, “Combo”, “security update posterior” ou “aparece no catálogo” isoladamente não provam incorporação.

## Critério Client PPC

- Não usar distribuição Server na rota Client.
- Não assumir que um pacote universal é aplicável sem verificar arquitetura e versão-alvo.
- Para Security Updates Panther, verificar se o nome/README/Distribution aponta a variante Client `Pan` ou `10.3.9Client`; excluir `Srvr`.
- Para Jaguar, distinguir os pacotes `Jag` e `Srvr`; para Puma, distinguir as duas variantes de 7-18-02.
- Não instalar pacotes de hardware/firmware sem identificar o modelo e a condição de aplicabilidade.

## Referências centrais

### Cheetah 10.0

- [Apple TN2025 — Mac OS X 10.0.1 through 10.0.4](https://leopard-adc.pepas.com/technotes/tn/tn2025.html): updates intermediários, Combined Update e Web Sharing Update.
- [Apple Security Updates Archive](https://support.apple.com/100): registros de segurança e pacotes relacionados.
- [Apple TN2110 — Identifying Java on Mac OS X](https://leopard-adc.pepas.com/technotes/tn2002/tn2110.html): J2SE 1.3.0 no 10.0, 1.3.1 no 10.1.

### Puma 10.1

- [Apple TIL 88279 — Cannot Install 10.1.5](https://savagetaylor.com/TIL/TA27330.html): a ordem de instalação do 10.1 original até 10.1.5.
- [Apple TIL 106713 — Chart of Available Software Updates](https://savagetaylor.com/til/TA20693.html): duas variantes do 7-18-02 e dependências do software Puma.
- Gerald W. Wilson, *Mac OS X on a Budget*, EuroBSDCon 2002, Tabela 7: sequência histórica de agosto de 2002; preservar o documento original utilizado no projeto.
- [Apple Security Updates Archive](https://support.apple.com/100): Security Update 2004-01-26, ramo 10.1.5.
- [Apple TN2110](https://leopard-adc.pepas.com/technotes/tn2002/tn2110.html): J2SE 1.3.1.

### Jaguar 10.2

- [Apple Security Updates 2003–2005](https://support.apple.com/101682): boletins Jaguar/10.2.8 e variantes.
- [CERT/CC VU#578798](https://kb.cert.org/vuls/id/578798): reproduz a nota PGP `APPLE-SA-2004-05-21 Security Update 2004-05-24` e identifica os arquivos `SecUpd2004-05-24Jag.dmg` (Jaguar Client/Server) e `SecUpd2004-05-24Pan.dmg` (Panther Client/Server), além dos componentes HelpViewer e Terminal.
- [Apple Security Updates 2005–2007](https://support.apple.com/104190): 2005-001 e aplicativos independentes.
- [Apple TN2110](https://leopard-adc.pepas.com/technotes/tn2002/tn2110.html): J2SE 1.4.1, Java releases e versões dos runtimes.
- [macOS Info — builds](https://www.magnusviri.com/macos-info): referência secundária de builds; confrontar sempre com documentação específica do pacote.
- [CERT/CC VU#578798](https://kb.cert.org/vuls/id/578798): cópia da nota de segurança PGP sobre o Security Update 2004-05-24 para Jaguar e Panther.

### Panther 10.3

- [Apple Security Updates 2005–2007](https://support.apple.com/pt-br/104190): datas e destinos dos updates 2005–2007; explica a incorporação geral de updates de segurança por updates posteriores.
- [Apple Security content 2007-008](https://support.apple.com/pt-br/102496): conteúdo e versões de destino; importante para separar Panther 10.3.9 e Tiger 10.4.x.
- [Apple Security content AirPort 2006-001 / Security Update 2006-005](https://support.apple.com/en-au/104066): pré-requisitos AirPort; separa 2006-005 de 10.3.9 e o AirPort Update 2006-001 de builds 10.4.7.
- [Apple TN2110](https://leopard-adc.pepas.com/technotes/tn2002/tn2110.html): Java J2SE 1.3/1.4/5.0 e distinção Java Panther Update 5 versus Tiger Release 5.
- [Apple QuickTime 7.5 for Panther (DL54)](https://support.apple.com/kb/DL54): requer Mac OS X 10.3.9.
- [Apple TIL 2007-004 v1.1](https://savagetaylor.com/TIL/TA24704.html): AirPort no Panther 10.3.9 e correção Server 10.4.9.
- [Macs Only! — Safari 1.3.2](https://macsonly.com/article/2006/apple-released-safari-1-3-2-update-for-mac-os-x-10-3-x-panther): update separado que exige Safari 1.3.1.
- [Macworld — iTunes 7.7.1](https://www.macworld.com/article/191741/itunes-65.html): notícia contemporânea do lançamento; o requisito de sistema também foi conferido pelo material de pré-instalação histórico descrito na conversa.

## Fontes secundárias/arquivos consultados

- [Apple Wiki — iTunes compatibility](https://theapplewiki.com/wiki/ITunes): matriz secundária de compatibilidade; não substituir o pacote original.
- [Multi-Safari](https://michelf.ca/projects/multi-safari/): enumera versões Safari legadas disponíveis para Panther.
- [Mac OS X version/build list](https://www.magnusviri.com/macos-info): referência secundária de builds.
- Arquivos da biblioteca do projeto: `Planilha_Master_Updates_Mac_OS_X_10.0_a_10.5_PPC_Universal.xlsx`, `Ordem_instalacao_Mac_OS_X_10.0x_10.1x.xlsx`, `Analise_updates_Mac_OS_X_10.2_Jaguar.xlsx`, `Texto colado(4).txt` e `Texto colado(5).txt`.

## Limite de verificação

Esta edição consolida referências e a cadeia de decisões desta conversa. Não foram calculados hashes de cada DMG/PKG histórico nem feita auditoria binária de cada BOM/Distribution/receipt. Antes de instalar em hardware real, confirmar: nome exato do pacote, arquitetura PPC, edição Client, versão-alvo, pré-requisitos, recibo resultante e integridade do arquivo baixado.
