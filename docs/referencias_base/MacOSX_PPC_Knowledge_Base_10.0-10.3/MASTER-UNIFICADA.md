# MASTER UNIFICADA — Mac OS X PowerPC 10.0–10.3

> Documento combinado para pesquisa textual e leitura linear. As fichas individuais continuam sendo a fonte de edição por sistema.



---

<!-- INÍCIO: README.md -->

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


<!-- FIM: README.md -->


---

<!-- INÍCIO: 10.0-Cheetah.md -->

# 10.0 — MAC OS X CHEETAH

**Escopo:** Client · PowerPC · instalação limpa  
**Última versão geral:** Mac OS X 10.0.4  
**Status na conversa:** aba considerada fechada para a Master.

## 1. Identificação e builds

| Versão | Build | Tratamento |
|---|---:|---|
| Mac OS X 10.0 | `4K78` | Mídia-base Client. |
| Mac OS X 10.0.1 | `4L13` | Atualização intermediária. |
| Mac OS X 10.0.2 | `4P12` | Atualização intermediária. |
| Mac OS X 10.0.3 | `4P13` | Atualização intermediária. |
| Mac OS X 10.0.4 | `4Q12` | Build geral final do ramo. |
| 10.0.4 Quicksilver | `4R14` | Build OEM associado a Power Mac G4 Quicksilver; não é etapa pós-Combo. |
| 10.0.4 Dual 800 | `4S10` | Build OEM associado a Power Mac G4 Dual 800 MHz; não é etapa pós-Combo. |

As variantes OEM `4R14` e `4S10` devem ser registradas como builds de máquinas específicas, não como atualizações independentes para aplicar depois do Combo.

## 2. Inventário — sistema e segurança

| Pacote | Tipo / escopo | Decisão para instalação limpa |
|---|---|---|
| Mac OS X 10.0 Client PPC | Sistema-base, build `4K78` | **INSTALAR** |
| Mac OS X 10.0.1 | Sistema, build `4L13` | **PULAR — Combo 10.0.4** |
| Mac OS X 10.0.2 | Sistema, build `4P12` | **PULAR — Combo 10.0.4** |
| Mac OS X 10.0.3 | Sistema, build `4P13` | **PULAR — Combo 10.0.4** |
| Mac OS X 10.0.4 Update (delta) | Requer 10.0.3; build `4Q12` | **PULAR — usar Combined Update** |
| Mac OS X 10.0.4 Combined Update | Combo que atualiza 10.0.0–10.0.3 | **INSTALAR** |
| Security Update 10.0.1 — OpenSSH `2.3.0p1` | Correção associada ao 10.0.1 | **INCORPORADO NA SEQUÊNCIA 10.0.1/COMBO; NÃO REINSTALAR** |
| Security Update 10.0.2 — FTP File Globbing | Correção associada ao 10.0.2 | **INCORPORADO NA SEQUÊNCIA 10.0.2/COMBO; NÃO REINSTALAR** |
| Security Update 10.0.2 — NTP | Correção associada ao 10.0.2 | **INCORPORADO NA SEQUÊNCIA 10.0.2/COMBO; NÃO REINSTALAR** |
| Mac OS X 10.0.4 Server Update | Distribuição Server; inclui itens Server, como Samba | **EXCLUIR DA ROTA CLIENT** |

A TN2025 descreve mudanças de 10.0.1 a 10.0.4, mas alerta que não é uma lista exaustiva. O Combo 10.0.4 é a rota curta para 10.0.0–10.0.3; não instalar os deltas depois dele.

## 3. Atualizações independentes — aplicativos, runtimes e hardware

| Pacote | Categoria | Observação / pré-requisito | Decisão |
|---|---|---|---|
| Software Update 1.3.1 | Ferramenta de atualização | Histórico do caminho incremental para 10.0.1; não é requisito da rota manual direta para Combo 10.0.4. | **CONDICIONAL / ROTA HISTÓRICA** |
| Epson Printer Driver Update 1.0 | Driver | Somente para impressora Epson indicada no pacote. | **CONDICIONAL** |
| Epson Printer Driver Update 1.1 | Driver/revisão | Conferir modelo e instalador. | **CONDICIONAL** |
| Web Sharing Update 1.0 | Serviço Web / segurança | Atualiza Apache para 1.3.19, inclui `mod_hfs_apple`, OpenSSH 2.9p2 e correções associadas a `sudo`. É separado do Combo. | **INSTALAR SE UTILIZAR WEB SHARING** |
| Mac OS Runtime for Java 2.2.5 (MRJ) | Java do Classic | Runtime legado do Mac OS 9; não é o Java nativo do Mac OS X. | **CONDICIONAL — SOMENTE CLASSIC** |
| Java nativo J2SE 1.3.0 | Runtime do Mac OS X | Versão nativa do 10.0, distinta do J2SE 1.3.1 que acompanha o 10.1. | **JÁ INCLUÍDO** |
| QuickTime 5.0.2 | Multimídia | Pacote independente; instalar após 10.0.4, conforme requisitos do instalador. | **INSTALAR SE DESEJADO** |
| iTunes 1.1.1 for Mac OS X | Aplicativo | Não vinha pré-instalado na mídia 10.0 original. Gravação de CD exige 10.0.2 ou posterior; o Combo 10.0.4 satisfaz essa versão mínima. | **INSTALAR SE DESEJADO** |

### Correções de interpretação preservadas

1. O Java nativo do 10.0 é **J2SE 1.3.0**. O Java nativo 1.3.1 estreia no Mac OS X 10.1. Não misturar o MRJ 2.2.5 do Classic com o runtime Java do OS X.
2. MRJ 2.2.5 é tratado como complemento do ambiente Mac OS 9 Classic, não como atualização de Java nativo do Cheetah.
3. QuickTime 5.0.2 foi mantido como atualização independente válida para o Cheetah após o Combo 10.0.4.
4. iTunes 1.1.1 é um pacote separado; a capacidade de gravação de CD depende do suporte introduzido no sistema 10.0.2 ou posterior.

## 4. Matriz de substituição/incorporação

| Pacote anterior | Pacote posterior | Relação | Ação |
|---|---|---|---|
| 10.0.1 | 10.0.4 Combined Update | Atualização intermediária coberta pela Combo | PULAR |
| 10.0.2 | 10.0.4 Combined Update | Atualização intermediária coberta pela Combo | PULAR |
| 10.0.3 | 10.0.4 Combined Update | Atualização intermediária coberta pela Combo | PULAR |
| 10.0.4 delta | 10.0.4 Combined Update | Mesmo destino; usar variante Combo | PULAR delta |
| OpenSSH 2.3.0p1 | Sequência 10.0.1 + 10.0.4 Combo | Correção ligada à atualização intermediária | Não reinstalar |
| FTP File Globbing | Sequência 10.0.2 + 10.0.4 Combo | Correção ligada à atualização intermediária | Não reinstalar |
| NTP | Sequência 10.0.2 + 10.0.4 Combo | Correção ligada à atualização intermediária | Não reinstalar |
| Software Update 1.3.1 | 10.0.4 Combo | Ferramenta não equivalente ao Combo | Não é substituída, mas não é necessária na rota direta |
| Epson Driver Update | 10.0.4 Combo | Driver independente | Não é substituído |
| Web Sharing Update 1.0 | 10.0.4 Combo | Serviço independente | Não é substituído |
| MRJ 2.2.5 | 10.0.4 Combo | Runtime Classic independente | Não é substituído |

## 5. Rota recomendada — instalação limpa

1. Confirmar mídia **Mac OS X 10.0 Client PowerPC** e a variante correta.
2. Instalar Mac OS X 10.0 original; build esperado `4K78`.
3. Aplicar `Mac OS X 10.0.4 Combined Update` (arquivo histórico observado: `Mac_OS_X_10.0.4_UpdateCom.dmg.bin`).
4. Confirmar versão 10.0.4 e build `4Q12` (ou identificar separadamente build OEM, se for instalação de fábrica de modelo específico).
5. Não instalar 10.0.1, 10.0.2, 10.0.3 ou o delta 10.0.4 por cima do Combo.
6. Não instalar separadamente OpenSSH 2.3.0p1, FTP File Globbing ou NTP da sequência antiga.
7. Instalar Web Sharing Update 1.0 apenas se o serviço Web for necessário.
8. Instalar driver Epson somente se o modelo de impressora corresponder ao pacote.
9. Avaliar QuickTime 5.0.2 e iTunes 1.1.1 como aplicativos independentes.
10. Instalar MRJ 2.2.5 somente se houver ambiente Classic Mac OS 9 compatível.
11. Conferir versão, build, `/Library/Receipts` e funcionamento.

