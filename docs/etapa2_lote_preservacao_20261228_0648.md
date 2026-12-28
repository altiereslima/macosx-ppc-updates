# Mac OS X PowerPC: AirPort 5.1, File Name Encoding Repair 1.1 e SDKs (28/12/2026, 06h48 BRT)

Base comparada: `d6380fc` e branches de acervo. Downloads completos e inspeção estática, sem execução. Nenhuma alteração na rota limpa.

## Downloads diretos da Apple

- [AirPort Base Station Update 2007-001](https://download.info.apple.com/Mac_OS_X/061-3142.20070329.nypl9/AirPortBaseStationUpdate2007001.dmg) ([ficha Apple preservada](https://web.archive.org/web/20070416071439/http://www.apple.com/support/downloads/airportbasestationupdate2007001formac.html)). 13.290.994 bytes, SHA-256 `48971266a589f168b322a7c5684237a5017a71e77194eb402502fd7701189759`; SHA-1 `6535f2fa251f29ba2154e45c0ddc3e5dec160c8d`. Atualiza AirPort Utility para 5.1.0.220000.197 e AirPort Disk para 1.1.0.220000.197. Universal PPC/i386. Exige Mac OS X 10.4+ e AirPort Utility 5.0–5.1 já instalado; o componente Graphite/Snow não se aplica ao Leopard. Não é firmware nem o AirPort Extreme Update 2007-001.
- [File Name Encoding Repair Utility 1.1](https://download.info.apple.com/Mac_OS_X/061-2553.20060628.FNERepr/FileNameEncodingRepair.dmg) ([ficha Apple preservada](https://web.archive.org/web/20190718002335id_/https://support.apple.com/kb/DL355?locale=ja_JP)). 80.096 bytes, SHA-256 `6524dce9599f086ac7474452abf868fdd850b432257479f4f225f85295c8c3ba`. O MD5 `7d99a523752703b140fd6a49e0376205` confere com a entrada histórica de terceiro no repositório. Fonte oficial para a revisão de 2006, não uma nova versão: o aplicativo se identifica como 1.1, embora o título da ficha diga 1.0. A interface tem somente English.lproj; os outros idiomas se referem a opções de codificação, não instaladores distintos.

## Kits de desenvolvimento do espelho histórico do FTP da Apple

As imagens foram baixadas individualmente e os binários PowerPC identificados sem execução. Image Capture (edição Panther) e Directory Services coincidem byte a byte com o [DVD original de abril de 2005 preservado](https://archive.org/details/Developer_Connection_Developer_DVD_Series_April_2005). Os links abaixo são do espelho, não downloads ativos da Apple.

| Kit | Bytes | SHA-256 | Escopo comprovado |
|---|---:|---|---|
| [Image Capture SDK 1.0](https://ftpmirror.your.org/pub/misc/apple/ftp.apple.com/developer/Development_Kits/ImageCaptureSDK1.0.dmg) | 1.474.573 | `3cebffc09aac363a10ca0f56f2072dd7ab448f4d94ee036d8761cdbdfaa69b5d` | Manual de janeiro de 2002, câmeras USB e APIs de 10.0/10.1. |
| [Image Capture SDK 2.0](https://ftpmirror.your.org/pub/misc/apple/ftp.apple.com/developer/Development_Kits/Image_Capture_SDK2.0.dmg) | 3.453.384 | `7f959f9f2f47e63657f6009eabea6c9d09a35859b50537a7c051f941b04687f0` | Manual de outubro de 2002, módulos de câmera/scanner USB e FireWire; o exemplo Camera Capabilities exige 10.1+. |
| [Image Capture SDK, edição Panther](https://ftpmirror.your.org/pub/misc/apple/ftp.apple.com/developer/Development_Kits/Image_Capture_SDK.dmg) | 10.573.761 | `67f821a46e7abc9e4f57bcf3653587266643d85afc453f044514d293124aab33` | Manual de novembro de 2003 diferencia Panther de Jaguar e inclui TWAIN; sem número de versão presumido. |
| [Image Capture SDK, edição Tiger](https://ftpmirror.your.org/pub/misc/apple/ftp.apple.com/developer/Development_Kits/ImageCapture_Tiger_SDK.dmg) | 4.878.063 | `84e682d1ead3f4d47def9e1c9424b89dcfece9c136d15472ac7550b88053568f` | Manual de maio de 2005 aborda APIs novas de 10.4; ferramentas e exemplos PPC. |
| [Directory Services SDK 1.0](https://ftpmirror.your.org/pub/misc/apple/ftp.apple.com/developer/Development_Kits/DirectoryServicesSDKv1.0.dmg) | 791.936 | `6f7377128ec6effd8dce07e74045feed489576a7b1b78196f99cd1d60ad88bb6` | Desenvolvimento em 10.1+ com Project Builder 1.1+; apps e plug-ins construídos com as amostras podem rodar desde 10.0. |

As versões de Mac OS X citadas para Image Capture dizem respeito às APIs, documentação e exemplos conferidos, não a um requisito mínimo único para cada kit.
