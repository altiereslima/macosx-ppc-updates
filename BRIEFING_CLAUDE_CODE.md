# Briefing Técnico para Claude Code — Mac OS X PPC Updates (10.0 a 10.5)

## 1. Contexto do Projeto
Este repositório (`E:\mac2`) é o **Banco de Conhecimento e Baixador Oficial de Updates do Mac OS X 10.0 Cheetah a 10.5 Leopard (Client PowerPC / Universal)**, projeto conjunto de **Altieres** e **Willen**.

O objetivo imediato do Willen é **baixar todos os instaladores oficiais disponíveis diretamente dos servidores da Apple (`download.info.apple.com`, `swcdn.apple.com`, `appldnld.apple.com`) no Mac atual dele antes que a Apple os retire do ar**, já salvando tudo em **pastas organizadas em português** (por versão do Mac OS X e por tipo de pacote), usando um **aplicativo Python com interface gráfica simples**.

---

## 2. Mapa Atual do Repositório (`E:\mac2`)

| Caminho | Papel | Status Atual |
|---|---|---|
| `catalog/10.0_cheetah.yaml` .. `catalog/10.5_leopard.yaml` | **Fonte de verdade principal** da rota limpa (10.0–10.5). | Contém **49 links oficiais Apple `OK_200` verificados ao vivo** (`1` no 10.0, `1` no 10.1, `1` no 10.2, `13` no 10.3, `18` no 10.4, `15` no 10.5). |
| `output/catalogo_swcdn_ppc_10.1_a_10.5_verificado.csv` | **Fonte de verdade dos extras SWCDN** (filtrada PPC/Universal Client 10.1–10.5). | **228 links oficiais `swcdn.apple.com` verificados ao vivo (`OK_200`)** com `Tamanho_Bytes` real (já removidos 55 pós-10.5, 68 Intel/falsos Universal, 33 Server e 9 FCP/FCE 404). |
| `docs/catalogo_definitivo_perfeito.csv` | CSV bruto original recebido do Willen (393 linhas). | **Somente referência** (contém Intel, Server e 10.6+; NÃO usar sem filtro). |
| `docs/referencias_willen/MacOSX_PPC_Knowledge_Base_10.0-10.3/` | Base documental de 10.0–10.3 produzida pelo Willen (138 itens, 4 MDs, `BASE-DE-DADOS.json`, `HISTORICO-DECISOES.md`, `ROTAS-INSTALACAO.csv`). | **0 links de download**; excelente para enriquecer metadados, builds e Security Updates granulares de 10.0–10.3. |
| `output/Planilha_Master_Mac_OS_X_10.0_a_10.5.xlsx` | Planilha Master consolidada (9 abas, 0 erros). | Mantida em sincronia com os catálogos. |
| `scripts/download_catalog.py` | Downloader CLI atual (suporta retomada `Range`, checagem HTML e SHA-256). | Referência funcional para reaproveitar a lógica de download seguro. |

---

## 3. Regras Invioláveis (LEIA ANTES DE EDITAR)

1. **NÃO APAGUE** `catalog/*.yaml`, `output/catalogo_swcdn_ppc_10.1_a_10.5_verificado.csv` nem `docs/`. Gere a base unificada **a partir deles** para permitir auditoria e zero perda de links verificados.
2. **NÃO INVENTE, ADIVINHE OU MODIFIQUE URLs.** Todo link `OK_200` deve ser copiado verbatim dos YAMLs ou do `output/catalogo_swcdn_ppc_10.1_a_10.5_verificado.csv`. Itens documentais sem link devem ficar com `url: null` e `status_link: "PENDENTE_BUSCA"`.
3. **ESCOPO ESTRITO: Mac OS X 10.0 a 10.5 — Client PowerPC / Universal.**
   - **Proibido incluir:** Mac OS X Server (`Srvr`, `Server`, `Xserve`, `7B86`), Intel-only (incluindo os 5 falsos `Universal` já identificados: `SecUpd2009-005Intel.tar`, `VoiceOverMacIntel.tar`, `MacBookAppSupportUpdate.tar`, `BMC.tar`, `MiniDPVGAFirmwareUpdate.pkg`) e pacotes exclusivos de `10.6+`.
