# Banco de Conhecimento e Planilha Master — Mac OS X 10.0 a 10.5 (Client PowerPC)

Repositório técnico para catalogar, auditar e documentar a **rota oficial de instalação limpa** de todas as gerações PowerPC do Mac OS X (**10.0 Cheetah** até **10.5 Leopard**, exclusivamente **Client**).

---

## Baixar os updates no Mac (passo a passo)

O aplicativo `app/baixador_macosx_ppc.py` baixa os instaladores listados em `output/catalogo_unificado.json` e já organiza tudo em pastas em português. A fonte principal são os **servidores oficiais da Apple** (`download.info.apple.com`, `swcdn.apple.com`, `appldnld.apple.com`). Para os itens que a Apple já removeu, usa **mirrors diretos verificados** (Archive.org e sdfox7.com): um link oficial da Apple sempre tem prioridade e nunca é substituído. Usa só a biblioteca padrão do Python 3 (nada para instalar além do próprio Python).

1. **Instale o Python 3 oficial** em <https://www.python.org/downloads/macos/> (o instalador já traz a interface gráfica). O app usa os certificados do próprio macOS; só se ele acusar erro de certificado, abra `Aplicativos > Python 3.x` e dê dois cliques em **`Install Certificates.command`**.
2. **Baixe este projeto** (no GitHub: `Code > Download ZIP`, depois descompacte; ou `git clone`).
3. **Dê dois cliques em `Baixar_Updates_MacOSX.command`**, na pasta principal do projeto. Deixe a janela do Terminal aberta enquanto o app estiver em uso.
   - Se o macOS disser que o arquivo é de um *desenvolvedor não identificado*: clique com o botão direito nele, escolha **Abrir** e confirme em **Abrir**.
   - Se aparecer *sem permissão para executar*: abra o Terminal na pasta do projeto e rode `chmod +x Baixar_Updates_MacOSX.command` uma única vez.
   - Se aparecer `env: bash\r: No such file or directory`: a cópia veio de um Windows com o fim de linha errado. Baixe o ZIP do GitHub de novo ou, no Terminal, na pasta do projeto, rode `perl -pi -e 's/\r$//' Baixar_Updates_MacOSX.command`.
4. **Na janela do app:**
   1. Confira a **pasta de destino** (padrão: `~/Downloads/Mac_OS_X_PPC_Updates`) ou clique em **Escolher pasta…**.
   2. Clique num **perfil** de seleção rápida ou marque as versões e categorias que quiser (os tamanhos são em GB de 1.000.000.000 bytes, como no Finder):

      | Perfil | O que baixa | Arquivos (Apple + mirrors) | Tamanho |
      | :--- | :--- | ---: | ---: |
      | Só o Essencial | Combos finais e Security Updates obrigatórios | 30 (30 + 0) | 1,84 GB |
      | Sistema + Segurança + Apps Principais | Sistema, segurança, Java e aplicativos: essenciais e opcionais | 165 (149 + 16) | 7,05 GB |
      | Tudo Disponível | Todo o acervo com download direto, inclusive o que não precisa ser instalado | 759 (715 + 44) | 37,27 GB |

      A caixa **Incluir cópias conferidas (Archive.org / sdfox7) do que a Apple tirou do ar** vem marcada. Desmarcada, o app usa só os links oficiais da Apple (715 arquivos, 34,13 GB). A coluna **Fonte** da lista mostra de onde cada arquivo vem. **Pare o mouse em cima de um item** para ver o que ele é e se você precisa dele (textos em `catalog/descricoes.yaml`).

      A lista não mostra o que não tem arquivo e não faz falta (por exemplo, o Java que já vem no sistema) nem o que é repetido. Esses registros continuam na planilha e no catálogo.

      **iLife, iWork e programas profissionais** (Final Cut, Logic, Aperture) começam desmarcados: as atualizações deles só servem para quem já tem o programa. Se você tem, marque a caixa **iLife / iWork / Pro Apps**. O perfil *Tudo Disponível* inclui todos.

   3. Confira o **resumo** (arquivos disponíveis, tamanho total e quantos itens ainda estão sem link de download) e clique em **Iniciar Download**.
   4. **Pausar** e **Cancelar** guardam o arquivo pela metade (`.part`); ao clicar de novo em **Iniciar Download** ele continua de onde parou. Arquivos que já estão na pasta com o tamanho certo são pulados.