## 6. Rota histórica incremental (não recomendada para instalação limpa)

`10.0` → Software Update 1.3.1 (quando exigido pelo instalador incremental) → `10.0.1` → `10.0.2` → `10.0.3` → `10.0.4 Update` delta. Os drivers Epson e componentes independentes eram aplicados somente conforme os requisitos da máquina/uso. Essa trilha é documental e não substitui a rota direta pelo Combined Update.

## 7. Observação de mídia

Foi discutida uma possível limitação de certas mídias linguísticas/variante 2Z em relação ao atualizador 10.0.4. Tratar como **aviso de compatibilidade a verificar no disco e no README específico**, não como regra geral para todas as mídias 2Z.

## 8. Fontes e lastro

- Apple Technical Note [TN2025 — Mac OS X versions 10.0.1 through 10.0.4](https://leopard-adc.pepas.com/technotes/tn/tn2025.html).
- Apple [Security Updates Archive](https://support.apple.com/100).
- Apple Developer [TN2110 — Identifying Java on Mac OS X](https://leopard-adc.pepas.com/technotes/tn2002/tn2110.html), para distinguir J2SE 1.3.0 no 10.0 e 1.3.1 no 10.1.
- A rota Combo e os nomes dos pacotes foram também cotejados com o material histórico mantido na biblioteca do projeto e com os documentos contemporâneos listados em `FONTES-E-METODO.md`.

**Status documental:** fechado para integração na Master conforme a decisão consolidada na conversa. A TN2025 é expressamente não exaustiva; não declarar que todos os drivers e aplicativos lançados em 2001 foram localizados.


<!-- FIM: 10.0-Cheetah.md -->


---

<!-- INÍCIO: 10.1-Puma.md -->

# 10.1 — MAC OS X PUMA

**Escopo:** Client · PowerPC · instalação limpa  
**Versão final geral:** Mac OS X 10.1.5  
**Build final base:** `5S60`  
**Build após Networking Update 1.0:** `5S66`  
**Status na conversa:** aba considerada 100% fechada e validada para a Master.

## 1. Builds do sistema

| Versão | Build | Tratamento |
|---|---:|---|
| 10.1 | `5G64` | Mídia original Client. |
| 10.1.1 | `5M28` | Intermediário; dispensado pelo Combo. |
| 10.1.2 | `5P48` | Intermediário; dispensado pelo Combo. |
| 10.1.3 | `5Q45` | Intermediário; dispensado pelo Combo. |
| 10.1.4 | `5Q125` | Intermediário; dispensado pelo Combo. |
| 10.1.5 | `5S60` | Build final geral. |
| 10.1.5 + Networking Update 1.0 | `5S66` | Build associado ao Networking Update; não é uma nova versão pontual 10.1.6. |

## 2. Inventário — sistema e segurança

| Pacote | Categoria / alcance | Decisão definitiva |
|---|---|---|
| Mac OS X 10.1 original | Base Client PPC, `5G64` | **INSTALAR (BASE)** |
| Security Update 7-18-02 **for v10.1** (`SecUpd7-18-02_10.1.dmg`) | Pré-requisito específico do 10.1 original; atualiza o instalador/Software Update e corrige segurança | **INSTALAR ANTES DO COMBO** |
| Mac OS X Update Combo 10.1.5 | Combo final, build `5S60`; substitui 10.1.1–10.1.4 e incorpora o Security Update April 2002 | **INSTALAR** |
| Security Update 7-18-02 (variante genérica, sem `for v10.1`) | Variante de segurança para 10.1.1–10.1.5; atualiza Software Update Client para 1.4.7 | **INSTALAR APÓS O COMBO, ANTES DE OUTRAS ATUALIZAÇÕES** |
| Security Update July 2002 | Correções gerais, incluindo Apache/OpenSSH, conforme a cadeia histórica | **INCORPORADO PELO 2002-08-02 — NÃO INSTALAR SEPARADAMENTE** |
| Security Update 2002-08-02 | OpenSSL, mod_ssl, Sun RPC; incorpora a correção geral de julho de 2002 conforme a sequência contemporânea | **INSTALAR** |
| Security Update 2002-08-20 | Secure Transport / validação de certificados X.509 | **INSTALAR** |
| Networking Update 1.0 | Atualização independente de rede/serviços; exige 10.1.5; build associado `5S66` | **INSTALAR / CONDICIONAL AO USO** |
| Security Update 2004-01-26 (10.1.5 Client) | Corrige vulnerabilidade do Mail `CAN-2004-0085` | **INSTALAR SE UTILIZAR APPLE MAIL** |
| AirPort 2.0.4 for Mac OS X | Driver Wi-Fi; exige 10.1.5 e Networking Update 1.0 | **CONDICIONAL — HARDWARE AIRPORT** |

### As duas variantes 7-18-02 não são intercambiáveis

1. `Security Update 7-18-02 for v10.1` é o pacote exigido quando a origem é o Mac OS X 10.1 original (`5G64`). Deve preceder o Combo 10.1.5.
2. `Security Update 7-18-02` sem o sufixo é uma segunda distribuição, destinada às versões 10.1.1–10.1.5. Na rota consolidada, entra após o Combo e antes dos demais updates.
3. A conferência deve ser feita pelo **receipt próprio da variante exata**. O receipt do pacote `for v10.1` não prova que o pacote genérico foi instalado.

A TIL 88279 descreve a rota 10.1 original → `Security Update 7-18-02 for v10.1` → Combo 10.1.5. O quadro TIL 106713 distingue os pacotes e suas dependências.

### Security Update July 2002 versus Security Update 7-18-02

Não confundir o pacote geral de julho de 2002 com as duas variantes nomeadas `Security Update 7-18-02`. O primeiro é tratado nesta Master como incorporado pelo `Security Update 2002-08-02`; o segundo está relacionado ao Software Update Client/assinatura e tem posição própria na sequência do Puma.

## 3. Aplicativos, runtimes e hardware

| Pacote | Categoria | Dependência / observação | Decisão |
|---|---|---|---|
| Java nativo J2SE 1.3.1 | Runtime | Incluído no 10.1. | **JÁ INCLUÍDO** |
| Java 1.3.1 Update 1 | Runtime | Atualização independente; conferir requisitos e estado atual. | **CONDICIONAL** |
| QuickTime 6.3 | Multimídia | Versão anterior do ramo compatível. | **OPCIONAL / ANTECESSOR** |
| QuickTime 6.3.1 | Multimídia | Atualização válida para Mac OS X 10.1.5; não é exclusiva do Jaguar. | **INSTALAR SE DESEJADO — PREFERIR 6.3.1** |
| Internet Explorer 5.2.3 | Navegador | Compatível com Mac OS X 10.1.5 ou posterior; versão final identificada para o Puma. | **CONDICIONAL** |
| iTunes 2.0.4 for Mac OS X | Aplicativo | Requer 10.1.1 ou posterior e Security Update 7-18-02. | **CONDICIONAL** |
| iTunes 3.0 for Mac OS X | Aplicativo | Requer 10.1.4 ou posterior e Security Update 7-18-02. | **CONDICIONAL** |
| iPhoto 1.1.1 | Aplicativo | Requer 10.1.2 ou posterior e Security Update 7-18-02. | **CONDICIONAL** |
| Apple DVD Player 3.0.1 | Multimídia | Requer 10.1, Security Update 7-18-02 e 10.1.1 ou posterior. | **CONDICIONAL** |
| iPod Software 1.1 | Driver/utilitário | Para iPod compatível; requisitos próprios. | **CONDICIONAL** |
| Open Firmware Password 1.0.2 | Segurança/firmware | Requer Firmware 4.1.7 ou posterior e Mac OS X 10.1. | **CONDICIONAL** |
| Mac OS 9.2.2 Update | Classic | Atualiza sistema clássico, não o kernel do OS X. | **CONDICIONAL — CLASSIC** |
| Language Support Updates for 10.1.5 | Idiomas | Requer 10.1.5 e pré-requisitos da tabela Apple. | **CONDICIONAL** |

## 4. Matriz de incorporação e substituição

| Pacote anterior | Pacote posterior | Relação | Ação |
|---|---|---|---|
| 10.1.1–10.1.4 | 10.1.5 Combo | Atualizações intermediárias substituídas | PULAR na instalação limpa |
| Security Update April 2002 | 10.1.5 Combo | Incorporado/substituído, conforme quadro de update do Puma | Não reinstalar |
| 7-18-02 for v10.1 | 10.1.5 Combo | Pré-requisito, não deve ser omitido | Instalar antes |
| 7-18-02 genérico | Combo 10.1.5 | Variante independente para ramo 10.1.1–10.1.5 | Instalar após Combo e verificar receipt próprio |
| Security Update July 2002 | 2002-08-02 | Incorporado na sequência histórica de agosto | Não instalar separadamente |
| 2002-08-02 | 2004-01-26 (Puma) | Não incorporado; o 2004-01-26 é Mail-only | Manter 2002-08-02 |
| 2002-08-20 | 2004-01-26 (Puma) | Não incorporado; o 2004-01-26 é Mail-only | Manter 2002-08-20 |
| Networking Update 1.0 | 10.1.5 Combo | Pacote independente | Não é substituído |
| AirPort 2.0.4 | Networking Update 1.0 | Driver exige o Networking Update | Aplicar apenas com hardware compatível |

## 5. Rota recomendada — instalação limpa

1. Identificar mídia Mac OS X 10.1 Client PPC, build `5G64`.
2. Instalar Mac OS X 10.1 original.
3. Instalar `Security Update 7-18-02 for v10.1`.
4. Aplicar `Mac OS X Update Combo 10.1.5`; confirmar build `5S60`.
5. Conferir o receipt da variante genérica `Security Update 7-18-02`. Se estiver ausente, instalá-la **antes de qualquer outra atualização do Mac OS X**. Não aceitar o receipt `for v10.1` como substituto.
6. Aplicar `Security Update 2002-08-02`.
7. Aplicar `Security Update 2002-08-20`.
8. Instalar `Networking Update 1.0` se a máquina/uso exigir; conferir build associado `5S66`.
9. Instalar AirPort 2.0.4 somente quando o hardware AirPort estiver presente e o pré-requisito Networking Update estiver satisfeito.
10. Aplicar Security Update 2004-01-26 somente se utilizar Apple Mail e a variante Client 10.1.5 corresponder.
11. Instalar Java, QuickTime, iTunes, iPhoto, DVD Player, IE e itens Classic conforme necessidade e pré-requisitos.
12. Validar `sw_vers`, build, receipts e hardware.

## 6. Rota histórica incremental

A sequência intermediária 10.1.1 → 10.1.2 → 10.1.3 → 10.1.4 → 10.1.5 é preservada para reprodução histórica. Não é a rota preferida de instalação limpa; usar o pré-requisito 7-18-02 adequado e a Combo 10.1.5.

## 7. Fontes

- Apple TIL [Mac OS X 10.1: Cannot Install 10.1.5 (or other 10.1.x) Update](https://savagetaylor.com/TIL/TA27330.html) — artigo histórico 88279.
- Apple TIL [Mac OS X 10.1: Chart of Available Software Updates](https://savagetaylor.com/til/TA20693.html) — artigo histórico 106713 e dependências.
- Gerald W. Wilson, *Mac OS X on a Budget*, EuroBSDCon 2002, Tabela 7 — cadeia de agosto de 2002 e Networking Update (referência histórica mantida no material do projeto).
- Apple [Security Updates Archive](https://support.apple.com/100).
- Apple Developer [TN2110](https://leopard-adc.pepas.com/technotes/tn2002/tn2110.html) — Java 1.3.1 nativo no 10.1.

**Status documental:** fechado conforme a última decisão consolidada da conversa. A sequência genérica 7-18-02 depende da conferência do receipt da variante exata em uma instalação real.


<!-- FIM: 10.1-Puma.md -->


---

<!-- INÍCIO: 10.2-Jaguar.md -->

# 10.2 — MAC OS X JAGUAR

**Escopo:** Client · PowerPC · instalação limpa  
**Última versão geral:** Mac OS X 10.2.8  
**Status na conversa:** aba considerada fechada, com ramificação própria para G3/G4 e G5.

## 1. Arquitetura e builds — não misturar as rotas

| Cenário | Base | Destino | Decisão |
|---|---|---|---|
| G3/G4 Client PPC | Mac OS X 10.2 original, build `6C115` | 10.2.8 Combo Client PPC, build `6R73` | **ROTA PRINCIPAL** |
| Power Mac G5 inicial | 10.2.7 G5 build `6S80` | 10.2.8 G5 Update build `6S90` | **ROTA G5 ESPECÍFICA** |

Builds e pacotes que não devem ser confundidos:

- `6R73`: 10.2.8 Combo Client PPC, rota normal de instalação limpa G3/G4.
- `6R50`: build inicial de 10.2.8 Combo que foi substituído/retirado; não usar como referência final.
- `6R65`: pertence ao ramo 10.2.7 e não é o build do 10.2.8 Combo final.
- `6S80`: 10.2.7 G5.
- `6S90`: 10.2.8 G5 Update.

## 2. Inventário — sistema

| Pacote | Tipo | Aplicação / observação | Decisão |
|---|---|---|---|
| Mac OS X 10.2 original | Base | Build `6C115` (rota G3/G4) | **INSTALAR (G3/G4)** |
| 10.2.1 | Sistema | Intermediário | PULAR — COMBO |
| 10.2.2 | Sistema | Intermediário | PULAR — COMBO |
| 10.2.3 | Sistema | Intermediário | PULAR — COMBO |
| 10.2.4 | Sistema | Intermediário | PULAR — COMBO |
| 10.2.5 | Sistema | Intermediário | PULAR — COMBO |
| 10.2.6 | Sistema | Intermediário | PULAR — COMBO |
| 10.2.7 G5 | Base específica de hardware | G5 e modelos indicados; build `6S80` | **BASE APENAS G5** |
| 10.2.8 Combo Client PPC | Combo final G3/G4 | Usar build `6R73` | **INSTALAR (G3/G4)** |
| 10.2.8 Delta | Delta para estados intermediários compatíveis, notadamente 10.2.6/10.2.7 | Não é a rota de instalação limpa | **PULAR** |
| 10.2.8 G5 Update | Atualização específica do ramo G5 10.2.7 | Build `6S90` | **INSTALAR APENAS NA ROTA G5** |

## 3. Inventário — segurança Jaguar Client PPC

| Ordem lógica | Pacote | Escopo / observação | Decisão |
|---:|---|---|---|
| 1 | Security Update 2003-11-19 | OpenSSL, Mail, QuickTime for Java e componentes adicionais; posterior ao 10.2.8 Combo | **INSTALAR** |
| 2 | Security Update 2003-12-05 | Safari 1.0; patch específico de navegador | **PULAR se Safari 1.0.3 for instalado** |
| 3 | Security Update 2003-12-19 | Correções do Jaguar | **INCORPORADO PELO 2004-01-26** |
| 4 | Security Update 2004-01-26 | Incorpora 2003-12-19 na variante Jaguar correspondente | **PULAR se o posterior incorporador for aplicado** |
| 5 | Security Update 2004-02-23 | Disk Arbitration, IPSec, PPP e outros | **INSTALAR — MANTER SEPARADO** |
| 6 | Security Update 2004-04-05 | Incorpora 2004-01-26 e, por consequência, 2003-12-19, na cadeia Jaguar | **INCORPORADO PELO 2004-05-03** |
| 7 | Security Update 2004-05-03 | Incorpora 2004-04-05; cadeia Jaguar | **INSTALAR** |
| 8 | Security Update 2004-05-24 (`SecUpd2004-05-24Jag.dmg`) | HelpViewer (`CAN-2004-0486`) e Terminal (`CAN-2004-0485`); pacote Client Jaguar distinto | **INSTALAR — CLIENT JAG** |
| 9 | Security Update 2004-06-07 | LaunchServices e DiskImageMounter | **INSTALAR** |
| 10 | Security Update 2004-08-09 | libpng | **INSTALAR** |
| 11 | Security Update 2004-09-07 | CoreFoundation, IPSec, Kerberos, OpenSSH, PPP, rsync, Safari e tcpdump; excluir componentes Server-only | **INSTALAR — VARIANTE CLIENT** |
| 12 | Security Update 2004-09-16 | iChat AV 2.0 / iChat 1.0.1 | **CONDICIONAL — iCHAT** |
| 13 | Security Update 2004-09-30 | Inclui componentes relacionados a CUPS e QuickTime no ramo Jaguar | **INSTALAR — CLIENT** |
| 14 | Security Update 2004-12-02 | Apache 1.3 / Web Sharing e Terminal; separar pacote Client `SecUpd2004-12-02Jag` de Server `...Srvr` | **INSTALAR — CLIENT JAG** |
| 15 | Security Update 2005-001 Client | Corrige componentes como ColorSync, PHP, Mail, OpenSSL, Personal File Sharing e outros | **INSTALAR — CLIENT PPC** |

### Matriz de incorporação do Jaguar

| Pacote anterior | Posterior | Relação | Decisão |
|---|---|---|---|
| 2003-12-19 | 2004-01-26 | Incorporação declarada para Jaguar | Não duplicar se posterior aplicado |
| 2004-01-26 | 2004-04-05 | Incorporação declarada para Jaguar | Não duplicar se posterior aplicado |
| 2004-04-05 | 2004-05-03 | Incorporação declarada para Jaguar | Não duplicar se posterior aplicado |
| 2004-02-23 | 2004-04-05 / 2004-05-03 | Não presumir incorporação para Client | Manter como etapa independente |
| 2004-05-24Jag | 2004-06-07 | Pacote Jaguar Client separado; o boletim 2004-05-24 corrige HelpViewer e Terminal | Instalar `SecUpd2004-05-24Jag.dmg` entre 2004-05-03 e 2004-06-07; não confundir com 2004-05-03 nem com a variante Panther `Pan` |
| 2004-06-07 | 2004-09-07 | Não presumir incorporação | Instalar separadamente |
| 2004-08-09 | 2004-09-07 | Não presumir incorporação de libpng | Instalar separadamente |
| 2004-09-07 | 2004-09-30 / 2004-12-02 | Não presumir incorporação total | Manter pacotes Client conforme escopo |

## 4. Aplicativos, runtimes e hardware

| Pacote | Categoria | Observação | Decisão |
|---|---|---|---|
| Java nativo 1.4.1 | Runtime | Jaguar estreia J2SE 1.4.1; também conserva J2SE 1.3.1 | **JÁ INCLUÍDO** |
| Java 1.4.1 Update 1 | Runtime | Atualização principal para Jaguar; também atualiza o runtime J2SE 1.3.1 | **INSTALAR** |
| QuickTime 6.3 | Multimídia | Versão intermediária | PULAR — versão posterior |
| QuickTime 6.5.1 | Multimídia | Versão intermediária | PULAR — versão posterior |
| QuickTime 6.5.2 / 6.5.3 | Multimídia | Ramo final do QuickTime para Jaguar 10.2.8 | **INSTALAR — PREFERIR 6.5.3** |
| QuickTime 6.4 Update for Java 2.0 | Componente | Requer QuickTime 6.5.x e Java 1.4.1, conforme estado do sistema | **CONDICIONAL** |
| Safari 1.0 | Navegador | Não vinha pré-instalado em algumas mídias Jaguar discutidas | **INSTALAR COMO BASE, SE AUSENTE** |
| Safari 1.0.3 Update | Navegador | Atualização final Safari para 10.2.8; substitui o patch 2003-12-05 | **INSTALAR APÓS SAFARI 1.0** |
| Bluetooth Software 1.3.3 | Driver | Base Bluetooth | **CONDICIONAL — HARDWARE BT** |
| Bluetooth Update 1.3.4 | Driver | Atualização sobre 1.3.3 | **CONDICIONAL — HARDWARE BT** |
| iCal 1.5.5 | Aplicativo | Calendário | **CONDICIONAL** |
| iSync 1.5 | Aplicativo | Sincronização | **CONDICIONAL** |
| iSync Security Update 2005-004 | Segurança de aplicativo | Específico para iSync 1.5 | **CONDICIONAL — SE ISYNC 1.5** |
| Apple Remote Desktop Client 1.2.4 / versão Client posterior compatível | Administração | Conferir versão do Client e requisitos | **CONDICIONAL** |
| Graphics Driver Update 1.0 | Driver gráfico | Apenas modelos ATI/NVIDIA cobertos pelo pacote | **CONDICIONAL** |
| NVIDIA FCode Flasher 1.1 | Firmware | Apenas ROMs/modelos indicados | **CONDICIONAL — HARDWARE** |
| CHUD Tools 3.5.2 | Ferramentas de desenvolvedor | Ferramentas de hardware/desempenho | **CONDICIONAL** |
| iPod Driver 3.1 / iPod Updater | Driver/firmware | Somente iPod e hardware compatível | **CONDICIONAL** |

## 5. Rota recomendada — instalação limpa

### Rota G3/G4 Client PPC

1. Confirmar arquitetura e mídia Client PPC.
2. Instalar 10.2 original, build `6C115`.
3. Instalar 10.2.8 Combo Client PPC, build final `6R73`.
4. Não instalar 10.2.1–10.2.6 nem o Delta 10.2.8 na rota limpa.
5. Instalar Safari 1.0, se ausente, e Safari 1.0.3 Update.
6. Instalar QuickTime 6.5.3 e Java 1.4.1 Update 1.
7. Instalar Security Update 2003-11-19.
8. Instalar Security Update 2004-02-23 (mantê-lo separado; não presumir incorporação).
9. Instalar Security Update 2004-05-03 (incorpora a cadeia 2003-12-19 → 2004-01-26 → 2004-04-05 para Jaguar).
10. Instalar Security Update 2004-05-24 Jaguar Client (`SecUpd2004-05-24Jag.dmg`), para HelpViewer e Terminal.
11. Instalar Security Update 2004-06-07 (LaunchServices e DiskImageMounter).
12. Instalar Security Update 2004-08-09 (libpng).
13. Instalar Security Update 2004-09-07, usando somente conteúdo Client aplicável; Safari 1.0.3 já deve estar presente.
14. Instalar Security Update 2004-09-30 (Client).
15. Instalar Security Update 2004-12-02 (Client Jaguar, `SecUpd2004-12-02Jag`; não usar Srvr).
16. Instalar Security Update 2005-001 Client.
17. Instalar 2004-09-16 iChat somente se a versão de iChat correspondente existir.
18. Instalar Bluetooth, drivers gráficos, CHUD, iPod, iSync e ARD apenas conforme hardware/uso.
19. Conferir versão 10.2.8, build `6R73` e `/Library/Receipts`.

### Rota G5

1. Confirmar que o Mac é um modelo abrangido pela distribuição G5.
2. Instalar a base 10.2.7 G5, build `6S80`.
3. Aplicar 10.2.8 G5 Update, build `6S90`.
4. Aplicar a cadeia de segurança Jaguar Client PPC pertinente a 10.2.8, verificando a variante Client no pacote.

## 6. Fontes e ressalvas

- Apple [Security Updates 2003–2005](https://support.apple.com/101682) e [Security Updates 2005–2007](https://support.apple.com/104190).
- Apple TIL [Mac OS X 10.2: Chart of Available Software Updates](https://support.apple.com/downloads) (documento histórico; confirmar requisitos no README de cada pacote).
- Apple Developer [TN2110 — Java on Mac OS X](https://leopard-adc.pepas.com/technotes/tn2002/tn2110.html).
- Builds e variantes G5 foram cotejados com histórico técnico contemporâneo; ver também [macOS Info](https://www.magnusviri.com/macos-info) e registros históricos do projeto.

**Status documental:** fechado conforme a conversa. O principal risco prático restante em qualquer instalação real é selecionar por engano um pacote Server, um Delta ou uma distribuição G5 incompatível com a máquina.


<!-- FIM: 10.2-Jaguar.md -->


---

<!-- INÍCIO: 10.3-Panther.md -->

# 10.3 — MAC OS X PANTHER

**Escopo:** Client · PowerPC · instalação limpa  
**Versão final geral:** Mac OS X 10.3.9  
**Build final:** `7W98` · Darwin 7.9  
**Último Security Update para Panther listado pela Apple:** `2007-008` (14/11/2007).  
**Status desta edição:** cadeia documental consolidada; aplicabilidade binária continua condicionada à seleção do pacote Client PPC correto.

## 1. Builds do sistema

| Versão | Build | Darwin | Tratamento |
|---|---:|---:|---|
| 10.3 original Client | `7B85` | 7.0 | Base |
| 10.3.1 | `7C107` | 7.1 | Intermediário |
| 10.3.2 | `7D24` (há referências a `7D28` em mídia revisada) | 7.2 | Intermediário; conferir mídia |
| 10.3.3 | `7F44` | 7.3 | Intermediário |
| 10.3.4 | `7H63` | 7.4 | Intermediário |
| 10.3.5 | `7M34` | 7.5 | Intermediário |
| 10.3.6 | `7R28` | 7.6 | Intermediário |
| 10.3.7 | `7S215` | 7.7 | Intermediário |
| 10.3.8 | `7U16` | 7.8 | Intermediário |
| 10.3.9 | `7W98` | 7.9 | Final geral |

A mídia Client original é `7B85`; não confundir com a distribuição Server. O destino da rota é `7W98`.

## 2. Rota principal do sistema

| Pacote | Tipo | Cobertura | Decisão |
|---|---|---|---|
| Mac OS X 10.3 Client PPC | Base | Build `7B85` | **INSTALAR** |
| Mac OS X 10.3.1–10.3.8 | Updates intermediários | Versões sucessivas do Panther | **PULAR NA INSTALAÇÃO LIMPA** |
| Mac OS X 10.3.9 Combo Update (Client PPC) | Combo final | Atualiza Panther 10.3–10.3.8 para 10.3.9, build `7W98` | **INSTALAR** |
| Mac OS X 10.3.9 Server Update | Server | Não é a distribuição Client | **EXCLUIR** |

A instalação limpa deve usar a Combo 10.3.9 apropriada ao Client PPC. Não instalar sequencialmente 10.3.1 a 10.3.8.

## 3. Security Updates anteriores ao Combo 10.3.9

A Apple descreve que Security Updates para Mac OS X geralmente são incorporados na atualização de software seguinte. O Combo 10.3.9 foi lançado para 10.3–10.3.8 em abril de 2005, depois de 2005-001 e 2005-003. O 10.3.8 já declarava incorporar as correções de 2005-001. Na instalação limpa pelo Combo 10.3.9, não repetir os patches gerais de sistema anteriores à Combo.

| Pacote | Relação/observação histórica | Decisão na rota limpa |
|---|---|---|
| Security Update 2003-12-19 | Parte da cadeia anterior; incorporado por 2004-01-26 no ramo Panther | PULAR — Combo final |
| Security Update 2004-01-26 | Variante Panther 10.3.2; não inferir incorporação sem o README/Distribution exato da variante Client | PULAR — Combo final |
| Security Update 2004-02-23 | Patch Panther anterior ao 10.3.9; não inferir incorporação por 2004-04-05 ou 2004-05-03 isoladamente | PULAR na rota limpa pelo Combo; preservar relação histórica sem falsa equivalência |
| Security Update 2004-04-05 | A cadeia Panther posterior incorpora 2004-01-26 | PULAR — Combo final |
| Security Update 2004-05-03 | O 10.3.4 inclui as correções 2004-04-05/2004-05-03 | PULAR — Combo final |
| Security Update 2004-05-24 | HelpViewer; pacote distinto da atualização 2004-05-03 | PULAR na rota limpa pelo Combo; manter em rota histórica |
| Security Update 2004-06-07 | LaunchServices e DiskImageMounter, para 10.3.4 | PULAR na rota limpa pelo Combo; manter em inventário histórico |
| Security Update 2004-08-09 | libpng | PULAR na rota limpa pelo Combo; manter em inventário histórico |
| Security Update 2004-09-07 | CoreFoundation, IPSec, Kerberos, OpenSSH, PPP, rsync, Safari e tcpdump, conforme variante | PULAR na rota limpa pelo Combo; manter em inventário histórico |
| Security Update 2004-09-16 | Atualização específica iChat; tratar como aplicativo independente se aplicável | **CONDICIONAL — iCHAT** |
| Security Update 2004-09-30 | Componentes do Panther 10.3.5, inclusive componentes de segurança de apps/sistema | PULAR na rota limpa pelo Combo; manter em inventário histórico |
| Security Update 2004-12-02 | Apache 1.3 e outros componentes, com escopo Client/Server distinto | PULAR na rota limpa pelo Combo; manter em inventário histórico |
| Security Update 2005-001 | 10.3.7; correções incluídas no 10.3.8 | **INCORPORADO** |
| Security Update 2005-003 | 10.3.8; lançado antes do 10.3.9 Combo | **COBERTO PELA ROTA 10.3.9 COMBO** |

**Nota metodológica:** não transferir automaticamente para Panther as notas de incorporação de Jaguar. A conclusão operacional para a instalação limpa é que a Combo 10.3.9 substitui o encadeamento anterior do sistema; a matriz histórica mantém a relação pacote a pacote apenas quando há documentação suficiente.

## 4. Security Updates posteriores ao 10.3.9 — sistema Client

A Apple distribuiu variantes Client e Server. Selecionar a variante Panther Client — identificadores de arquivo podem incluir `Pan` ou `10.3.9Client` — e excluir `Srvr`. A verificação final deve conferir README/Distribution, arquitetura PPC e receipts, não apenas o nome do DMG.

### 4.1 Ano 2005

| Pacote | Destino / escopo | Decisão para 10.3.9 Client |
|---|---|---|
| Security Update 2005-001 | 10.3.7/10.2.8; incorporado no 10.3.8 | **PULAR — INCORPORADO** |
| Security Update 2005-002 | Java 1.4.2, não patch geral do sistema | **CONDICIONAL — JAVA 1.4.2** |
| Security Update 2005-003 | 10.3.8; antes da Combo 10.3.9 | **PULAR — COBERTO PELA COMBO 10.3.9** |
| Security Update 2005-004 | iSync 1.5 | **CONDICIONAL — iSYNC 1.5** |
| Security Update 2005-005 | 10.3.9 Client/Server | **INSTALAR — CLIENT** |
| Security Update 2005-006 | 10.3.9 Client/Server e 10.4.1 | **INSTALAR — CLIENT** |
| Security Update 2005-007 | 10.3.9 | **INSTALAR — CLIENT** |
| Security Update 2005-008 | 10.3.9 | **INSTALAR — CLIENT** |
| Java Security Update (13/09/2005) | Java do Mac OS X 10.3.9 | **CONDICIONAL — JAVA** |
| Security Update 2005-009 | 10.3.9 | **INSTALAR — CLIENT** |

### 4.2 Ano 2006

| Pacote | Destino / escopo | Decisão |
|---|---|---|
| Security Update 2006-001 | 10.3.9 Client/Server e 10.4.5 | **INSTALAR — CLIENT** |
| Security Update 2006-002 | 10.3.9 e 10.4.5 | **INSTALAR — CLIENT** |
| Security Update 2006-003 | 10.3.9 e 10.4.6 | **INSTALAR — CLIENT** |
| Security Update 2006-004 | 10.3.9 e 10.4.7 | **INSTALAR — CLIENT** |
| Security Update 2006-005 | 10.3.9 e 10.4.7; vulnerabilidade no driver AirPort | **INSTALAR — CLIENT; conferir ramo AirPort** |
| Security Update 2006-006 | 10.3.9 e 10.4.8 | **INSTALAR — CLIENT** |
| Security Update 2006-007 | 10.3.9 e 10.4.8 | **INSTALAR — CLIENT** |
| Security Update 2006-008 | 10.4.8 | **EXCLUIR — NÃO É PANTHER** |

**AirPort / 2006-005 — distinção fundamental:** para Panther 10.3.9, o pacote relevante é `Security Update 2006-005`. O `AirPort Update 2006-001` manual destina-se a Mac OS X 10.4.7 em builds específicos. Se o 2006-005 não aparecer no Software Update de uma máquina 10.3.9, a Apple orienta instalar `AirPort 4.2` e `AirPort Extreme Driver Update 2005-001`. A nota Apple afirma que apenas um dos dois pacotes (AirPort Update 2006-001 ou Security Update 2006-005) é necessário para a configuração a que se destina.

A data do 2006-001 aparece com inconsistência em uma linha do arquivo de suporte Apple; notícia contemporânea de 01/03/2006 confirma a publicação em 1º de março. A ordem por número do Security Update permanece 2006-001, 002, 003, etc.

### 4.3 Ano 2007

| Pacote | Destino / escopo | Decisão |
|---|---|---|
| Security Update 2007-001 | QuickTime 7.1.3; atualização de componente | **CONDICIONAL / SUPERADO POR QT POSTERIOR** |
| Security Update 2007-002 | 10.3.9 e 10.4.8 | **INSTALAR — CLIENT** |
| Security Update 2007-003 | 10.3.9 e 10.4.9 | **INSTALAR — CLIENT** |
| Security Update 2007-004 original | 10.3.9 e 10.4.9 | **PULAR — SUBSTITUÍDO PELA v1.1** |
| Security Update 2007-004 v1.1 | 10.3.9 e 10.4.9 | **INSTALAR — CLIENT** |
| Security Update 2007-005 | 10.3.9 e 10.4.9 | **INSTALAR — CLIENT** |
| Security Update 2007-006 | 10.3.9 e 10.4.9 ou posterior | **INSTALAR — CLIENT** |
| Security Update 2007-007 | 10.3.9 e 10.4.10 | **INCORPORADO PELO 2007-008** |
| Security Update 2007-008 | 10.3.9 Client/Server | **INSTALAR POR ÚLTIMO — CLIENT** |
| Security Update 2007-009 / v1.1 | 10.4.11 e 10.5.1 | **EXCLUIR — NÃO É PANTHER** |

#### 2007-004 versus 2007-004 v1.1

A revisão `v1.1` contém o conteúdo do pacote inicial e uma correção adicional para a perda de conexão AirPort após despertar do repouso, afetando Panther 10.3.9 que recebeu o 2007-004 inicial. A nota também descreve uma correção FTPServer específica do Mac OS X Server 10.4.9. Para uma instalação limpa Panther, usar somente a revisão v1.1. Não atribuir ao Panther todas as regressões de AFP/WebDAV/FTP relatadas em notas de cobertura genéricas; separar o problema específico de AirPort do ajuste Server.

#### 2007-008

É o último Security Update listado para Mac OS X 10.3.9, lançado em 14/11/2007. A atualização incorpora 2007-007. A nota de conteúdo de segurança lista vários componentes; algumas correções Safari/WebCore/WebKit explicitamente se aplicam apenas ao Mac OS X 10.4.x. Não afirmar que o `2007-008` atualiza Safari 1.3.2 no Panther.

## 5. Java no Panther — correção essencial

O Panther tem runtime Java 1.3.1 e 1.4.1 nativo. A sequência de Java 1.4.2 do Panther continua depois de `Java 1.4.2 Update 2` e `Security Update 2005-002`:

| Pacote / release | Resultado indicado pela TN2110 | Tratamento |
|---|---|---|
| Java 1.4.2 | `1.4.2_03` | Base opcional para Panther; instalar conforme o requisito do app |
| Java 1.4.2 Update 1 | `1.4.2_05` | Atualização incremental |
| Java 1.4.2 Update 2 | `1.4.2_05` (runtime `...141.3`) | Exige Mac OS X 10.3.4 ou posterior |
| Security Update 2005-002 | `1.4.2_05` (runtime `...141.4`) | Segurança específica do Java 1.4.2 |
| Java Security Update (4.0) | `1.4.2_09` | Atualização posterior disponível para Panther 10.3.9 |
| Java for Mac OS X 10.3 Update 5 | `1.4.2_12` | Atualização 5 do ramo Java 1.4.2 no Panther |

**Não confundir:** `Java for Mac OS X 10.3 Update 5` é Java **1.4.2 Update 5** (Panther). `Java for Mac OS X 10.4 Release 5` é J2SE 5.0 (Tiger). O número 5 aparece em linhas distintas da TN2110, mas não representa o mesmo runtime. O Panther não recebe J2SE 5.0.

A ordem real deve respeitar o estado instalado e os requisitos de cada pacote; não instalar novamente um release já presente. A TN2110 registra a versão/runtime resultante de cada release e é a autoridade principal para essa distinção.

## 6. Aplicativos, navegador e multimídia

| Pacote | Categoria | Requisito / observação | Decisão |
|---|---|---|---|
| Safari 1.3 | Navegador | Versão incluída/associada ao ramo 10.3.9 | Base |
| Safari 1.3.1 | Navegador | Pré-requisito para Safari 1.3.2 | **INSTALAR SE NECESSÁRIO** |
| Safari 1.3.2 Update | Navegador | Atualização independente final identificada para Panther; requer Safari 1.3.1 | **INSTALAR / CONDICIONAL** |
| QuickTime 7.0.x a 7.3.1 | Multimídia | Linha de atualizações posteriores ao 10.3.9 | Atualizar pelo instalador correspondente; não aplicar deltas sem requisito |
| QuickTime 7.5 for Panther | Multimídia | Requer Mac OS X 10.3.9; pacote próprio Panther, lançado em 09/06/2008 | **PREFERIR COMO VERSÃO FINAL DO QUICKTIME NO PANTHER** |
| iTunes 7.7.1 | Aplicativo | Requer Mac OS X 10.3.9; 256 MB RAM; QuickTime 7.1.6 ou posterior; versão final identificada para Panther | **INSTALAR APÓS QUICKTIME 7.5, SE DESEJADO** |
| iTunes 8.x | Aplicativo | Exige Tiger ou posterior | **EXCLUIR — NÃO É PANTHER** |
| iPhoto 6.0.6 | Aplicativo | Compatível com 10.3.9 e 10.4.3 ou posterior | **CONDICIONAL** |
| iCal 1.5.5 | Calendário | Compatibilidade do ramo Panther | **CONDICIONAL** |
| iSync 1.5 | Sincronização | Relacionado ao Security Update 2005-004 | **CONDICIONAL** |
| iChat AV | Comunicação | Security Update 2004-09-16 é específico do app e da versão | **CONDICIONAL** |
| AirPort 4.2 | Driver Wi-Fi | Necessário em determinadas máquinas Panther para que 2006-005 seja oferecido | **CONDICIONAL — HARDWARE** |
| AirPort Extreme Driver Update 2005-001 | Driver Wi-Fi | Complemento em cenário de 2006-005 não oferecido | **CONDICIONAL — HARDWARE** |
| X11 for Mac OS X | Ambiente gráfico | Componente independente | **CONDICIONAL** |
| Apple Remote Desktop Client | Administração | Verificar versão e requisitos do Client | **CONDICIONAL** |

### Ordem Safari / Security Update 2007-008

Safari 1.3.2 é um updater independente do Panther e requer Safari 1.3.1. Não há base suficiente para dizer que 2007-008 o exige ou o instala. As correções Safari/WebCore/WebKit listadas no conteúdo de 2007-008 com alvo explícito 10.4.x não devem ser atribuídas ao Panther 10.3.9.

### Ordem QuickTime / iTunes

Instalar primeiro QuickTime 7.5 for Panther. Depois instalar iTunes 7.7.1. Essa ordem satisfaz o requisito de iTunes por QuickTime 7.1.6 ou posterior. A última versão final do QuickTime compatível com Panther identificada nesta conversa é 7.5.

## 7. Matriz de incorporação e substituição — Panther

| Pacote | Posterior | Relação | Decisão |
|---|---|---|---|
| 10.3.1–10.3.8 | 10.3.9 Combo | Atualizações de sistema substituídas | PULAR |
| Security Update 2005-001 | 10.3.8 | Correções incorporadas explicitamente | PULAR no 10.3.8/10.3.9 |
| Security Update 2005-003 | 10.3.9 Combo | Pacote anterior à Combo | PULAR na rota limpa |
| Security Update 2005-002 | Java 1.4.2 Update | Runtime independente | Não é substituído pelo Combo |
| Security Update 2005-004 | iSync 1.5 | App independente | Não é substituído pelo Combo |
| Security Update 2007-004 | 2007-004 v1.1 | A revisão contém o pacote original + correção | Usar somente v1.1 na instalação limpa |
| Security Update 2007-007 | 2007-008 | Incorporação declarada/contemporânea | PULAR se 2007-008 instalado |
| Safari 1.3.1 | Safari 1.3.2 | Pré-requisito explícito | Instalar 1.3.1 antes de 1.3.2 |
| QuickTime 7.1.6 ou anterior | QuickTime 7.5 Panther | Atualização posterior do app | Instalar QT 7.5 como destino final |
| iTunes 7.7.1 | QuickTime 7.5 | iTunes depende de QT 7.1.6+ | Instalar iTunes depois do QT |

## 8. Rota de instalação — ordem prática

### A. Núcleo do sistema

1. Confirmar mídia Mac OS X 10.3 Client PPC, build `7B85`.
2. Instalar Mac OS X 10.3.
3. Instalar `Mac OS X 10.3.9 Combo Update` da variante Client PPC.
4. Confirmar 10.3.9, build `7W98`.
5. Não reinstalar 10.3.1–10.3.8 nem Security Updates de sistema anteriores já cobertos pela Combo.

### B. Segurança do sistema posterior ao 10.3.9

6. Security Update 2005-005 Client.
7. Security Update 2005-006 Client.
8. Security Update 2005-007 Client.
9. Security Update 2005-008 Client.
10. Security Update 2005-009 Client.
11. Security Update 2006-001 Client.
12. Security Update 2006-002 Client.
13. Security Update 2006-003 Client.
14. Security Update 2006-004 Client.
15. Para Wi-Fi aplicável: conferir AirPort 4.2 e AirPort Extreme Driver Update 2005-001; então instalar Security Update 2006-005 Client. O 2006-005 é a variante adequada para 10.3.9; não usar a distribuição manual AirPort Update 2006-001 que se destina a builds específicos de Tiger 10.4.7.
16. Security Update 2006-006 Client.
17. Security Update 2006-007 Client.
18. Security Update 2007-002 Client.
19. Security Update 2007-003 Client.
20. Security Update 2007-004 v1.1 Client (pular o original 2007-004).
21. Security Update 2007-005 Client.
22. Security Update 2007-006 Client.
23. Security Update 2007-008 Client (incorpora 2007-007).

### C. Atualizações independentes

24. Atualizar Safari pela cadeia Safari 1.3.1 → Safari 1.3.2, se desejado/necessário. Não considerar Safari 1.3.2 como componente obrigatório do 2007-008.
25. Instalar QuickTime 7.5 for Panther.
26. Instalar iTunes 7.7.1 depois do QuickTime.
27. Instalar Java 1.4.2 Update e Java Security Updates conforme o runtime presente e os receipts; considerar Java Security Update (4.0) e Java for Mac OS X 10.3 Update 5.
28. Instalar iPhoto 6.0.6, iCal, iSync, iChat, X11, ARD e drivers apenas conforme uso e requisitos.
29. Conferir `sw_vers`, build, `/Library/Receipts`, versão Java (`java -version`), Safari, QuickTime e iTunes.

## 9. Fontes principais

- Apple [Security Updates 2005–2007](https://support.apple.com/pt-br/104190) — catálogo oficial de produtos/datas e regra geral de incorporação.
- Apple [Security content: Mac OS X 10.4.11 and Security Update 2007-008](https://support.apple.com/pt-br/102496) — identifica escopo Panther 10.3.9 em entradas individuais; Safari/WebCore/WebKit listados ali são geralmente explicitamente 10.4.x, não Panther.
- Apple [Security content: AirPort Update 2006-001 and Security Update 2006-005](https://support.apple.com/en-au/104066) — diferencia AirPort Update 2006-001 (Tiger builds) de Security Update 2006-005 (Panther 10.3.9), e documenta AirPort 4.2 + AirPort Extreme Driver Update 2005-001.
- Apple Developer [TN2110 — Identifying Java on Mac OS X](https://leopard-adc.pepas.com/technotes/tn2002/tn2110.html) — distingue Java 1.4.2 Update 5 no Panther e J2SE 5.0 Release 5 no Tiger.
- Apple [QuickTime 7.5 for Panther](https://support.apple.com/kb/DL54) — requisito Mac OS X 10.3.9.
- Apple Security Update 2007-004 v1.1, artigo histórico [TIL TA24704](https://savagetaylor.com/TIL/TA24704.html).
- Safari 1.3.2: anúncio/nota histórica [Macs Only!](https://macsonly.com/article/2006/apple-released-safari-1-3-2-update-for-mac-os-x-10-3-x-panther), que registra requisito Safari 1.3.1.
- iTunes 7.7.1: documentação contemporânea [Macworld](https://www.macworld.com/article/191741/itunes-65.html) e requisitos reportados no instalador; ver também o [arquivo histórico da Apple](https://support.apple.com/pt-br/104190) para a linha iTunes compatível com Panther.

**Status documental:** cadeia consolidada nesta edição. A classificação Client/PPC deve sempre ser confirmada no README/Distribution do arquivo instalado. As fontes de segurança confirmam que Panther tem pacotes de segurança posteriores até 2007-008; não se deve confundir aplicativos/Java/QuickTime com updates do kernel do sistema.


<!-- FIM: 10.3-Panther.md -->


---

<!-- INÍCIO: HISTORICO-DECISOES.md -->

# Histórico de decisões e correções

Este arquivo evita que conclusões antigas e corrigidas sejam reintroduzidas em futuras versões da Master.

## 10.0 — Cheetah

| Tema | Informação antiga/ambígua | Decisão prevalente |
|---|---|---|
| Java | MRJ 2.2.5 inicialmente apareceu como runtime independente sem separar Classic. | J2SE 1.3.0 é o Java nativo do 10.0. MRJ 2.2.5 pertence ao Mac OS 9 Classic. J2SE 1.3.1 estreia no 10.1. |
| QuickTime | QT 5.0.2 ficou como validar/condicional. | QT 5.0.2 é atualização independente válida após o Combo 10.0.4. |
| iTunes | Nome genérico iTunes para Mac OS X. | Identificar `iTunes 1.1.1 for Mac OS X`; não vinha pré-instalado na mídia 10.0 original; gravação de CD requer 10.0.2+. |
| Combo | Deltas foram listados individualmente. | Rota direta base 4K78 → 10.0.4 Combined Update 4Q12; não aplicar 10.0.1–10.0.3 depois. |
| Builds OEM | 4R14 e 4S10 poderiam ser tratados como updates. | São builds associados a máquinas específicas; não são pacotes pós-Combo. |

## 10.1 — Puma

| Tema | Informação antiga/ambígua | Decisão prevalente |
|---|---|---|
| 7-18-02 | Duas variantes podiam ser confundidas. | `for v10.1` é pré-requisito do 10.1 original; a variante genérica 10.1.1–10.1.5 é pacote separado e deve ser instalada após o Combo, antes de outros updates, salvo receipt próprio presente. |
| Receipt | Um receipt poderia ser aceito como prova para as duas variantes. | Verificar o receipt específico; receipt `for v10.1` não substitui o da variante genérica. |
| July 2002 | Inicialmente indicada para instalar separadamente. | Security Update July 2002 é tratado como incorporado pelo 2002-08-02, segundo a Tabela 7 de Gerald W. Wilson; manter registro histórico, não instalar separadamente. |
| QuickTime 6.3.1 | Houve sugestão de excluir como Jaguar-only. | Correção: QT 6.3.1 é válido para Mac OS X 10.1.5 Puma; preferir 6.3.1 sobre 6.3. |
| 2004-01-26 | Poderia ser entendido como patch geral. | Variante Puma 10.1.5 corrige exclusivamente Apple Mail (`CAN-2004-0085`). |
| Networking Update | Build e pré-requisitos podiam ser misturados com 10.1.5 puro. | Networking Update 1.0 é independente; build associado 5S66; AirPort 2.0.4 exige 10.1.5 + Networking Update 1.0. |
| IE | Versão do navegador não especificada. | IE 5.2.3 é a última versão identificada como compatível com 10.1.5+. |

## 10.2 — Jaguar

| Tema | Informação antiga/ambígua | Decisão prevalente |
|---|---|---|
| G3/G4 versus G5 | Uma única rota 10.2.8 poderia ser aplicada a todos. | G3/G4: 10.2 build 6C115 → 10.2.8 Combo Client PPC 6R73. G5: 10.2.7 G5 6S80 → 10.2.8 G5 Update 6S90. |
| Build Combo | 6R50/6R65 poderiam ser usados como versão final. | 6R73 é o build Combo final usado na rota G3/G4; 6R50 é revisão inicial retirada; 6R65 pertence ao 10.2.7. |
| Security 2004-02-23 | Poderia ser dado como incluído no 2004-04-05/05-03 por analogia. | Manter 2004-02-23 independente; não inferir incorporação sem evidência específica Jaguar Client. |
| Security 2004-05-03 | Pode parecer que incorpora toda a cadeia anterior. | Incorpora 2004-04-05, que incorpora 2004-01-26; isso não elimina 2004-02-23. |
| Security 2004-05-24 Jaguar | Estava pendente/não explicitado na rota fechada. | Incluir como pacote Client separado `SecUpd2004-05-24Jag.dmg`, corrigindo HelpViewer (`CAN-2004-0486`) e Terminal (`CAN-2004-0485`); a nota PGP reproduzida pelo CERT/CC identifica variantes Jaguar e Panther. |
| Security Updates Panther pré-10.3.9 | O CSV inicial registrava principalmente os patches pós-Combo. | Adicionados ao inventário estruturado os boletins de 2003-12-19 a 2004-12-02, mantendo-os como históricos pré-Combo e separando o 2004-09-16 iChat como condicional. A rota limpa continua base 10.3 + Combo 10.3.9. |
| Security 2004-06-07, 08-09, 09-30 e 12-02 | Ficaram como VALIDAR. | Na auditoria posterior, foram classificados como pacotes Client independentes aplicáveis à rota Jaguar 10.2.8, além do 2005-001. |
| 2004-12-02 | Pacote Server poderia entrar na instalação Client. | Usar `SecUpd2004-12-02Jag` para Client; excluir `...Srvr`. |
| QuickTime/Safari/Java | Versões do Panther/Tiger poderiam ser transplantadas. | Jaguar: QuickTime 6.5.3, Safari 1.0.3, Java 1.4.1 Update 1. QuickTime for Java é componente separado/condicional. |

## 10.3 — Panther

| Tema | Informação antiga/ambígua | Decisão prevalente |
|---|---|---|
| 10.3.9 Combo | Segurança anterior poderia ser instalada novamente uma a uma. | Rota limpa: 10.3 Client → 10.3.9 Combo `7W98`; pular updates de sistema anteriores cobertos pela Combo. Aplicativos/Java independentes permanecem separados. |
| Client/Server | Sufixo do pacote poderia ser ignorado. | Selecionar variantes Panther Client (`Pan` / `10.3.9Client`) e excluir `Srvr`; conferir README/Distribution e arquitetura. |
| 2007-004 | Pacote inicial poderia ser recomendado. | Na instalação limpa Panther, usar `2007-004 v1.1`; não instalar o original. Correção adicional importante: AirPort no Client 10.3.9; a correção FTPServer descrita na nota é Server 10.4.9. |
| 2007-008 | Safari/WebKit podia ser atribuído ao Panther por listagem combinada. | 2007-008 é o último patch Panther e incorpora 2007-007. Safari/WebCore/WebKit citados com destino explícito 10.4.x não são atribuídos ao Panther. |
| AirPort 2006 | AirPort Update 2006-001 podia ser confundido com Security Update 2006-005. | Panther 10.3.9 usa Security Update 2006-005. AirPort Update 2006-001 manual destina-se a builds específicos Tiger 10.4.7. Para 10.3.9, AirPort 4.2 + AirPort Extreme Driver Update 2005-001 podem ser necessários para o 2006-005 aparecer. |
| Java Update 5 | Poderia ser declarado Tiger-only por causa do nome “Release 5”. | TN2110 lista `Java for Mac OS X 10.3 Update 5`, Java 1.4.2_12, no Panther. Não confundir com J2SE 5.0 Release 5 do Tiger. |
| Java security | A cadeia poderia terminar no 2005-002. | TN2110 lista Java Security Update (4.0) e Panther Update 5 além do Java 1.4.2 Update 2 / SU 2005-002. |
| Safari 1.3.2 | Poderia ser tratado como parte/condição do 2007-008. | Safari 1.3.2 é update independente que requer Safari 1.3.1; não declarar que o 2007-008 o instala ou exige. |
| QuickTime | 7.5 podia ser confundido com versão Tiger/Leopard. | Existe QuickTime 7.5 específico para Panther, exigindo 10.3.9. |
| iTunes 7.7.1 | Podia ser descartado por exigir Tiger. | iTunes 7.7.1 é compatível com Panther 10.3.9; instalar depois de QuickTime 7.5 (requisito de QT 7.1.6+). |

## Alterações feitas nesta edição

- Separadas as quatro rotas em arquivos próprios.
- Normalizadas as decisões por sistema, não por mera ordem cronológica.
- Corrigido o Java do Panther com a TN2110.
- Corrigida a interpretação de Safari/WebKit no Security Update 2007-008.
- Diferenciados AirPort Update 2006-001 e Security Update 2006-005.
- Preservadas as incertezas de instaladores que não passaram por inspeção binária nesta etapa.


<!-- FIM: HISTORICO-DECISOES.md -->


---

<!-- INÍCIO: FONTES-E-METODO.md -->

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


<!-- FIM: FONTES-E-METODO.md -->


---

<!-- INÍCIO: PRESERVACAO.md -->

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


<!-- FIM: PRESERVACAO.md -->


---

<!-- INÍCIO: CHANGELOG.md -->

# Changelog

## 1.0.0 — 23/12/2026

- Criadas fichas separadas Cheetah 10.0, Puma 10.1, Jaguar 10.2 e Panther 10.3.
- Incorporadas as rotas principais e históricas discutidas na conversa.
- Preservadas as distinções Client/Server, PPC/G5 e dependências de hardware.
- Corrigido o quadro Java do Panther conforme Apple TN2110: Java Security Update (4.0) e Java 1.4.2 Update 5 também pertencem ao ramo 10.3; não confundir com J2SE 5.0 Release 5 do Tiger.
- Corrigida a interpretação do Security Update 2007-008: não atribuir automaticamente ao Panther as correções Safari/WebKit listadas com destino 10.4.x.
- Separados AirPort Update 2006-001 (builds específicos Tiger 10.4.7) e Security Update 2006-005 (inclui Panther 10.3.9).
- Mantida a revisão 2007-004 v1.1 como pacote Panther a usar na instalação limpa.
- Registradas as decisões anteriores substituídas em `HISTORICO-DECISOES.md`.
- Incluído o Security Update 2004-05-24 Jaguar Client (`SecUpd2004-05-24Jag.dmg`) na rota entre 2004-05-03 e 2004-06-07, com evidência CERT/CC da nota PGP Apple.
- Ampliado o CSV/JSON/SQLite com os boletins Panther de segurança anteriores ao 10.3.9, sem confundi-los com os pacotes posteriores ao Combo.
- Incluídos modelos de manifesto/registro e verificadores de SHA-256 para macOS/Linux e Windows.
- Criados CSV, JSON, SQLite, hashes e pacotes ZIP/TAR.GZ.


### Complemento de preservação — pacote final

- Adicionada `MASTER-UNIFICADA.md` para leitura e pesquisa integral em um único arquivo.
- Adicionada `ROTAS-INSTALACAO.csv`, exportada do SQLite, para consulta tabular das sequências.
- Adicionado `CONSULTAS-UTEIS.sql` com consultas de exemplo ao banco relacional.
- Regenerados manifesto, checksums e arquivos ZIP/TAR.GZ após as novas inclusões.


<!-- FIM: CHANGELOG.md -->