4. **Corrigir divergência conhecida do JSON do Willen:** em `docs/referencias_willen/.../BASE-DE-DADOS.json`, `Security Update July 2002` (10.1 Puma) está como `INSTALAR`, mas o próprio `HISTORICO-DECISOES.md` confirma que foi incorporado pelo `2002-08-02` e **não deve ser instalado separadamente**. Classificar como `PULAR — SUBSTITUÍDO`.
5. **Enum fechado de `decisao`:** use exclusivamente um destes 6 valores:
   - `INSTALAR`
   - `PULAR — COMBO`
   - `PULAR — SUBSTITUÍDO`
   - `CONDICIONAL`
   - `HISTÓRICO`
   - `EXCLUIR — SERVER`

---

## 4. Tarefas a Executar

### Tarefa 1 — Consolidar Base Unificada (`output/catalogo_unificado.json` e `output/catalogo_unificado.csv`)
Crie um script reprodutível `scripts/build_unified_catalog.py` que leia:
1. Os 6 arquivos `catalog/10.*_*.yaml` (prioridade máxima de metadados e links).
2. `output/catalogo_swcdn_ppc_10.1_a_10.5_verificado.csv` (adicionando os extras `OK_200` que ainda não existam nos YAMLs, sem duplicar por URL ou por `(ID, arquivo)`, atribuindo `decisao: "CONDICIONAL"` para extras opcionais como iLife, iWork, Pro Apps, Firmware, Impressoras).
3. `docs/referencias_willen/MacOSX_PPC_Knowledge_Base_10.0-10.3/BASE-DE-DADOS.json` (adicionando apenas os itens documentais de 10.0–10.3 que ainda não existam nos YAMLs, sem sobrescrever links `OK_200`, e corrigindo `Security Update July 2002` para `PULAR — SUBSTITUÍDO`).

Cada registro no `output/catalogo_unificado.json` deve ter:
- `id`, `os_codigo` (`10.0`..`10.5`), `os_nome` (`10.0 Cheetah`..`10.5 Leopard`)
- `pasta_sistema` e `pasta_categoria` (em português, seguindo a árvore abaixo)
- `categoria`, `nome_oficial`, `arquivo_esperado`, `versao`, `arquitetura`
- `decisao`, `ordem_rota_limpa`, `pre_requisitos`, `substituido_por`
- `fonte_url`, `status_link`, `tamanho_bytes`, `origem` (`yaml_core`, `swcdn_verificado`, `kb_willen_10_0_10_3`), `notas`

### Tarefa 2 — Criar App Python com Interface Gráfica Fácil para macOS Atual (e Windows)
Crie `app/baixador_macosx_ppc.py` e um lançador de duplo-clique para macOS (`Baixar_Updates_MacOSX.command`, com shebang `#!/usr/bin/env bash` chamando `python3` no diretório do script).

**Requisitos técnicos do app:**
- **Zero dependências externas obrigatórias:** usar biblioteca padrão do Python 3 (`tkinter`, `tkinter.ttk`, `urllib.request`, `threading`, `queue`, `hashlib`, `json`, `csv`, `pathlib`) para abrir instantaneamente no macOS moderno (Apple Silicon / Intel) e no Windows 11.
- **Interface 100% em Português do Brasil**, limpa e intuitiva para usuário não técnico:
  1. Seletor da **pasta de destino** (padrão: `~/Downloads/Mac_OS_X_PPC_Updates` no Mac ou `E:\mac2\raw_downloads\organizado` se rodar no repo).
  2. Checkboxes por **versão do Mac OS X** (`10.0 Cheetah` até `10.5 Leopard`) + checkboxes por **categoria** (`Sistema e Combos`, `Segurança`, `Java e Runtimes`, `Aplicativos`, `Drivers e Firmwares`, `iLife / iWork / Pro Apps`, `Impressoras`).
  3. **Perfis de seleção rápida (1 clique):**
     - `Só Rota Limpa Obrigatória (INSTALAR)`
     - `Sistema + Segurança + Apps Principais`
     - `Tudo Disponível (Todos os OK_200)`
  4. **Resumo dinâmico antes de baixar:** quantidade de arquivos disponíveis (`OK_200`), tamanho total estimado (MB/GB) e quantos itens da seleção ainda estão sem link (`PENDENTE_BUSCA`).
  5. **Download em thread separada (UI nunca trava):**
     - Barra de progresso do arquivo atual + barra de progresso geral.
     - Botão **Iniciar Download**, **Pausar/Cancelar** e **Abrir Pasta de Destino**.
     - Retomada automática via HTTP `Range` usando arquivo temporário `.part`.
     - Pular automaticamente arquivos já existentes com o tamanho esperado (`tamanho_bytes`).
     - Proteção anti-HTML: rejeitar se o servidor devolver `text/html` em vez de binário.
     - Calcular **SHA-256** de cada arquivo baixado e gravar na pasta de destino: `RELATORIO_DOWNLOADS.csv` e `CHECKSUMS.sha256`.
  6. Suportar execução via CLI com `--dry-run` (ex.: `python3 app/baixador_macosx_ppc.py --dry-run`) para validação automatizada sem abrir janela nem baixar arquivos.

