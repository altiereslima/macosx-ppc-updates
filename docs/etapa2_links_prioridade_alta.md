# Etapa 2 — Caça de Links, Filenames e Checksums (Prioridade Alta)

**Data:** 2026-12-24  
**Base:** Seção 7 (Prioridade Alta) de `docs/auditoria_nomes_descobertos.md`  
**Status:** Coleta de URLs verbatim, nomes exatos de arquivo e hashes concluída; **validação ao vivo `HTTP 200` + extração de links diretos de mirrors deve ser executada localmente pelo Opus** antes de promover qualquer registro para `catalog/*.yaml`.

---

## 1. Links Oficiais Apple CDN / Developer Encontrados (Verbatim)

| Item | OS | Arquivo Exato | Tamanho / Hashes | URL Oficial Apple (Verbatim) | Notas para o Opus |
|---|---|---|---|---|---|
| **Java for Mac OS X 10.3 Update 5** | `10.3.9` | `JavaForMacOSX10.3Update5.dmg` | — | `https://download.info.apple.com/Mac_OS_X/061-2512.20070215.jAu5P/JavaForMacOSX10.3Update5.dmg` | **Principal achado CDN direto!** Testar `curl -I` local (`OK_200` + `Content-Length`) antes de inserir no `catalog/10.3_panther.yaml`. |
| **Xcode 2.5** | `10.4` | `xcode25_8m2558_developerdvd.dmg` | `946.768.492 bytes` (902,91 MiB), SHA-1 `30884704b0a4b098f02ccbb753958cd5331b8982`, MD5 `3bd6c24d8fbbdf9007e15861d173764d` | `http://adcdownload.apple.com/Developer_Tools/xcode_2.5_developer_tools/xcode25_8m2558_developerdvd.dmg` | Build `8M2558` (final Tiger PPC). Testar se `adcdownload` ainda responde ou usar mirror Archive.org (`macoscollectionappsgames`). |
| **Xcode 3.1.4** | `10.5.7+` | `xcode314_2809_developerdvd.dmg` (também `Xcode-3.1.4-9M2809.dmg`) | `993,04 MiB` (1.041,28 MB), SHA-1 `143639af09af993d1f6ea45319ddcca0cf65df72` | `http://adcdownload.apple.com/Developer_Tools/xcode_3.1.4_developer_tools/xcode314_2809_developerdvd.dmg` | Build `9M2809` (**final Leopard PPC**, não confundir com 3.2+ Snow Leopard). Também espelhado no Archive.org (`macoscollectionappsgames`). |
| **Xcode 1.5** | `10.3` | `xcode_tools_1.5_cd.dmg.bin` | `372,39 MiB` (390,48 MB), SHA-1 `79c838683bf8473383c0f6224d2f85922e09a11c`, MD5 `53c9558cae366d4a02faf3ad09fc9e90` | `http://developer.apple.com/devcenter/download.action?path=/Developer_Tools/xcode_v1.5/xcode_tools_1.5_cd.dmg.bin` | Build `7K571` (final Panther PPC). URL Apple exige login Developer; usar mirror abaixo. |

---

## 2. Mirrors de Preservação Verificados (Archive.org / Macintosh Repository / dosdude1)

Estes itens têm **arquivo exato + checksum + página de preservação confirmada**. O Opus pode consultar a API de metadados do Archive.org para os identificadores listados abaixo para extrair as URLs diretas `OK_200`:

| Item | OS | Arquivo Exato & Hashes | Página de Preservação Verificada (Verbatim) | Notas |
|---|---|---|---|---|
| **iWork Update 5 (`iWork 9.0.5`)** | `10.4.11` / `10.5.6+` | `iWork9.0.5Update.dmg` (66,75 MiB), SHA-1 `c85dfb9219f8d15b789e5d0303e30bf9cd21ac62` | `https://archive.org/details/Macintosh_Garden_Applications_2021_I` e `https://www.macintoshrepository.org/13568-iwork-05-06-08-09-` | **Último iWork '09 PPC** (Universal). |
| **Xcode 2.5 & Xcode 3.1.4** | `10.4` / `10.5` | `xcode25_8m2558_developerdvd.dmg` e `Xcode-3.1.4-9M2809.dmg` | `https://archive.org/details/macoscollectionappsgames` e `https://www.macintoshrepository.org/18793-apple-xcode` | Consultar metadados do item `macoscollectionappsgames` no Archive.org para URL direta. |
| **Apple CHUD Tools 4.6.2** | `10.4`–`10.5` | `chud4.6.2.dmg` (`36.448.677 bytes`, 34,76 MiB), SHA-1 `9983ae196d219a7a9272c2cbe202b35ae0269494`, MD5 `c4774564e6911ceafbe3e82d07d9f357` | `https://dosdude1.com/files/macstuff/` e `https://www.macintoshrepository.org/74065-chud` | **Último CHUD PPC.** Diretório `dosdude1.com` lista `chud4.6.2.dmg` diretamente. |
| **Final Cut Pro Update 6.0.6** | `10.4.11` / `10.5` | `FinalCutPro6.0.6Update.pkg_.zip` (19,04 MiB), SHA-1 `679f593bb27895f0669f95b80a96d0e93a2ec8f5` | `https://www.macintoshrepository.org/26265-final-cut-studio-2` | Universal (último FCP 6 PPC; Bulletin `FinalCutPro6.0.6Update-6.0.6`). |
| **AppleWorks 6.2.9** | `10.1`–`10.5` | `AppleWorks_6.2.9.dmg` (517,86 MiB, CD completo), SHA-1 `0bde3f02d8ed65101231987d28820fb8ca1d73ec` | `https://www.macintoshrepository.org/21008-appleworks-6-2-9-691-4718-a-cd-` e `https://www.macintoshrepository.org/783-appleworks-6-x` | Imagens de CD completas; updater avulso EN-US ainda pendente. |
| **Installer Update 1.0** | `10.1` | `InstallerUpdate1-0.dmg.bin` (298,88 KiB), SHA-1 `601d92bab680c255aac0a6f6043e20825efae6a8` | `https://www.macintoshrepository.org/27259-mac-os-x-10-1-puma-update-10-1-5` | Pré-req obrigatório antes do `10.1.1`–`10.1.5`. |
| **Mac OS 9.1 Update** | Classic (`10.0`–`10.4`) | `mac_os_9.1_update.img_.hqx` (en_US, 90,15 MiB, SHA-1 `703006088e2274e1eeb84bc11c92ff3531ec980f`); `Z-Mac_OS_9.1_Update.smi_.bin` (Int'l EN, 70,17 MiB) | `https://www.macintoshrepository.org/814-mac-os-9-updates-en_us-` e `https://www.macintoshrepository.org/2605-mac-os-9-0-4-9-1-9-2-1-9-2-2-international-english-updaters` | Também há pasta segmentada em `retro.digitalvintage.ru`. |
| **Mac OS 9.2.1 Update** | Classic (`10.0`–`10.4`) | `mac_os_9.2.1_update.sit` (en_US, 80,21 MiB, SHA-1 `0a98f23c7146ed4cb67cccaf6fe4846c859c35d2`); `Mac_OS_9.2.1_Update.smi_.bin` (Int'l EN, 83,38 MiB) | `https://www.macintoshrepository.org/814-mac-os-9-updates-en_us-` e `https://www.macintoshrepository.org/2605-mac-os-9-0-4-9-1-9-2-1-9-2-2-international-english-updaters` | Pré-req obrigatório antes do `Mac OS 9.2.2 Update`. |
| **CarbonLib 1.6** *(+ bônus `1.6.1`!)* | Classic (`8.6`–`9.2.2`) | `carbonlib_1-6.smi_.bin` (3,00 MiB, SHA-1 `ff4fae765abb663570fe72b66a0ecead08e78b1e`); Bônus: `CarbonLib_161.sit` (1,63 MiB, SHA-1 `8a80248cb9acd2b26a3c7cf7af5dbde56b96fa3e`) | `https://www.macintoshrepository.org/17069-carbonlib` | Descoberta extra: existiu **CarbonLib 1.6.1** (set/2003). |

---

## 3. Itens Ainda Sem Link Direto (Metadados, IDs Oficiais & Pistas de Checagem Local)

| Item | OS | Arquivo / Bulletin ID / Hashes Conhecidos | IDs Oficiais, Data & Escopo | O que falta / Pista p/ checagem local |
|---|---|---|---|---|
| **ProKit 5.1** | `10.5` (e `10.6`) | `ProKitUpdate5.1.dmg` (`ProKitUpdate5.1.mpkg`, **16,8 MB**; subpacotes `ProAppRuntime.pkg` e `ProRuntime.pkg`) | **`DL1008`** (`http://support.apple.com/kb/DL1008`), **2010-03-03** (standalone pós-10.5.8; não confundir com `DL949` = Pro Apps Update 2010-02) | Testar redirecionamento / Wayback de `DL1008` p/ extrair `.dmg` direto na CDN Apple; sem SHA-1/MD5 indexado. |
| **Digital Camera RAW Compatibility Update 2.7** | `10.4.11` / `10.5.8` | Bulletin ID `RAWCamera27-2.7` (filename `.dmg` ainda não indexado; não confundir com `RAWCameraUpdate3.dmg` v3.0) | KB compatibilidade `HT1475`, **2009-12-16** (standalone pós-10.5.8; confirmado no Leopard 10.5.8 p/ Aperture 2 / iPhoto '08–'09) | Confirmar localmente se `http://support.apple.com/downloads/DL1001/en_US/` é 2.7 ou 3.0 (referência ambígua em fórum); sem tamanho/hash indexado. |
| **Mail Update 1.0** | `10.5.6` | `MailUpdate10-5-6.dmg` (**58 MiB** / ~60,88 MB), SHA-1 `664e709eda26d26b721b647a447a003861e30c0d`, SHA-256 `40886725a3e0ce2f2a34bddfeece1846a2fd99864f635e50700918d7b61b9e99` | Sem `DL` indexado, **2008-12-22**. **Específico do 10.5.6** (corrige crash do Mail após 10.5.6; superado em sistemas atualizados ao 10.5.8 Combo — baixa prioridade p/ rota limpa 10.5.8). | Só apareceu em agregadores comerciais (excluídos); buscar no Archive.org / Macintosh Garden apenas p/ preservação histórica. |
| **Daylight Saving Time Update 1.0** | `10.3.9` & `10.4.8` (PPC) | **4,3 MB** (10.3.9) / **8,6 MB** (10.4.8); filenames `.dmg` não indexados | **2007-02-15**. Panther: **KB `#305051` / `TA24567`**; Tiger: **KB `#305053` / `TA24568`** (geral: KB `#305056`). **Tiger 10.4.8:** absorvido no 10.4.9+ (**superado pelo `10.4.11 PPC Combo` `DL170`**). **Panther 10.3.9:** instalado separado de `SecUpd2007-002` (`DL278`) e `003` (`DL262`). | Abrir snapshot Wayback da página JP Panther (`https://web.archive.org/web/20081217040827/https://www.apple.com/jp/ftp-info/reference/daylightsavingtimeupdatepanther.html`) e `https://savagetaylor.com/til/TA24568.html` p/ tentar recuperar nome/URL do `.dmg`. |
| **November 2004 gcc 3.3 Updater** | `10.3` (PPC) | Stem **`november2004gccupdater_7k579`** / `November2004gccupdater` (Build `1671`, corrige bugs de geração de código do build `1666` no Xcode 1.5) | Release ADC (`connect.apple.com`), **nov/2004** (sem `DL` público; não é coberto pelos Combos do Panther) | Buscar `november2004gccupdater_7k579` dentro de coleções ADC / Developer Tools no Archive.org ou Macintosh Garden. |
| **Software Update 1.3.1** | `10.0` (PPC) | `SoftwareUpdate131.pkg` (tamanho/hash não indexados) | TIL `75125`, `TN2025`, **2001-04-13**. **Pré-requisito obrigatório** antes do `10.0.1` (checar se o `10.0.4 Combo` `DL1289` dispensa na instalação offline). | Listar localmente os diretórios `https://sdfox7.com/macppc/10.0/` e `https://sdfox7.com/macppc/10.0.4/`. |
| **Repair Privileges Utility 1.1** | `10.1.5` (PPC) | Filename exato não indexado | **KB `106900`** (`docs.info.apple.com/article.html?artnum=106900`), **v1.1 lançada em 2002-07-18** *(corrigido: `2002-06-25` foi a v1.0; v1.1 corrige bug da v1.0 com iTunes 3.0)*. Utilitário avulso só p/ 10.1.5 (superado pelo Disk Utility no 10.2+). | Inspecionar o `href` bruto do link `apple.com Repair Privileges Utility 1.1` em `https://www.greenconcepts.com/consulting/macosx101.html` e listar `https://sdfox7.com/macppc/10.1.5/`. |

---

## 4. Próximos Passos para o Opus Validar ao Vivo na Máquina Local

1. Rodar `curl -I` local nos links oficiais da Seção 1 (`JavaForMacOSX10.3Update5.dmg` e `adcdownload`) e no diretório `dosdude1.com/files/macstuff/` para confirmar `HTTP 200`, `Content-Type` binário e `Content-Length` exato.
2. Consultar a API de metadados do Archive.org para os itens `Macintosh_Garden_Applications_2021_I` e `macoscollectionappsgames` para extrair as URLs diretas de download de `iWork9.0.5Update.dmg`, `xcode25_8m2558_developerdvd.dmg` e `Xcode-3.1.4-9M2809.dmg`.
3. Testar localmente os IDs/pistas da Seção 3:
   - `http://support.apple.com/kb/DL1008` (**ProKit 5.1**) e `http://support.apple.com/downloads/DL1001/en_US/` (confirmar se é **Camera RAW 2.7** ou 3.0);
   - HTML bruto de `https://www.greenconcepts.com/consulting/macosx101.html` (**Repair Privileges Utility 1.1**);
   - Snapshot Wayback JP de Panther DST (`daylightsavingtimeupdatepanther.html`);
   - Listagem de `https://sdfox7.com/macppc/10.0/`, `10.0.4/` e `10.1.5/`.
4. Só após confirmar `HTTP 200` + binário real (anti-HTML) + tamanho exato, adicionar os registros nos YAMLs de `catalog/` e rodar `scripts/build_unified_catalog.py`, `unittest` e `app/baixador_macosx_ppc.py --dry-run`.
