# Handoff — onde o trabalho parou (24/12/2026)

Este arquivo é para quem continuar o projeto em outra sessão ou outra conta. Leia antes o `BRIEFING_CLAUDE_CODE.md` (regras do projeto). A seção 5 dele aponta para os quatro arquivos `docs/auditoria_nomes_descobertos.md` e `docs/etapa2_links_prioridade_*.md`.

> **Atualização (24/12/2026, branch `etapa-2-catalogo`):** as seções 2.2, 2.4 e 2.6 foram aplicadas, e a decisão da seção 4 foi incluir os firmwares do Mac OS 9 e o Xcode como `CONDICIONAL`. Entraram 14 itens: os 9 firmwares (6 em `10.0_cheetah.yaml`, 2 no 10.3 e 1 no 10.4, com link oficial da Apple), o iWork 9.0.5, 9.0.4 e 9.0.3 (10.5) e o Xcode 2.5 (10.4) e 3.1.4 (10.5), estes cinco por mirror do Archive.org com o SHA-1 conferido. Os dois firmwares do G5 da seção 2.4 foram corrigidos a partir dos `.dist` da Apple, conferidos de novo. O catálogo tem agora 366 registros, com 310 downloads (14,85 GB). Seguem abertos os itens 2 a 4 da seção 5.

## 1. Estado do repositório