**Estrutura obrigatória das pastas de destino (em português, sem acentos/espaços problemáticos nos nomes de diretório):**
```text
<Pasta_Destino>/
├── 01_10.0_Cheetah/
│   ├── 01_Sistema_e_Combos/
│   ├── 02_Seguranca/
│   ├── 03_Java_e_Runtimes/
│   ├── 04_Aplicativos/
│   ├── 05_Drivers_e_Firmwares/
│   ├── 06_iLife_iWork_ProApps/
│   └── 07_Impressoras/
├── 02_10.1_Puma/
├── 03_10.2_Jaguar/
├── 04_10.3_Panther/
├── 05_10.4_Tiger/
└── 06_10.5_Leopard/
```
*(Criar apenas as subpastas que efetivamente receberem arquivos baixados.)*

### Tarefa 3 — Testes e Relatório Final
Antes de concluir:
1. Rode `scripts/build_unified_catalog.py` e verifique que:
   - Todos os **49 links `OK_200`** dos 6 YAMLs estão preservados.
   - Nenhum link `OK_200` do CSV SWCDN verificado foi perdido (sem duplicar URLs).
   - Zero pacotes Intel-only, Server ou pós-10.5 entraram.
   - `Security Update July 2002` (10.1) está como `PULAR — SUBSTITUÍDO`.
2. Rode `python app/baixador_macosx_ppc.py --dry-run` e valide a contagem de arquivos, pastas de destino e tamanho total.
3. Atualize o `README.md` com instruções curtas em português de como o Willen abre o app no Mac.
4. Deixe o repositório limpo (sem arquivos temporários fora de `raw_downloads/`) e informe um resumo objetivo do que foi criado/validado para a auditoria final.

---

## 5. Próxima Etapa — Backlog de Nomes Descobertos (Auditoria Rodadas 1–3)

Foi adicionada a auditoria consolidada de nomes oficiais de updates PowerPC (`10.0` a `10.5`) ainda ausentes do catálogo de 352 itens (incluindo pré-requisitos críticos de 10.0–10.1, Classic/CarbonLib, Xcode 1.0–3.1.4, CHUD até 4.6.2, SDKs, iWork '09 até 9.0.5, AppleWorks 6.2.9, QuickTime Broadcaster/Reinstallers, Boot ROMs PPC, Impressoras Leopard, Camera RAW 1.0.1–2.7, ProKit 5.1 e alertas de escopo):

- **Arquivos de referência para a Etapa 2:**
  - `docs/auditoria_nomes_descobertos.md` (auditoria consolidada das Rodadas 1–3 + alertas de escopo)
  - `docs/etapa2_links_prioridade_alta.md` (links verbatim, IDs oficiais, correções, mirrors e checksums dos 17 itens de Prioridade Alta)
  - `docs/etapa2_links_prioridade_media.md` (12 links Apple CDN de Boot ROMs PPC, 7 páginas Apple Support de periféricos/impressoras 1.1 e mirrors verificados)
  - `docs/etapa2_links_prioridade_historica.md` (QuickTime Broadcaster/Reinstallers/ProRes, `DL355`, iPod Updaters `106624`/`106553`, iWork '09 `9.0.1`–`9.0.4` com alerta do `DL1097`, Dev Tools/Xcode históricos, CHUD `3.0.1` e FireWire SDK `26`)
- **Atenção:** Não adicionar itens sem verificação ao vivo de URL (`OK_200` + checagem anti-HTML + tamanho real), mantendo intactos os 352 registros atuais e os testes em `tests/`.
