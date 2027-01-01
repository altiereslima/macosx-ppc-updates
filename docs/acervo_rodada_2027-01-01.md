# Rodada de 01/01/2027

Conferência do ZIP da pasta Mac recebido em 01/01/2027 (107 patches, 2 relatórios e 1 script), feita sobre a main `46f03f2`. Nenhum instalador foi executado, e o script `extrair_final_cut.py` do ZIP não foi rodado.

## O que já estava na main

Os 30 patches de catálogo de 25 a 28/12 já estão na main: os 167 itens que eles acrescentam foram conferidos um a um. Os 7 relatórios desses dias também.

## Itens novos (13)

Todos com link oficial da Apple, baixados inteiros em 01/01/2027, com o tamanho igual ao que o servidor informa. A versão vem do próprio arquivo: o nome no cabeçalho MacBinary, o `Info.plist` e o `Description.plist` do pacote, o `version.plist` de dentro dele ou o texto do instalador. Os requisitos vêm do `InstallationCheck`, do `VolumeCheck` ou da Distribution. Só a edição em inglês (EUA) de cada item.

| Item | Decisão | Arquivo | Bytes | SHA-256 |
| :--- | :--- | :--- | ---: | :--- |
| AppleWorks 6.2 Update (`10.0-app-appleworks-6.2`) | CONDICIONAL | [AppleWorks_6.2_Update.smi.bin](https://download.info.apple.com/Mac_OS_X/062-8225.20010702/us/osx/AppleWorks_6.2_Update.smi.bin) | 15.160.576 | `f8129573dfe4a27bb991dc051074558309791ff092f72973a51c4fd2c8ac3b5e` |
| Boris Calligraphy 1.1 para iMovie (`10.0-app-boris-calligraphy-1.1`) | CONDICIONAL | [BorisCalligraphy1.1_OSX.smi.bin](https://download.info.apple.com/Mac_OS_X/082-017420010521.ZhsAd/us/osx/BorisCalligraphy1.1_OSX.smi.bin) | 9.896.448 | `3a9890caecf91eb5e20b6d00299e97d384a6ad96f57b06b671b9b15664f171d3` |
| Mail Import 1.1 (`10.0-app-mail-import-1.1`) | CONDICIONAL | [Mail_Import_1.1.smi.bin](https://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/System/Mac_OS_X/Mail_Import_1.1.smi.bin) | 494.848 | `d42b3dd71bb2126b80af9dfc876ba4d16a86ad990aa635750599bcc6ddd0c163` |
| AirPort 2.0 for Mac OS X (`10.1-drv-airport-2.0`) | PULAR — SUBSTITUÍDO | [AirPort2.0.dmg.bin](https://download.info.apple.com/Mac_OS_X/062-9038.20011113/1z/AirPort2.0.dmg.bin) | 2.852.352 | `8c86ecd6d75c6475b8ba294e9c6601eab409f126f56348316acf4df576571a1d` |
| AirPort 2.0.2 for Mac OS X (`10.1-drv-airport-2.0.2`) | PULAR — SUBSTITUÍDO | [AirPort.dmg.bin](https://download.info.apple.com/Mac_OS_X/062-9542.20020227/2z/AirPort.dmg.bin) | 3.417.344 | `775310679ba3328f4249d4c77faff964ea05e10cad407d14a1a12b098e85c64d` |
| AirPort 2.0.5 Update for Mac OS X (`10.1-drv-airport-2.0.5`) | CONDICIONAL | [AirPort205.dmg.bin](https://download.info.apple.com/Mac_OS_X/061-0257.20021004.Hy8U3/2Z/AirPort205.dmg.bin) | 3.811.712 | `0ef71aa949500597158b3b56e33bb5ee7b34aea94f002d8bfe3559a0dd3acd1d` |
| iPod Software 1.2.2 Updater (`10.1-app-ipod-1.2.2`) | CONDICIONAL | [iPod_Software_1.2.2_Updater.dmg.bin](https://download.info.apple.com/Mac_OS_X/061-0239.20021007.NtgSA/2z/iPod_Software_1.2.2_Updater.dmg.bin) | 5.413.632 | `a91dcdb8a4dee0d9db8e38a2f27fa244c2abe50c9cbaba64bf9535389d266875` |
| Pro App Runtime 1.5.1 (ProKit para Jaguar) (`10.2-rt-pro-app-runtime-1.5.1`) | CONDICIONAL | [ProAppRuntime.dmg](https://secure-appldnld.apple.com/ProApps/061-0863.20031211.bfrYe/ProAppRuntime.dmg) | 1.359.018 | `d336596d1e943b4cdd0d81edcc8b403c65a725d2b1c3c50dd14d92fa9245eca7` |
| iPod shuffle Reset Utility 1.0 (`10.2-app-ipod-shuffle-reset-1.0`) | PULAR — SUBSTITUÍDO | [iPodshuffleResetUtility.dmg](https://secure-appldnld.apple.com/iPod/SBML/osx/061-2805.20061025.sRUMa/iPodshuffleResetUtility.dmg) | 2.158.556 | `9203903c4d47f7598a229e4ee87b3852457c0eaa64c4ab7a5bfff378faec2b59` |
| iPod shuffle Reset Utility 1.0.1 (`10.2-app-ipod-shuffle-reset-1.0.1`) | CONDICIONAL | [iPodshuffleResetUtility.dmg](https://secure-appldnld.apple.com/iPod/SBML/osx/061-2974.20061221.ko8gx/iPodshuffleResetUtility.dmg) | 2.161.694 | `6b8a91dcd48df8cea76c6e031dbf5aa404ec33c549f75acef3fd895adc2e7f9f` |
| iPod Reset Utility 1.0 (`10.3-app-ipod-reset-1.0`) | PULAR — SUBSTITUÍDO | [iPodResetUtility.dmg](https://download.info.apple.com/Mac_OS_X/061-2986.20070315.e8b6T/iPodResetUtility.dmg) | 3.528.853 | `1ca159ea5338cc6e111b319813fcc11c3ba0743e6a4a4ee6f59496ebf2dd0645` |
| Apple Remote Desktop Client 3.3.1 (`10.4-app-ard-client-3.3.1`) | PULAR — SUBSTITUÍDO | [RemoteDesktopClient.dmg](https://download.info.apple.com/Mac_OS_X/061-5335.20090820.prg7h/RemoteDesktopClient.dmg) | 4.301.047 | `f86c501198c33232ed17ce8cbc9d43734c9e65e221545f146aa75bb50181c690` |
| Apple Remote Desktop Client 3.3.2 (`10.4-app-ard-client-3.3.2`) | PULAR — SUBSTITUÍDO | [RemoteDesktopClient.dmg](https://download.info.apple.com/Mac_OS_X/061-7275.20100111.Dwed4/RemoteDesktopClient.dmg) | 4.410.738 | `a17c1ad6174b0344498d27c7c646e5b88314ba60f36b286b92958ead3d75f653` |

- O `AirPort.dmg.bin` de 27/02/2002 (pacote 062-9542) é o **AirPort 2.0.2**, pelo `version.plist` do `Apple80211.framework`. Não serve de link para o item do 2.0.4, que continua sem link.
- Os três `.smi.bin` (AppleWorks, Boris e Mail Import) são imagens autoabríveis antigas, que o 7-Zip não abre. A versão vem do nome dentro do arquivo.
- O ARD Client 3.3.1 e 3.3.2, o iPod Reset Utility 1.0 e o iPod shuffle Reset Utility 1.0 entram como `PULAR — SUBSTITUÍDO`, porque o catálogo já tem a versão mais nova.

## O que ficou de fora

- **Os 70 relatórios de 28/12 a 01/01** citam 818 links, quase todos de programas de terceiros: drivers de impressora, Python, R, SourceForge, fabricantes de áudio, MacFUSE, Growl e outros. O projeto é só de updates da Apple para o Mac OS X Client PowerPC.
- **Xsan 1.0.1 a 1.4** (14 pacotes, links vivos): sistema de armazenamento em rede para empresas, fora do uso de um Mac doméstico.
- **Outros idiomas** do AppleWorks 6.2 (Reino Unido) e do Boris Calligraphy (alemão, francês, japonês): o catálogo fica com a edição dos EUA.
- **Kits e SDKs de desenvolvedor** em `ftpmirror.your.org`, que não é um dos espelhos aprovados, e exemplos de código do site da Apple para desenvolvedores.
- **Cópias do Wayback** (pacotes de idioma tcheco e russo, UI Scripting beta e outras): este computador não alcança o `web.archive.org`, então não foram conferidas.
