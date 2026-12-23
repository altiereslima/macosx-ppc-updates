# Banco de Conhecimento e Planilha Master — Mac OS X 10.0 a 10.5 (Client PowerPC)

Repositório técnico para catalogar, auditar e documentar a **rota oficial de instalação limpa** de todas as gerações PowerPC do Mac OS X (**10.0 Cheetah** até **10.5 Leopard**, exclusivamente **Client**).

---

## Estrutura do Projeto

```text
E:\MAC\
├── docs\              # Guias de rota limpa em Markdown (10.0_Cheetah.md a 10.5_Leopard.md)
├── catalog\           # Base estruturada em YAML por versão (fonte da verdade da planilha)
├── scripts\           # Scripts Python de auditoria local (.dmg/.pkg/.bom) e geração do Excel
├── inventory\         # Relatórios JSON gerados pelo scanner local (hashes SHA-256 e metadados)
├── output\            # Planilha Master gerada (Planilha_Master_Mac_OS_X_10.0_a_10.5.xlsx)
├── raw_downloads\     # Acervo local de instaladores originais (ignorado pelo Git — somente leitura)
└── work\              # Área temporária de extração durante auditorias (ignorado pelo Git)
```

---

## Princípios Técnicos do Projeto

1. **Apenas Client PowerPC (nunca Server na rota limpa):** pacotes Server (ex.: sufixo `Srvr`, build `7B86` no Panther) ou Intel-only (ex.: `8S2167` no Tiger) devem ser marcados como `EXCLUIR — SERVER` sem apagar o arquivo local.
2. **Sem misturar gerações do Mac OS X:** cada versão tem seus próprios updates, runtimes e limites de aplicativos (ex.: `Security Update 2006-008`, `Java Release 5–9` e `QuickTime 7.5.5/7.6.4` pertencem ao **10.4 Tiger**, não ao **10.3 Panther**).
3. **Combo Update vs. Security Updates posteriores:**
   - **10.0 a 10.3:** o Combo final consolida updates anteriores, mas os Security Updates pós-Combo costumam ser **não cumulativos** (salvo incorporações expressas como `2007-007` → `2007-008` no Panther ou `2003-12-19..2004-04-05` → `2004-05-03` no Jaguar).
   - **10.4 Tiger (`10.4.11`) e 10.5 Leopard (`10.5.8`):** os Security Updates finais de sistema (`2009-005 PPC` no Tiger e `2011-004` no Leopard) são **cumulativos**.
4. **Atenção à ordem de instalação e revisões retiradas:**
   - Instalar opcionais da mídia original (como `X11User.pkg`) **antes** do Combo Update.
   - Evitar builds retirados por regressão (`10.2.8` build `6R50` → usar `6R73`; `Security Update 2007-004` no Panther → usar `v1.1`).
   - No Tiger (`10.4.11`), a cadeia `Java for Mac OS X 10.4` é **incremental** (`Release 5 → 6 → 7 → 8 → 9`).
5. **Nunca inventar links de download:** todo link deve ser validado (`OK_200`) ou permanecer como `PENDENTE_BUSCA` indicando fontes de preservação (Macintosh Garden, Macintosh Repository, Internet Archive e catálogos `.sucatalog` para 10.4+).
6. **Somente leitura no acervo original:** nunca renomear, mover ou modificar os arquivos colocados em `raw_downloads\`.

---

## Rótulos Fechados da Coluna `decisao`

Todos os arquivos em `catalog\*.yaml` e na Planilha Master usam exclusivamente estes 6 rótulos:

| Rótulo | Significado |
| :--- | :--- |
| `INSTALAR` | Obrigatório ou recomendado na rota limpa principal |
| `PULAR — COMBO` | Consolidado pelo Combo Update final daquela versão |
| `PULAR — SUBSTITUÍDO` | Incorporado por pacote posterior, revisão `v1.1` ou versão completa maior |
| `CONDICIONAL` | Aplicativo, runtime ou driver dependente de uso ou hardware (ex.: AirPort, Classic, Java) |
| `HISTÓRICO` | Build OEM de fábrica, mídia revisada ou projeto não oficial |
| `EXCLUIR — SERVER` | Pacote de Mac OS X Server (ou variante Intel incompatível) |

---

## Como Contribuir

1. **Revisar ou ajustar rotas limpas:** edite o guia correspondente em `docs\10.x_*.md` e reflita a alteração no catálogo estruturado em `catalog\10.x_*.yaml`.
2. **Adicionar links validados:** ao confirmar um link funcional (`HTTP 200`), preencha `fonte_url` e mude `status_link` para `OK_200` (ou `ARQUIVO_PRESERVACAO` para espelhos de preservação) no `.yaml` correspondente.
3. **Auditar instaladores reais localmente:** copie os `.dmg`, `.pkg` ou `.iso` para `raw_downloads\` (pasta ignorada pelo Git) e execute os scripts em `scripts\` para extrair `SHA-256`, `Info.plist`, `InstallationCheck`, `VolumeCheck`, `ReadMe` e `Archive.bom`.

---

## Pontos em Aberto para Auditoria nos Pacotes Reais

Quando os instaladores chegarem em `raw_downloads\`, validar diretamente nos metadados internos:
- **10.3 Panther:** sobreposição real via `.bom` dos Security Updates `2005-005` a `2007-006`, relação entre `QuickTime 7.5` e `Security Update 2007-001`, e requisitos reais (`InstallationCheck` / `VolumeCheck`) do `iTunes 7.7.1`.
- **10.2 Jaguar:** confirmação da sobreposição entre `Security Update 2003-12-05` e `Safari 1.0.3`.
- **10.5 Leopard:** validação da compatibilidade/bloqueio do `Leopard Security Update 2012-003` em hardware PowerPC.
