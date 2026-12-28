# Drivers opcionais PowerPC (28/12/2026, 04h48 BRT)

Base comparada: `d6380fc` e branches de acervo. Os pacotes foram inspecionados estaticamente, não instalados. Não entram na rota de instalação do sistema.

## D-Link DWL-122, revisão A

- [Driver Mac 1.3.2 direto da D-Link](https://legacyfiles.us.dlink.com/DWL-122/REVA/DRIVERS/DWL-122_DRIVER_1.32_MAC.ZIP), 1.056.362 bytes. SHA-256 `25d43bc2ed90ddebbf37f5a61961ce79b6f202a040b9ec1edac8fa1b25754fa4`; SHA-1 `cd197fa16c2c18f39f7b9ac4d02103a2112a020e`.
- Downloads integrais coincidentes e CRC do ZIP válido. Dentro, `OsxUsbDriver1.3.2.tar` inclui `WirelessUsbDriver1.3.2.pkg`, com conteúdo Mach-O PowerPC de 32 bits.
- O [guia original do fabricante](https://legacyfiles.us.dlink.com/DWL-122/REVA/DWL-122_QIG_1.01_EN.PDF) indica Mac OS X 10.2.x ou posterior. Compatibilidade com Jaguar documentada; Tiger e Leopard não testados. Não confundir o DWL-122 com o DWL-G122.

- [Driver Mac 1.4.7 direto do FTP alemão da D-Link](https://ftp.dlink.de/dwl/dwl-122/driver_software/DWL-122_drv_reva_147_macos102_en_20040513.zip) ([índice D-Link](https://ftp.dlink.de/dwl/dwl-122/driver_software/index_info.txt)), 1.087.516 bytes. SHA-256 `ac1fc550d96dff9a6e9ac44d562477a7ec2874bc799d5af10a4bc8e587d37d2b`; SHA-1 `b38b70a1325555af5639c881bc97701d15623313`. ReadMe confirma Jaguar 10.2.x; `UsbDriver.1.4.7.All.pkg` inclui componentes Intersil Prism2/IntersilBase Mach-O PPC32.

## Epson Stylus Photo 750

- [Driver direto da Epson](https://ftp.epson.com/drivers/epson10272.dmg) ([ficha Epson](https://epson.com/Support/Printers/Single-Function-Inkjet-Printers/Epson-Stylus-Series/Epson-Stylus-Photo-750/s/SPT_C259011)), 2.561.083 bytes. SHA-256 `9b1bfbecf5f941fb45a0d2946aa970cafa65f4424e56a0881674dd0b221fe504`; SHA-1 `88b8afb551b6bfd2ca22a4adbfd8d00f49efc57f`.
- Driver v1.1aS na descrição da Epson para Mac OS X 10.1.x. Contém `SP750.pkg` e o plug-in SP750 1.1.5 (versão interna), com biblioteca EPIJPrDrvLib Mach-O PowerPC de 32 bits. O pacote solicita reinicialização. Mac OS X 10.0 não confirmado.
