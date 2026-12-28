# Mac OS X PowerPC: três betas do Safari e Xcode 2.4 (28/12/2026, 05h18 BRT)

Base `d6380fc` e branches de acervo. Os quatro arquivos são de preservação, sem alteração na rota de instalação. Os produtos foram identificados dentro das imagens, sem execução de binários.

## Safari para Jaguar

São aplicativos avulsos PowerPC de 32 bits, não PKGs. As fontes são cópias preservadas da distribuição da Apple, não downloads ativos da Apple. Para cada imagem, dois GETs completos coincidiram; o build vem do Info.plist de `com.apple.Safari`.

| Versão (build) | Download arquivado | Bytes do download | SHA-256 do download |
|---|---|---:|---|
| 0.8.1 (51), janeiro | [Safari.dmg.bin](https://web.archive.org/web/20060115204103id_/http://a1408.g.akamai.net:80/7/1408/1388/20030110/akamai.info.apple.com/Safari/us/061-0395.20030110.sF54b/Safari.dmg.bin) | 3.099.648 | `d0267d4c1ce591f9cfce53c5cbfc70bc28d6af0a4452318af6b8597281cdaed2` |
| 0.8.2 (60), fevereiro | [Safari.dmg.bin](https://web.archive.org/web/20040825063149id_/http://a1408.g.akamai.net:80/7/1408/1388/20030212/akamai.info.apple.com/Safari/us/061-0425.20030212.SaRe2/Safari.dmg.bin) | 3.037.568 | `e885b6318b2177dbbe8e9af7b97338149ae3696fb66bce7c27b02e5ac6419a84` |
| 0.9 (73), Public Beta 2 de abril | [1.0SafariBeta2.dmg](https://web.archive.org/web/20051028092632id_/http://appledownload.speedera.net:80/Safari/0Z/061-0559.20030416.45h98/1.0SafariBeta2.dmg) | 3.912.097 | `1646eb9e65f7d6f8ab7c95ae6ad8b974c62277ee4b65a0253ef0b7d294e06eeb` |

Nos dois MacBinary, separe o invólucro da imagem: DMG interno de janeiro, 3.099.445 bytes, SHA-256 `060236c7944997c9f87106195a5af68a7e8eaf37fa3c22f8d03b0a2a16f6fd96`; DMG interno de fevereiro, 3.037.344 bytes, SHA-256 `678b8ec4fe68deaae6bfa0da32c42f19be984016076692828ca6f2f366c3b8ee`. A Beta 2 de abril usa cabeçalho UDIF no início e não é o build 74 de maio. A [Apple](https://www.apple.com/newsroom/2003/04/11Apple-Releases-Safari-Beta-2/) anunciou Mac OS X 10.2 ou posterior, com otimização para 10.2.3 ou posterior. O Wayback pode responder de forma intermitente; confira bytes e hash, não apenas o status HTTP.

## Xcode Tools 2.4 para Tiger

- [Xcode Tools 2.4 (8K1079) no Internet Archive](https://archive.org/download/apple-xcode-2.4-8k1079-for-macos/xcode_2.4_8k1079_6936199.dmg). 983.820.084 bytes, SHA-256 `8dc1d7ad895ec5a1418f67bfa9c173b7adfe3ccfaa71c241eed68beea87d5a15`, SHA-1 `6c28120018125eb98de1d38035f89052ea1a4ad2` igual ao metadado do arquivo.
- O documento interno diz 2.4 Release, não 2.4.1. Para instalação normal, a imagem pede volume de inicialização com Mac OS X 10.4.x; os alvos de compilação incluem 10.2/10.3 e Universal para PowerPC/Intel em Tiger. A versão interna 3.1 do recibo não é a versão do produto.
- A auditoria do repositório mencionava 2.4 por nome, mas não tinha este download verificado. É uma cópia preservada, não link direto ativo da Apple.
