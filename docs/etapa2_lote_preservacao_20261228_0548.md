# Mac OS X PowerPC: Bluetooth Preview, DWL-G122 e Xcode 2.1 (28/12/2026, 05h48 BRT)

Base comparada: `d6380fc` e branches de acervo. Nenhum instalador executado. Itens históricos/opcionais, fora da rota de instalação limpa.

## Bluetooth Technology Preview 1.0 para Puma

[Download direto da Apple](https://download.info.apple.com/Mac_OS_X/693-4088.20020331/0z/AppleBluetoothPreview.dmg.bin), publicado na [ficha 120109 preservada](https://web.archive.org/web/20020421183828id_/http://docs.info.apple.com:80/article.html?artnum=120109). A ficha indica 31/03/2002, Mac OS X 10.1.3 ou superior, adaptador D-Link DWB-120M e idiomas inglês, francês, alemão e japonês. É a prévia do software Bluetooth, não firmware, Preview 2 ou Bluetooth 1.2.1.

- MacBinary: 1.883.648 bytes, SHA-256 `0bc90655e72fb872a197151f85de7b0233eea151332e0d69e3235690a5aea769`, SHA-1 `ea01dacd9c06476a3a9f4e3de80e33dd17b082de`.
- DMG interno: 1.883.502 bytes, SHA-256 `a55e73aeeea48a8d21295e8e7853391909c4e627635b5d1b835ea4f7598d3746`, assinatura UDIF. O catálogo já citava um URL arquivado diferente sem verificação; este URL ativo foi baixado integralmente mais de uma vez.

## D-Link DWL-G122: revisões C1 e E1

[Índice oficial D-Link](https://ftp.dlink.de/dwl/dwl-g122/driver_software/index_info.txt). Revisões físicas diferentes, não intercambiáveis. Os dois ZIPs oficiais foram baixados integralmente e verificados; ambos incluem pacotes distintos para Tiger 10.4 e Leopard 10.5 com componentes Mach-O Universal PPC32+i386. O pacote E1 também traz oferta para 10.6, fora do escopo deste acervo.

- [C1 2.2.7.0](https://ftp.dlink.de/dwl/dwl-g122/driver_software/DWL-G122_drv_revc_2270_macos104-105_en_20090311.zip): 3.291.807 bytes, SHA-256 `ad7d24b1476d2318389797422d037d86eca6dc19efc07356f49a2bd6ecf3ba3f`. Driver RT73USBWirelessDriver.
- [E1 2.3.3.0](https://ftp.dlink.de/dwl/dwl-g122/driver_software/DWL-G122_drv_reve1_2330_macos104-106_en_20100419.zip): 3.573.215 bytes, SHA-256 `3f150063ff7829262a47e8a348835308336625f1f024295a6c0c5ee99c7bf7ae`. Driver RT2870USBWirelessDriver.

## Xcode Tools 2.1 em DVD PowerPC

Não é um DMG avulso. No [DVD 1 do Power Mac G5, 2Z691-5025-A, preservado no Internet Archive](https://archive.org/download/mac-os-x-10.4.2-multilingual-power-mac-g-5-install-disk-2/Mac%20OS%20X%2010.4.2%20Multilingual%20-%20Power%20Mac%20G5%20-%20Install%20Disc%201%20-%202Z691-5025-A.iso), o caminho é `Xcode Tools/XcodeTools.mpkg` (manter Packages junto). Metadados e documentação equivalentes também foram localizados no DVD iMac G5 2Z691-5669-A.

- O aplicativo é Xcode 2.1 (621), build de produto 8B1024. O PDF da Apple confirma Tiger como ambiente de desenvolvimento; Jaguar/Panther são destinos, não ambientes de instalação.
- O `Archive.pax.gz` interno de `DeveloperTools.pkg` foi verificado integralmente: 84.441.220 bytes, SHA-256 `88756b1598ec4bede3d25f32a03c071ee1538ea7cd60a61a8cb525456a6f67e8`. O hash é do arquivo interno, não do instalador completo nem da ISO. A ISO foi consultada por faixas HTTP, não baixada por inteiro.