5. **Ao terminar**, a pasta de destino terá `RELATORIO_DOWNLOADS.csv` (situação, fonte e hashes de cada arquivo) e `CHECKSUMS.sha256`. Quando o catálogo conhece a soma do arquivo (SHA-1 ou SHA-256, em 684 dos 759 downloads), o app o confere depois de baixar; se não bater, o arquivo é separado com a extensão `.hash_divergente` e marcado como falha. Para conferir a integridade depois: `cd ~/Downloads/Mac_OS_X_PPC_Updates && shasum -a 256 -c CHECKSUMS.sha256`.

### Ver o que instalar (e o que pular)

Na época, a Atualização de Software da Apple não mandava instalar todos os updates: ela pulava os que já estavam incluídos num update mais novo e mostrava só o que faltava, na ordem certa. O botão **Ver o Que Instalar** faz esse papel com os instaladores que estão na sua pasta.

1. Baixe os updates primeiro. **Se você já tem instaladores**, clique em **Ler Meus Arquivos…** e mostre a pasta onde eles estão (pode ser em outro disco): o app lê essa pasta e as subpastas, sem mover nem apagar nada, e vai direto para o passo 3. Se ele não descobrir de qual versão é um arquivo, ponha-o numa pasta com o número no nome (ex.: `10.3`).
2. Clique em **Ver o Que Instalar**. O app abre cada pacote só para leitura, sem instalar nada, e verifica:
   - que arquivos o pacote instala, e em que versão;
   - em que versão do sistema ele aceita ser instalado;
   - o que o texto da Apple (ReadMe) diz sobre ele.
3. No fim, ele oferece abrir o **`O_QUE_INSTALAR.html`**, gravado na pasta dos downloads. Para cada versão do Mac OS X, ele mostra:
   - **Instale nesta ordem:** o Combo e depois os updates que faltam, de cima para baixo. Quem traz arquivos mais antigos vem antes de quem traz os mais novos, por isso alguns opcionais (como o AirPort 4.2) aparecem logo depois do Combo;
   - **Pode pular:** cada pacote dispensável, com o motivo (por exemplo: *"já vem dentro do Security Update 2007-008: os 843 arquivos dele estão lá, em versão igual ou mais nova"*);
   - **Não consegui abrir:** os pacotes que o app não conseguiu ler, se houver.
4. Na mesma pasta fica o **`INVENTARIO_DA_PASTA.csv`**, o log de todos os instaladores que você tem: nome, tamanho e se o app sabe baixar cada um. Os que faltam no catálogo levam SHA-1 e SHA-256. Envie esse arquivo para ajudar a completar o catálogo; ele não traz seu nome de usuário nem outras pastas do computador.

A primeira verificação de todo o acervo leva alguns minutos. As seguintes são rápidas, porque o app guarda o que já leu (`.analise_cache.json`). A coluna *Catálogo* mostra o que o projeto dizia antes, e *diferente* marca onde os próprios pacotes apontam outra coisa. Nada no catálogo é alterado automaticamente.