Tudo desta rodada está na branch **`ver-o-que-instalar`**, no pull request nº 2 (<https://github.com/altiereslima/macosx-ppc-updates/pull/2>), ainda **não mesclado** no `main`. Para continuar, use essa branch (`git fetch origin && git switch ver-o-que-instalar`). Sobre `main` (`2326c1f`), ela traz:

| Arquivo | O que é |
| :--- | :--- |
| `app/rota_limpa.py` (novo) | Função **Ver o Que Instalar**: abre os pacotes baixados (só leitura) e gera `O_QUE_INSTALAR.html/.csv/.json` com a ordem de instalação e o que pular. |
| `tests/test_rota_limpa.py` (novo) | 21 testes da função acima; 1 deles usa a rede (`TESTES_REDE=1`). |
| `app/baixador_macosx_ppc.py` | Botão **Ver o Que Instalar**, opção `--analisar`, e nomes simples nos perfis (**Só o Essencial**, **Tudo Disponível**) e no resumo. |
| `README.md` | Seção "Ver o que instalar (e o que pular)" e os nomes novos dos perfis. |
| `BRIEFING_CLAUDE_CODE.md` + 4 arquivos `docs/auditoria_*` e `docs/etapa2_*` | Escritos por outra sessão: backlog de nomes descobertos para a Etapa 2. |
| `docs/HANDOFF_ETAPA2.md` | Este arquivo. |

Validação feita no fim desta rodada (Windows, Python 3.12):
- `python -B -m unittest discover -s tests`: 52 testes OK, 5 pulados (rede ou Mac).
- `TESTES_REDE=1 python -B -m unittest discover -s tests -p "test_rota_limpa.py" -k TestPacotesReais`: OK.
- `python app/baixador_macosx_ppc.py --dry-run`: 41 / 107 / 296 arquivos nos três perfis (2,08 / 5,08 / 12,66 GB).

Ainda não testado num Mac de verdade: o caminho `hdiutil`/`pkgutil` da função Ver o Que Instalar. Os testes do GitHub (macOS e Windows) só rodam no `main` e em pull requests: confira o resultado na aba *Checks* do pull request nº 2. É o primeiro teste da função no Mac.

## 2. Etapa 2 — o que já foi conferido ao vivo

Critério usado, o mesmo do `scripts/verify_apple_links.py`: HTTP 200 no HEAD, conteúdo que não é HTML, servidor final na Apple e `Content-Length`. Só HEAD e dois trechos de 512 bytes; nenhum arquivo foi baixado inteiro.

### 2.1 O backlog estava errado nestes pontos (já estão no catálogo)

- **Java for Mac OS X 10.3 Update 5**: já é `10.3-rt-java-10.3-u5` (OK_200, mesmo link).
- **Daylight Saving Time Update (Panther)**: já é `10.3-sys-dst-2007` (mirror do Archive.org).
- **Digital Camera RAW Compatibility Update 2.7**: já é `10.5-sys-raw-camera-2.7` (OK_200).
- **Wireless Mouse Software Update 1.0**: já é `10.5-drv-wireless-mouse-1.0` (OK_200).

### 2.2 Links oficiais da Apple aprovados e ainda fora do catálogo (9)

Firmwares do Power Mac G5. A identidade foi confirmada pela data na URL e por notícias da época (MacRumors, MacDailyNews, TidBITS e Engadget).

| Firmware | URL (verificada) | Bytes | Proposta |
| :--- | :--- | ---: | :--- |
| Power Mac G5 Firmware Update 5.1.4 (dez/2003, G5 2003) | `https://download.info.apple.com/Mac_OS_X/061-0869.20031215.5g5G3/G5FirmwareUpdate.dmg` | 1.941.554 | 10.3, `CONDICIONAL` (firmwares mais novos podem dispensá-lo; o atualizador avisa) |
| Power Mac G5 (Late 2004) Firmware Update 1.0 para 10.3.9 (nov/2005, só o G5 1.8 GHz single, PowerMac9,1) | `https://download.info.apple.com/Mac_OS_X/061-2212.20051114.pmg539/PMG5FirmwareUpdate10.3.dmg` | 656.192 | 10.3, `CONDICIONAL` (no Panther é o firmware final desse modelo) |
| Power Mac G5 (Late 2004) Firmware Update 1.0 para 10.4.3 (nov/2005) | `https://download.info.apple.com/Mac_OS_X/061-2196.20051114.PMg543/PMG5FirmwareUpdate10.4.dmg` | 504.372 | 10.4, `PULAR — SUBSTITUÍDO` por `10.4-fw-pmg5-10.4` (v1.1) |

Firmwares da era Mac OS 9 (rodam no Mac OS 9 antes de instalar o Mac OS X). A identidade está confirmada: o cabeçalho MacBinary de cada arquivo traz o nome com a versão (ex.: `iMac FWUpdate 4.1.9.smi`, tipo `APPL`).

| Firmware (modelo segundo o backlog) | URL (verificada) | Bytes |
| :--- | :--- | ---: |
| Power Mac G4 (AGP) Firmware 4.2.8 | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/Power_Mac_G4/G4_FW_Update_4.2.8.smi.bin` | 1.293.312 |
| Power Mac G4 Cube Firmware 4.1.9 | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/G4_Cube/G4_Cube_FWUpdate_4.1.9.smi.bin` | 1.303.424 |
| iMac (Slot Loading) Firmware 4.1.9 | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/iMac/iMac_FWUpdate_4.1.9.smi.bin` | 1.296.640 |
| iMac (Tray Loading) Firmware Update 1.2 | `https://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/iMac/iMac_FirmwareUpdate_1.2.smi.bin` | 1.087.488 |
| iBook Firmware 4.1.7 | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/iBook/iBook_FWUpdate_4.1.7.smi.bin` | 1.097.216 |
| PowerBook (G4 Titanium) Firmware 4.2.9 | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/PowerBook/PBook_FWUpdate_4.2.9.smi.bin` | 1.213.824 |

Proposta para os 6: `Drivers e Firmwares`, `CONDICIONAL` (só para aquele modelo), na pasta do 10.0 ou do 10.1. Nota: "rodar no Mac OS 9; o atualizador confere o modelo".

### 2.3 Links aprovados que repetem itens já existentes (não incluir)

Os metadados `.dist` da própria Apple mostram que são o mesmo firmware, só em outra embalagem:

- `061-1469 PMG5UniFWU5.1.5f2.dmg` (1.357.225 bytes) = `10.3-fw-pmg5uni-5.2.2f2` (SWCDN `061-1744`).
- `061-1487 G5FWUpdater.dmg` (1.261.419 bytes) = `10.3-fw-pmg5-5.1.8f7` (SWCDN `061-1746`, título "Power Mac G5 (June 2004) Firmware Update", versão 5.1.8f7).
- `061-2378 PMG5FirmwareUpdate10.4.dmg` (492.348 bytes) = `10.4-fw-pmg5-10.4` (SWCDN `061-2377`, "Power Mac G5 (Late 2004)", versão 1.1, PowerMac9,1).

### 2.4 Correções a fazer em itens que já existem

- `10.3-fw-pmg5uni-5.2.2f2`: o `.dist` do `061-1744` diz `SU_VERSION = 5.1.5f2` e modelo PowerMac7,2. O nome e a versão "5.2.2f2" vêm do CSV SWCDN e estão errados. Corrigir `nome_oficial`/versão e a nota no YAML 10.3 e manter o `id`, para não quebrar caminhos.
- `10.4-fw-pmg5-10.4`: a versão está "10.4"; o `.dist` do `061-2377` diz versão **1.1**, "Power Mac G5 (Late 2004) System Firmware Update" (KB 302212).

### 2.5 Recusados (devolvem página HTML, não o arquivo)

- Xcode 2.5 e 3.1.4 em `adcdownload.apple.com` e Xcode 2.4.1 em `download.developer.apple.com`: pedem login de desenvolvedor.
- iWork '09 Update 1 e 3 em `support.apple.com/downloads/DL806/…` e `DL833/…`.

### 2.6 Archive.org (metadados conferidos; falta o HEAD de cada arquivo)

| Coleção | Arquivo | Bytes | SHA-1 (metadados do Archive.org) |
| :--- | :--- | ---: | :--- |
| `Macintosh_Garden_Applications_2021_I` | `iWork9.0.5Update.dmg` (iWork Update 5, último do PPC) | 69.988.282 | `c85dfb9219f8d15b789e5d0303e30bf9cd21ac62` (igual ao do backlog) |
| `Macintosh_Garden_Applications_2021_I` | `iWork_9.0.4_Update.dmg` | 66.517.712 | `2bce877883d7f71902ffc2924dff48008b77ae99` |
| `Macintosh_Garden_Applications_2021_I` | `iWork09_Update3.dmg` | 62.520.395 | `cf0559669d637cb407451bd14eab6a6006fe5683` |
| `macoscollectionappsgames` | `MacOS X Leopard/Apps/Xcode-3.1.4-9M2809.dmg` | 1.041.278.004 | `143639af09af993d1f6ea45319ddcca0cf65df72` (igual) |
| `macoscollectionappsgames` | `MacOS X Tiger/Apps/xcode25_8m2558_developerdvd.dmg` | 946.768.492 | `30884704b0a4b098f02ccbb753958cd5331b8982` (igual) |

Os iWork 9.1, 9.2 e 9.3 da mesma coleção exigem 10.6 e ficam fora do escopo. Os Xcode ficam em subpastas com espaço no nome: confira se `verify_mirrors.py` monta a URL com `%20`.

Proposta: o iWork 9.0.5 entra como `CONDICIONAL` (só para quem tem o iWork '09). O 9.0.3 e o 9.0.4 entram como `PULAR — SUBSTITUÍDO` pelo 9.0.5, se os updates do iWork '09 forem mesmo cumulativos; confira no ReadMe do pacote. Os Xcode 2.5 (10.4) e 3.1.4 (10.5) entram como `CONDICIONAL` em Aplicativos.

## 3. Como incluir sem quebrar as regras do build

- `scripts/build_unified_catalog.py` exige **exatamente 49** links OK_200 nos YAMLs (`ESPERADO_YAML_OK200`). Item novo entra no YAML com `fonte_url: null` e `status_link: PENDENTE_BUSCA`, e o link vem dos arquivos de verificação:
  - link da Apple: acrescente `(id, url, referência)` em `LINKS` de `scripts/verify_apple_links.py` e rode o script (ele regrava `catalog/links_oficiais_verificados.json`);
  - mirror do Archive.org: acrescente a coleção/arquivo em `ARCHIVE` de `scripts/verify_mirrors.py` e rode o script (regrava `catalog/mirrors_verificados.json`). Só Archive.org e sdfox7.com foram aprovados como mirrors. Macintosh Repository e dosdude1 não entram sem aprovação.
- `decisao` só aceita os 6 valores do briefing. Nunca inventar nem alterar URL: use só as que foram verificadas.
- Depois de mexer: `python scripts/build_unified_catalog.py`, `python scripts/build_master_excel_unificado.py` (Planilha Master), `python -B -m unittest discover -s tests` e `python app/baixador_macosx_ppc.py --dry-run`. Atualize no README a tabela de perfis (contagens e tamanhos) e os números de mirrors e SHA-1.

## 4. Decisões que ficaram com o dono do projeto

- **Escopo:** firmwares que rodam no Mac OS 9 e o Xcode (cerca de 1 GB cada) entram no catálogo? A proposta acima diz que sim, como `CONDICIONAL`.
- **Mesclar o pull request nº 2:** só depois de os testes do GitHub passarem no macOS e no Windows.

## 5. Próximos passos sugeridos

1. Decidir os pontos da seção 4 e incluir os itens das seções 2.2 e 2.6. Corrigir os dois itens da 2.4.
2. Continuar a varredura do Archive.org. Existem 280 coleções `Macintosh_Garden_*` e `osx-*` de aplicativos e updates; leia a lista de arquivos de cada uma por `https://archive.org/metadata/<id>`. A busca parou em 39 delas. Ela serve para procurar os itens de Prioridade Alta sem link: Installer Update 1.0, Software Update 1.3.1, CarbonLib 1.6, Mac OS 9.1/9.2.1, AppleWorks 6.2.9, CHUD 4.6.2, ProKit 5.1, FCP 6.0.6, Mail Update 1.0 (10.5.6), Repair Privileges Utility 1.1 e November 2004 gcc 3.3 Updater.
3. Lacunas antigas que continuam sem link: Networking Update 1.0 (10.1.5, `INSTALAR`) e Security Update 2007-004 v1.1 (SHA-1 `39b9be13a82ea546f18ff4958cfd69b0d37947e8`).
4. Quando houver um Mac à mão, rodar **Ver o Que Instalar** sobre o acervo baixado (perfil Tudo Disponível) e comparar as divergências marcadas como "diferente do catálogo". Exemplo já visto: o Security Update 2007-006 do Panther está coberto pelo 2007-008, mas o catálogo diz `INSTALAR`.