No Mac, a verificação usa as ferramentas do próprio sistema (`hdiutil` e `pkgutil`). No Windows, os `.dmg` e `.pkg` só abrem com o [7-Zip](https://www.7-zip.org/) instalado. Os pacotes de 2001–2002 (10.0 e 10.1) usam um formato de imagem antigo que o sistema atual pode não abrir; nesse caso eles aparecem em *Não consegui abrir*.

Pela linha de comando: `python3 app/baixador_macosx_ppc.py --analisar` (com `--destino` e `--versoes`, se quiser).

### Instalar sozinho no Mac antigo

Junto com o `O_QUE_INSTALAR.html`, o **Ver o Que Instalar** grava na pasta um instalador para cada versão que tem algo a instalar: **`INSTALAR_10.3_Panther.command`**, **`INSTALAR_10.4_Tiger.command`** e assim por diante. Ele roda no próprio Mac antigo e só usa o que o Mac OS X já traz; não precisa de Python nem de internet.

1. Leve a pasta para o Mac antigo, por pendrive, disco ou rede. Pelo **Compartilhar na Rede**, a página de cada versão traz o instalador: baixe-o para a **mesma pasta** dos updates. Ele acha cada arquivo pelo nome, mesmo fora das subpastas.
2. Dê dois cliques no `INSTALAR_….command`. Se o Mac não deixar abrir (comum quando o arquivo veio pela rede), abra o Terminal, digite `sh` e um espaço, arraste o arquivo para a janela e aperte Enter.
3. Ele mostra a lista na ordem do relatório e pede a senha de administrador **uma vez só**. Antes de começar, ele avisa que o instalador automático aceita os contratos de licença da Apple sem mostrá-los.
4. Se o Mac ainda não está na versão final (10.2.8, 10.3.9, 10.4.11 ou 10.5.8), ele instala primeiro o Combo, junto com o que só instala antes dele, e pede para **reiniciar 1 vez**. Depois de reiniciar, abra o mesmo arquivo de novo: ele lembra o que já fez e instala todo o resto em sequência, sem abrir o Instalador e sem reiniciar no meio. No fim, oferece reiniciar.
5. Os opcionais (programas e drivers) só entram se você disser que sim. Se um opcional não servir para aquele Mac, ele anota e segue. Se um item essencial falhar, ele para e mostra onde está o registro; ao rodar de novo, continua daquele ponto.

O que fica de fora, de propósito:
- **Firmwares:** sempre à mão, seguindo as instruções da Apple. O script só lembra deles no fim.
- **Mac OS X 10.0 e 10.1:** o comando `installer`, que instala sem janelas, só existe a partir do 10.2. Nessas versões o script abre cada pacote na ordem no Instalador da Apple e espera você terminar.

O registro fica em `/Library/Logs/MacOSXUpdatesInstaller.log`, que abre no Console. Para ver o que ele faria sem instalar nada: `sh INSTALAR_10.3_Panther.command --simular`.

#### Com uma janela de Mac: o Assistente de Updates (10.2 a 10.5)

Quem preferir uma janela em vez do Terminal pode usar o **Assistente de Updates**. Ele mostra a lista na ordem, com a situação de cada pacote, e uma barra de progresso. A senha é pedida na janela padrão do Mac. Por baixo, quem decide e instala continua sendo o mesmo `INSTALAR_….command`.

1. O **Ver o Que Instalar** põe na pasta, junto com o instalador, o arquivo **`Compilar o Assistente.command`** e o código, na subpasta `Assistente_codigo`.
2. No Mac antigo, dê dois cliques em **`Compilar o Assistente.command`**. Ele cria o **`Assistente de Updates.app`** na mesma pasta e já o abre.
   Se o Assistente não mostrar a lista, clique em **Escolher Pasta…** e escolha a pasta `Mac_OS_X_PPC_Updates`. Também serve a pasta de cima (por exemplo, a Mesa), uma subpasta dela ou o próprio `INSTALAR_….command`: ele procura o instalador da versão do Mac.
3. Cada update tem uma **caixa de seleção**: deixe marcado só o que você quer. Os essenciais já vêm marcados; os opcionais, não (a caixa de baixo marca todos de uma vez). O Assistente lembra as suas escolhas, inclusive depois de reiniciar. O Combo não dá para desmarcar, porque quase todos os outros dependem dele. Depois clique em **Instalar os Marcados**. Se houver Combo, ele instala o Combo e pede para reiniciar; depois, abra o Assistente de novo para terminar.

**Do 10.2 ao 10.5, não precisa do Mac novo.** As listas do Jaguar, do Panther, do Tiger e do Leopard já vão dentro do Assistente:

- Copie a pasta `mac_antigo` do ZIP do GitHub para o Mac antigo, dê dois cliques em `Compilar o Assistente.command` e, em **Escolher Pasta…**, mostre a pasta onde estão os seus updates, com qualquer organização (pode ser até uma pasta vazia). Ele os reconhece pelo nome e pelo tamanho, mesmo já abertos pelo Mac.
- **Se faltar um essencial, ele baixa nesse mesmo Mac:** da Apple, do Archive.org ou do sdfox7. Continua de onde parou se a internet cair e só instala se o SHA-1 for o do original. A lista mostra "Vai baixar (N MB)"; se faltar espaço no disco, ele avisa antes de começar e não instala nada.
- **Os opcionais que dá para baixar aparecem desmarcados**, como "Dá para baixar (N MB)": marque só os que quiser. O update de um programa (iPhoto, iDVD, Keynote, X11, Logic…) só aparece se o programa estiver neste Mac, na versão certa. Instale antes o iLife, o iWork ou o X11 pelo disco e abra o Assistente de novo.
- **O que já está instalado aparece como "Já instalado"**, mesmo que tenha entrado pela Atualização de Software ou à mão: o Assistente confere a versão do programa e o registro que o Instalador da Apple deixa no Mac. O que o pacote recusou aparece como "Não instalou da última vez" e desmarcado (os opcionais).
- **iTunes por último:** o disco do iLife põe um iTunes antigo por cima do novo. Instale o iLife e o iWork antes; se o iTunes mais novo já tiver sido trocado, ele volta para a lista.
- Firmware continua sempre à mão.

| Versão | Pacotes na lista | Essenciais que ele baixa se faltarem | Opcionais que dá para baixar |
| :--- | ---: | ---: | ---: |
| 10.2 Jaguar | 32 | 11 (151 MB) | 17 (249 MB) |
| 10.3 Panther | 69 | 14 (396 MB) | 32 (525 MB) |
| 10.4 Tiger | 130 | 9 (755 MB) | 95 (3,9 GB) |
| 10.5 Leopard | 49 | 6 (1,4 GB) | 37 (2,5 GB) |

As listas (`mac_antigo/AssistenteUpdates/LISTA_10.x.sh`) são geradas por `scripts/gerar_lista_pronta.py` a partir dos pacotes de verdade. No 10.0 e no 10.1 não há instalação automática (o comando `installer` só chegou no 10.2): use o `INSTALAR_….command` no Terminal, que abre cada pacote na ordem.

Se a compilação falhar, as mensagens ficam no arquivo **`Erro ao compilar o Assistente.txt`**, na mesma pasta. Basta mandar esse arquivo para quem cuida do projeto, por exemplo pelo WhatsApp ou num *issue* do GitHub aberto no Mac novo (o Safari do Mac antigo não abre o GitHub).

Compilar precisa, uma vez só, das ferramentas de desenvolvedor da Apple daquela versão. O arquivo avisa se faltarem:

| Versão | Ferramentas |
| :--- | :--- |
| 10.2 | December 2002 Developer Tools |
| 10.3 | Xcode Tools 1.5 |
| 10.4 | Xcode 2.5 |
| 10.5 | Xcode 3.1.4 |

O Assistente não pode vir pronto pelo GitHub: os Macs de lá só têm o Xcode atual, que não gera programas para PowerPC desde 2011. O GitHub confere o código compilando-o num Mac atual a cada mudança. O 10.0 e o 10.1 não têm a instalação automática; neles, use o `INSTALAR_….command` no Terminal.

### Levar os arquivos para o Mac antigo pela rede

Os navegadores do Mac OS X 10.0 a 10.5 quase não abrem mais sites HTTPS. O botão **Compartilhar na Rede** resolve isso: o computador moderno serve os arquivos já baixados numa página simples (HTTP, sem JavaScript).

1. Ligue os dois computadores à mesma rede (Wi-Fi, roteador ou um cabo Ethernet direto entre eles).
2. Clique em **Compartilhar na Rede**. Se o sistema perguntar se o Python pode receber conexões, permita.
3. No Mac antigo, abra no navegador o endereço que o app mostra em azul (ex.: `http://192.168.0.10:8000/`) e escolha a versão do sistema. Se aparecer mais de um endereço, tente o primeiro e depois os outros.
4. Ao terminar, clique em **Parar Compartilhamento** ou feche o app.

O servidor só atende endereços de rede local, é somente leitura e só entrega arquivos do catálogo com o tamanho certo, além dos instaladores `INSTALAR_….command` e dos arquivos do Assistente que o app gravou na pasta. Não há senha: qualquer aparelho da mesma rede consegue abrir a página enquanto ela estiver ligada.

### Organização das pastas

Só são criadas as subpastas que recebem arquivos:

```text
Mac_OS_X_PPC_Updates/
├── 01_10.0_Cheetah/ … 06_10.5_Leopard/
│   ├── 01_Sistema_e_Combos/     02_Seguranca/            03_Java_e_Runtimes/
│   ├── 04_Aplicativos/          05_Drivers_e_Firmwares/  06_iLife_iWork_ProApps/
│   └── 07_Impressoras/
├── RELATORIO_DOWNLOADS.csv
└── CHECKSUMS.sha256
```

Cada pacote vai para a pasta da **primeira versão** do Mac OS X compatível (a faixa completa está em `compat_min`/`compat_max` no catálogo). O arquivo é salvo com o nome servido pela Apple (ex.: `.dmg.bin`, `.tar`, `.pkg`).

**Linha de comando (opcional):**

```bash
python3 app/baixador_macosx_ppc.py --dry-run                    # valida tudo sem abrir janela e sem baixar
python3 app/baixador_macosx_ppc.py --dry-run --perfil rota --detalhado   # perfis: rota = Só o Essencial, principal = Sistema + Segurança + Apps, tudo = Tudo Disponível
python3 app/baixador_macosx_ppc.py --dry-run --versoes tiger,leopard --categorias sistema,seguranca
python3 app/baixador_macosx_ppc.py --dry-run --sem-mirrors      # só links oficiais da Apple
python3 app/baixador_macosx_ppc.py --compartilhar               # serve a pasta baixada na rede local, sem janela (--porta N, --destino PASTA)
python scripts/verify_apple_links.py                            # reverifica links oficiais Apple achados fora dos YAMLs (internet)
python scripts/verify_mirrors.py                                # reverifica os mirrors (internet) e grava catalog/mirrors_verificados.json
python scripts/build_unified_catalog.py                         # regenera o catálogo unificado (requer PyYAML)
python3 -m unittest discover -s tests -v                        # testes do app; o GitHub roda os mesmos num Mac e num Windows a cada push
```

### Catálogo unificado (`output/catalogo_unificado.json` / `.csv`)

Gerado por `scripts/build_unified_catalog.py` a partir das fontes, sem alterá-las: os 6 `catalog/*.yaml` (prioridade máxima), os extras verificados de `output/catalogo_swcdn_ppc_10.1_a_10.5_verificado.csv`, os itens documentais que faltavam em `docs/referencias_base/.../BASE-DE-DADOS.json`, os links oficiais da Apple achados fora dos YAMLs (`catalog/links_oficiais_verificados.json`) e os mirrors de `catalog/mirrors_verificados.json`. O script recusa gravar se algum link `OK_200` se perder, se houver URL de download duplicada, se um mirror cair num item que já tem link oficial da Apple ou se entrar pacote Server, Intel-only ou pós-10.5.

Cada registro informa `tipo_fonte`: `apple_oficial` ou `mirror_verificado`. O link usado para baixar fica em `url_download`. O campo `fonte_url` vem exatamente como estava na fonte, com uma exceção. Quando o YAML não tinha link oficial e um link da Apple foi encontrado e verificado, `fonte_url` passa a ser esse link, e o valor antigo do YAML fica guardado em `fonte_url_original` e `status_link_original`.

`catalog/links_oficiais_verificados.json` é gerado por `scripts/verify_apple_links.py`. Ele contém 90 URLs originais da Apple (principalmente Security Updates de 10.1 a 10.3 da [The Apple Wiki](https://theapplewiki.com/wiki/Mac_Security_Updates), `ARDClient124Update.dmg` do 10.2 e 10 firmwares de Macs PowerPC: 3 do Power Mac G5 e 7 que rodam no Mac OS 9 antes de instalar o Mac OS X) para itens que os YAMLs davam como sem link. Cada URL foi conferida ao vivo: HTTP 200, conteúdo binário, servidor final da Apple e tamanho. Os 436 links OK_200 dos YAMLs nunca são alterados.

`catalog/mirrors_verificados.json` é gerado por `scripts/verify_mirrors.py`, que só aceita o mirror se:
- responder HTTP 200 sem devolver HTML;
- tiver o mesmo tamanho dos metadados do Archive.org, do tamanho informado e do catálogo;
- tiver o mesmo SHA-1 documentado nos YAMLs ou em referência verificada, quando houver.

Nenhum arquivo é baixado por inteiro nessa verificação. O arquivo tem 54 mirrors aprovados, e o catálogo usa 44. Os outros foram dispensados porque os itens passaram a ter link oficial da Apple (`OK_200`).

| Origem | Registros | Download Apple oficial | Download por mirror |
| :--- | ---: | ---: | ---: |
| `yaml_core` (catálogos YAML) | 669 | 538 (451 dos YAMLs + 87 links oficiais extras) | 43 |
| `swcdn_verificado` (extras SWCDN, sem repetir os 35 já nos YAMLs, sem o iDVD 7.1.2, que exige o 10.6.7, e sem os 3 pacotes do 10.5.8 Server) | 189 | 189 | 0 |
| `kb_10_0_10_3` (itens documentais faltantes) | 7 | 3 (links oficiais extras) | 1 |
| **Total** | **865** | **730 (34,97 GB)** | **44 (3,13 GB)** |

O app oferece 759 desses 774 downloads: os outros 15 são repetidos (os mesmos arquivos em outra embalagem, campo `repetido_de`).

### Links ainda não conferidos (`catalog/links_nao_verificados.json`)

Links achados na pesquisa que ainda não foram baixados e conferidos ficam guardados em `catalog/links_nao_verificados.json`, com o nome, a versão provável, o tamanho e o hash anunciados e de onde vieram. **O app não lê esse arquivo**: nada dele aparece na lista nem é baixado.

Para conferir, num Mac (ou outro computador que alcance a Apple e o Archive.org), na pasta do projeto:

```bash
python3 scripts/conferir_links_nao_verificados.py --gravar
```

O script baixa cada arquivo inteiro e confere:
- que a resposta não é uma página HTML;
- o formato do arquivo (DMG, MacBinary, tar, zip, StuffIt e outros), e, no MacBinary, o nome guardado no cabeçalho;
- o tamanho e o SHA-1/SHA-256 anunciados, quando havia.

Quem passa vira `VERIFICADO`, com o tamanho e os hashes reais; quem falha vira `FALHOU`, com o motivo. No fim, ele grava `RELATORIO_LINKS_<data>.md` em `~/Downloads/conferencia_links` (troque com `--pasta`). Os arquivos baixados são apagados depois de conferidos (`--manter` guarda). Arquivos anunciados com mais de 1 GB são pulados (`--limite-mb 0` tira o limite), e `--refazer` testa de novo os já testados.

Um link `VERIFICADO` ainda não entra sozinho no catálogo: falta conferir no pacote o nome e a versão e criar a entrada no `catalog/10.x_*.yaml`, com o SHA-256 e o tamanho do relatório.

---

## Estrutura do Projeto

```text
macosx-ppc-updates/
├── app/               # Aplicativo baixador com interface gráfica (baixador_macosx_ppc.py) e a análise do que instalar
├── catalog/           # YAML por versão (fonte da verdade), descrições, links oficiais e mirrors verificados
├── docs/              # Guias de rota limpa em Markdown (10.0_Cheetah.md a 10.5_Leopard.md) e notas de pesquisa
├── mac_antigo/        # Assistente de Updates (código para compilar no Mac antigo) e as listas prontas
├── output/            # Planilha Master, CSV SWCDN verificado e catalogo_unificado.json/.csv
├── scripts/           # Geração do catálogo e da planilha, verificação de links e auditoria local
├── tests/             # Testes (python3 -m unittest discover -s tests)
├── Baixar_Updates_MacOSX.command  # Lançador de duplo-clique do baixador no macOS
├── Baixar_Updates_MacOSX.bat      # Lançador de duplo-clique do baixador no Windows
└── raw_downloads/     # Acervo local de instaladores originais (ignorado pelo Git — somente leitura)
```

As pastas `inventory/` (relatórios do `scan_local.py`) e `work/` (extração temporária) aparecem quando os scripts de auditoria rodam; o Git as ignora.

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
6. **Somente leitura no acervo original:** nunca renomear, mover ou modificar os arquivos colocados em `raw_downloads/`.

---

## Rótulos Fechados da Coluna `decisao`

Todos os arquivos em `catalog/*.yaml` e na Planilha Master usam exclusivamente estes 6 rótulos:

| Rótulo | Significado |
| :--- | :--- |
| `INSTALAR` | Obrigatório ou recomendado na rota limpa principal |
| `PULAR — COMBO` | Consolidado pelo Combo Update final daquela versão |
| `PULAR — SUBSTITUÍDO` | Incorporado por pacote posterior, revisão `v1.1` ou versão completa maior |
| `CONDICIONAL` (o app mostra **Opcional**) | Aplicativo, runtime ou driver dependente de uso ou hardware (ex.: AirPort, Classic, Java) |
| `HISTÓRICO` | Build OEM de fábrica, mídia revisada ou projeto não oficial |
| `EXCLUIR — SERVER` | Pacote de Mac OS X Server (ou variante Intel incompatível) |

---

## Como Contribuir

1. **Revisar ou ajustar rotas limpas:** edite o guia correspondente em `docs/10.x_*.md` e reflita a alteração no catálogo estruturado em `catalog/10.x_*.yaml`.
2. **Adicionar links validados:** ao confirmar um link funcional (`HTTP 200`), preencha `fonte_url` e mude `status_link` para `OK_200` (ou `ARQUIVO_PRESERVACAO` para espelhos de preservação) no `.yaml` correspondente.
3. **Auditar instaladores reais localmente:** copie os `.dmg`, `.pkg` ou `.iso` para `raw_downloads/` (pasta ignorada pelo Git) e execute os scripts em `scripts/` para extrair `SHA-256`, `Info.plist`, `InstallationCheck`, `VolumeCheck`, `ReadMe` e `Archive.bom`.

---

## Pontos em Aberto para Auditoria nos Pacotes Reais

Quando os instaladores chegarem em `raw_downloads/`, validar diretamente nos metadados internos:
- **10.3 Panther:** se o `Java for Mac OS X 10.3 Update 5` precisa do `Java 1.4.2 Update 2` antes, e qual é o SHA-1 correto do `QuickTime 7.5` (o arquivo do mirror não bate com o do catálogo).
- **10.2 Jaguar:** confirmação da sobreposição entre `Security Update 2003-12-05` e `Safari 1.0.3`.
- **10.5 Leopard:** `Leopard Security Update 2012-003` e `Flashback Removal` são exclusivos de Intel, conforme os manifestos Apple; não fazem parte do catálogo PowerPC.
