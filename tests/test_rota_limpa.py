#!/usr/bin/env python3
"""Testes da rota limpa calculada (app/rota_limpa.py). Só biblioteca padrão.

  python3 -m unittest discover -s tests -v

Com TESTES_REDE=1 também baixa 4 pacotes reais pequenos da Apple e os analisa (no macOS
pelo hdiutil/pkgutil; fora dele pelo 7-Zip, se houver).
"""
from __future__ import annotations

import csv
import hashlib
import io
import os
import plistlib
import shutil
import struct
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))
import baixador_macosx_ppc as app  # noqa: E402
import rota_limpa as rl  # noqa: E402

REDE = os.environ.get("TESTES_REDE") == "1"
MAC = sys.platform == "darwin"


# --------------------------------------------------------------------------------------
# Gerador mínimo de Archive.bom (o mesmo formato que scripts/maclib/bom.py lê)
# --------------------------------------------------------------------------------------
def gerar_bom(arquivos: dict) -> bytes:
    """arquivos: {"System/Library/x": (mtime, checksum, tamanho)} -> bytes de um BOMStore."""
    blocos = [b""]  # bloco 0 é nulo

    def novo(dados: bytes) -> int:
        blocos.append(dados)
        return len(blocos) - 1

    ids, nomes, pares = {}, {}, []
    proximo = [1]

    def entrada(caminho: str, tipo: int, mtime=0, ck=0, tam=0):
        if caminho in ids:
            return ids[caminho]
        pai = 0
        if caminho != ".":
            pai = entrada(caminho.rsplit("/", 1)[0] if "/" in caminho else ".", 2)
        fid = proximo[0]
        proximo[0] += 1
        ids[caminho] = fid
        info2 = struct.pack(">BBHHIIIIBI", tipo, 0, 0, 0o100644 if tipo == 1 else 0o40755,
                            0, 0, mtime, tam, 0, ck) + struct.pack(">I", 0)
        i2 = novo(info2)
        i1 = novo(struct.pack(">II", fid, i2))
        nome = caminho.rsplit("/", 1)[-1].encode() + b"\0"
        nf = novo(struct.pack(">I", pai) + nome)
        pares.append((i1, nf))
        return fid

    entrada(".", 2)
    for p, (mt, ck, tam) in sorted(arquivos.items()):
        entrada("./" + p, 1, mt, ck, tam)
    folha = struct.pack(">HHII", 1, len(pares), 0, 0) + b"".join(struct.pack(">II", a, b)
                                                               for a, b in pares)
    folha_idx = novo(folha)
    arvore = novo(b"tree" + struct.pack(">IIIIB", 1, folha_idx, 4096, len(pares), 0))
    corpo, enderecos, pos = io.BytesIO(), [], 32
    for b in blocos:
        enderecos.append((pos if b else 0, len(b)))
        corpo.write(b)
        pos += len(b)
    indice = struct.pack(">I", len(blocos)) + b"".join(struct.pack(">II", a, n) for a, n in enderecos)
    nome_var = b"Paths"
    vars_ = struct.pack(">I", 1) + struct.pack(">IB", arvore, len(nome_var)) + nome_var
    idx_off = 32 + len(corpo.getvalue())
    vars_off = idx_off + len(indice)
    cab = b"BOMStore" + struct.pack(">6I", 1, len(blocos), idx_off, len(indice), vars_off, len(vars_))
    return cab + corpo.getvalue() + indice + vars_


def pacote_tar(destino: Path, nome_pkg: str, arquivos: dict, instalacao_check: str = "",
               info_extra: dict | None = None, readme: str = "", scripts: dict | None = None) -> None:
    """Grava um .tar com um bundle <nome_pkg>/Contents/{Info.plist, Archive.bom, Resources/...}."""
    info = {"CFBundleIdentifier": f"com.apple.pkg.{nome_pkg[:-4]}", "CFBundleShortVersionString": "1.0"}
    info.update(info_extra or {})
    membros = {
        f"{nome_pkg}/Contents/Info.plist": plistlib.dumps(info),
        f"{nome_pkg}/Contents/Archive.bom": gerar_bom(arquivos),
        f"{nome_pkg}/Contents/Archive.pax.gz": b"\x1f\x8b payload que nunca e lido",
    }
    if instalacao_check:
        membros[f"{nome_pkg}/Contents/Resources/InstallationCheck"] = instalacao_check.encode()
        membros[f"{nome_pkg}/Contents/Resources/English.lproj/InstallationCheck.strings"] = \
            '"18" = "This update requires Mac OS X version 10.3.";'.encode("utf-16")
    if readme:
        membros[f"{nome_pkg}/Contents/Resources/English.lproj/ReadMe.rtf"] = readme.encode("mac_roman")
    for nome, conteudo in (scripts or {}).items():  # ex.: {"postflight_actions/remove_jsa": "..."}
        membros[f"{nome_pkg}/Contents/Resources/{nome}"] = conteudo.encode()
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(destino, "w") as tf:
        for nome, dados in membros.items():
            ti = tarfile.TarInfo(nome)
            ti.size = len(dados)
            tf.addfile(ti, io.BytesIO(dados))


PANTHER_CHECK = '''#!/usr/bin/perl
DO_CHECKS: {
    if(CheckVersion("$SYSTEM_VERS", "10.3", "ProductVersion", "<")) { $EXIT_VALUE = 18; last; }
    if(CheckVersion("$SYSTEM_VERS", "10.4", "ProductVersion", ">=")) { $EXIT_VALUE = 18; last; }
}
'''


def item(id_, os_="10.3", categoria="Segurança", decisao="INSTALAR", nome=None, arquivo=None):
    arquivo = arquivo or f"{id_}.tar"
    pastas = {"10.1": "02_10.1_Puma", "10.3": "04_10.3_Panther"}
    cat = {"Segurança": "02_Seguranca", "Sistema e Combos": "01_Sistema_e_Combos",
           "Java e Runtimes": "03_Java_e_Runtimes", "Aplicativos": "04_Aplicativos"}[categoria]
    return {"id": id_, "os_codigo": os_, "os_nome": f"{os_} teste", "categoria": categoria,
            "decisao": decisao, "nome_oficial": nome or id_, "arquivo_destino": arquivo,
            "caminho_relativo": f"{pastas[os_]}/{cat}/{arquivo}", "download_direto": True,
            "tipo_fonte": "apple_oficial"}


def ficha(arquivos=None, regras=None, nomes=None, data=None, scripts=None):
    arquivos = arquivos or {}
    return {"arquivos": {p: [mt, ck] for p, (mt, ck) in arquivos.items()}, "scripts": scripts or {},
            "regras": regras or [], "recibos_citados": [], "mensagens": [], "readme": "",
            "mencoes": [], "frases_substituicao": [],
            "pacotes": [{"nome": n, "identificador": None, "subpacotes": []} for n in (nomes or [])],
            "data_pacote": data if data is not None else max((v[0] for v in arquivos.values()), default=0)}


def recusa(op, valor):
    return {"tipo": "sistema", "chave": "ProductVersion", "op": op, "valor": valor, "efeito": "recusa",
            "texto": f"recusa se ProductVersion {op} {valor}"}


def decisoes(entradas):
    return {e["item"]["id"]: e["decisao"] for e in entradas}


class TestCalculoDaRota(unittest.TestCase):
    """A lógica pura, com fichas montadas à mão."""

    def test_pacote_mais_novo_que_traz_todos_os_arquivos_cobre_o_antigo(self):
        ents = [{"item": item("2007-007"), "ficha": ficha({"a": (100, 1), "b": (100, 2)})},
                {"item": item("2007-008"), "ficha": ficha({"a": (200, 3), "b": (200, 4), "c": (200, 5)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents), {"2007-007": rl.PULAR_COBERTO, "2007-008": rl.INSTALAR})
        self.assertEqual(ents[0]["coberto_por"], "2007-008")
        self.assertIn("2 arquivo", ents[0]["motivo"])

    def test_sobreposicao_parcial_mantem_os_dois(self):
        ents = [{"item": item("a"), "ficha": ficha({"x": (100, 1), "y": (100, 2)})},
                {"item": item("b"), "ficha": ficha({"x": (200, 3), "z": (200, 4)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(set(decisoes(ents).values()), {rl.INSTALAR})
        self.assertEqual([e["ordem"] for e in ents], [1, 2])

    def test_arquivo_mais_antigo_no_outro_pacote_nao_conta_como_cobertura(self):
        ents = [{"item": item("novo"), "ficha": ficha({"x": (300, 1)})},
                {"item": item("velho"), "ficha": ficha({"x": (100, 2), "y": (100, 3)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents)["novo"], rl.INSTALAR)

    def test_pacotes_identicos_ficam_um_so(self):
        f = {"x": (100, 7)}
        ents = [{"item": item("copia", decisao="CONDICIONAL"), "ficha": ficha(f)},
                {"item": item("oficial", decisao="INSTALAR"), "ficha": ficha(f)}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents), {"copia": rl.PULAR_IDENTICO, "oficial": rl.INSTALAR})

    def test_combo_avaliado_na_base_e_delta_coberto_por_ele(self):
        combo = item("10.3-sys-combo-10.3.9", categoria="Sistema e Combos", nome="Combo 10.3.9")
        delta = item("10.3-sys-delta", categoria="Sistema e Combos", decisao="PULAR — COMBO")
        ents = [{"item": combo, "ficha": ficha({"k": (500, 1), "l": (500, 2)},
                                               [recusa(">=", "10.3.9"), recusa("<", "10.3")])},
                {"item": delta, "ficha": ficha({"k": (400, 3)}, [recusa("<", "10.3.8")])},
                {"item": item("su"), "ficha": ficha({"s": (600, 4)}, [recusa("<", "10.3")])}]
        rl.calcular_rota(ents, "10.3")
        d = decisoes(ents)
        self.assertEqual(d["10.3-sys-combo-10.3.9"], rl.INSTALAR)
        self.assertEqual(d["10.3-sys-delta"], rl.PULAR_COMBO)
        self.assertEqual(d["su"], rl.INSTALAR)
        ordem = {e["item"]["id"]: e["ordem"] for e in ents}
        self.assertLess(ordem["10.3-sys-combo-10.3.9"], ordem["su"])
        self.assertTrue(all(e["concorda_catalogo"] for e in ents))

    def test_pacote_so_para_o_sistema_original_vai_antes_do_combo(self):
        combo = item("10.1-sys-combo-10.1.5", os_="10.1", categoria="Sistema e Combos")
        ents = [{"item": combo, "ficha": ficha({"k": (500, 1)}, [recusa(">=", "10.1.5")])},
                {"item": item("su-v10.1", os_="10.1"), "ficha": ficha({"s": (100, 2)}, [recusa(">", "10.1")])}]
        rl.calcular_rota(ents, "10.1")
        self.assertEqual(decisoes(ents)["su-v10.1"], rl.ANTES_COMBO)
        self.assertEqual({e["item"]["id"]: e["ordem"] for e in ents},
                         {"su-v10.1": 1, "10.1-sys-combo-10.1.5": 2})

    def test_pacote_de_outra_geracao_nao_instala(self):
        ents = [{"item": item("so-tiger"), "ficha": ficha({"x": (1, 1)}, [recusa("<", "10.4")])}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents)["so-tiger"], rl.NAO_INSTALA)
        self.assertFalse(ents[0]["concorda_catalogo"])

    def test_recibo_exigido_traz_o_pacote_de_volta(self):
        base = {"item": item("safari-1.3.1"), "ficha": ficha({"s": (100, 1)}, nomes=["SafariUpdate1.3.1.pkg"])}
        exige = {"tipo": "recibo", "alvo": "SafariUpdate1.3.1.pkg", "existe": True,
                 "texto": "exige SafariUpdate1.3.1.pkg"}
        novo = {"item": item("safari-1.3.2"), "ficha": ficha({"s": (200, 2)}, [exige])}
        ents = [base, novo]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents), {"safari-1.3.1": rl.INSTALAR, "safari-1.3.2": rl.INSTALAR})
        self.assertIn("precisa estar instalado antes", base["motivo"])

    def test_recusa_por_recibo_de_outro_pacote(self):
        recusa_recibo = {"tipo": "recibo", "alvo": "SecUpd2005-009Pan.pkg", "existe": False,
                         "texto": "recusa se existir SecUpd2005-009Pan.pkg"}
        ents = [{"item": item("antigo"), "ficha": ficha({"x": (100, 1)}, [recusa_recibo])},
                {"item": item("novo"), "ficha": ficha({"y": (200, 2)}, nomes=["SecUpd2005-009Pan.pkg"])}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents), {"antigo": rl.PULAR_COBERTO, "novo": rl.INSTALAR})

    def test_sem_bom_e_sem_arquivo(self):
        ents = [{"item": item("vazio"), "ficha": ficha({})},
                {"item": item("quebrado"), "ficha": None, "erro": "hdiutil não abriu"}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents), {"vazio": rl.SEM_ARQUIVOS, "quebrado": rl.NAO_ANALISADO})
        self.assertEqual(ents[1]["motivo"], "hdiutil não abriu")


class TestLeitura(unittest.TestCase):
    def test_regras_do_installationcheck(self):
        r = rl._regras_do_script(PANTHER_CHECK + 'if(!CheckVersion("$SYSTEM_VERS", "10.3.9", '
                                 '"ProductVersion", ">=")) { $EXIT_VALUE = 18; }', "InstallationCheck")
        self.assertEqual([(x["op"], x["valor"], x["efeito"]) for x in r],
                         [("<", "10.3", "recusa"), (">=", "10.4", "recusa"), (">=", "10.3.9", "exige")])
        f = {"regras": r}
        self.assertEqual(rl.instala_em(f, "10.3.9")[0], True)
        self.assertEqual(rl.instala_em(f, "10.3.5")[0], False)
        self.assertEqual(rl.instala_em(f, "10.4.11")[0], False)

    def test_ifrequirementdicts(self):
        info = {"IFRequirementDicts": [
            {"SpecType": "plist", "SpecArgument": "/System/Library/CoreServices/SystemVersion.plist",
             "SpecProperty": "ProductVersion", "TestOperator": "ge", "TestObject": "10.3.9",
             "Level": "requires"},
            {"SpecType": "file", "SpecArgument": "/Library/Receipts/SecUpd2007-008Pan.pkg",
             "TestOperator": "eq", "TestObject": False, "Level": "requires"}]}
        r = rl._regras_ifrequirement(info)
        self.assertEqual(r[0]["op"], ">=")
        self.assertEqual((r[1]["tipo"], r[1]["alvo"], r[1]["existe"]), ("recibo", "SecUpd2007-008Pan.pkg", False))

    def test_rtf_vira_texto(self):
        rtf = (r"{\rtf1\mac\ansicpg10000{\fonttbl\f0\fswiss Helvetica;}{\colortbl;\red255\green255\blue255;}"
               r"\deftab720\pard\f0\fs24 Security Update 2007-008 includes\par Security Update 2007-007"
               r"\'8e\par}")
        texto = rl.rtf_para_texto(rtf)
        self.assertEqual(texto, "Security Update 2007-008 includes\nSecurity Update 2007-007é")

    def test_tipos_de_arquivo(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            casos = {"udif": b"\0" * 1000 + b"koly" + b"\0" * 508, "xar": b"xar!" + b"\0" * 100,
                     "hfs": b"\0" * 1024 + b"H+" + b"\0" * 2000,
                     "macbinary": bytes([0, 9]) + b"teste.dmg" + b"\0" * 63 + b"\0" * 9 +
                     (10).to_bytes(4, "big") + b"\0" * 41 + b"0123456789"}
            for esperado, dados in casos.items():
                (d / esperado).write_bytes(dados)
                self.assertEqual(rl.tipo_arquivo(d / esperado), esperado)
            with tarfile.open(d / "a.tar", "w") as tf:
                ti = tarfile.TarInfo("x")
                ti.size = 1
                tf.addfile(ti, io.BytesIO(b"x"))
            self.assertEqual(rl.tipo_arquivo(d / "a.tar"), "tar")

    def test_tar_nao_extrai_para_fora(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            with tarfile.open(d / "mau.tar", "w") as tf:
                for nome in ("../fora.txt", "/abs.txt", "ok/dentro.txt"):
                    ti = tarfile.TarInfo(nome)
                    ti.size = 2
                    tf.addfile(ti, io.BytesIO(b"oi"))
                lk = tarfile.TarInfo("ok/link")
                lk.type = tarfile.SYMTYPE
                lk.linkname = "/etc/passwd"
                tf.addfile(lk)
            rl._extrair_tar_seguro(d / "mau.tar", d / "x")
            self.assertTrue((d / "x" / "ok" / "dentro.txt").is_file())
            self.assertFalse((d / "fora.txt").exists())
            self.assertFalse((d / "x" / "ok" / "link").exists())
            self.assertFalse((d / "x" / "abs.txt").exists())

    def test_bom_gerado_e_lido(self):
        with tempfile.TemporaryDirectory() as d:
            b = Path(d) / "Archive.bom"
            b.write_bytes(gerar_bom({"System/Library/a": (10, 20, 30), "usr/lib/b": (11, 21, 31)}))
            self.assertEqual(rl.arquivos_do_bom(b), {"System/Library/a": [10, 20], "usr/lib/b": [11, 21]})


DIST = """<?xml version="1.0" encoding="utf-8"?>
<installer-script minSpecVersion="1.000000">
<volume-check script='volumeCheck()'/>
<installation-check script="installationCheck()"/>
<script>
function installationCheck() {
    if ((system.compareVersions(system.version.ProductVersion, "10.4.11") &lt; 0) ||
        (system.compareVersions(system.version.ProductVersion, "10.5.0") &gt;= 0)) {
        my.result.type = 'Fatal';
        return false;
    }
    if (1 == system.compareVersions(my.target.systemVersion.ProductVersion, '10.4.11')) return(false);
    return true;
}
function volumeCheck() {
    if (requisitosComuns()) { return true; }
    return false;
}
function requisitosComuns() {
    if (my.target.systemVersion.ProductVersion != '10.4.11') { return (false); }
    // composta: só evidência
    if ((system.compareVersions(system.version.ProductVersion, '10.4') &gt;= 0) &amp;&amp; isServer()) {
        return false;
    }
    // aninhada: só evidência
    if (0 == system.compareVersions(serverVersion.ProductVersion, '10.4')) {
        if (-1 == system.compareVersions(serverVersion.ProductBuildVersion, '581')) { return false; }
    }
    if (-1 == system.compareVersions(plist.ProductVersion, '10.4.9')) { return false; }
    if (system.compareVersions(system.version.ProductVersion, '10.4.11') == 0) { return true; }
    return true;
}
function precisaAtualizar() {
    if (system.compareVersions(system.version.ProductVersion, '10.4.10') &gt; 0) { return false; }
    return true;
}
function isServer() { return false; }
</script>
<choice id='su' visible='precisaAtualizar()'/>
</installer-script>"""

PERL_EXTRA = """
if (CheckVersion("$SYSTEM_VERS", "10.3.5", "ProductVersion", ">=")) { $precisaCombo = 0; }
if (CheckVersion("$SYSTEM_VERS", "10.3.2", "ProductVersion", "<") ||
    (CheckVersion("$SYSTEM_VERS", "10.3.4", "ProductVersion", ">") && $x)) { $EXIT_VALUE = 18; }
"""


class TestSaidaDo7Zip(unittest.TestCase):
    # Saída real do 7-Zip 26.06 (GitHub Actions, Windows) ao abrir o SecUpd2006-005Pan.dmg.
    ATALHOS = (
        "ERRORS:\n"
        "ERROR: Dangerous link path was ignored : Security Update 2006-005\\SecUpd2006-005Pan.pkg"
        "\\Contents\\Resources\\SecUpd2006-005Pan.bom : ..\\Archive.bom\n"
        "ERROR: Dangerous link path was ignored : Security Update 2006-005\\SecUpd2006-005Pan.pkg"
        "\\Contents\\Resources\\SecUpd2006-005Pan.pax.gz : ..\\Archive.pax.gz\n"
        "\nSub items Errors: 2\n\nArchives with Errors: 1\n")

    def test_atalho_perigoso_ignorado_nao_e_erro(self):
        erros, atalhos = rl._erros_do_7z(self.ATALHOS)
        self.assertEqual(erros, [])
        self.assertEqual(len(atalhos), 2)

    def test_erro_de_verdade_continua_erro(self):
        saida = self.ATALHOS + "ERROR: Data Error : x.hfs\nCan not open the file as archive\n"
        erros, atalhos = rl._erros_do_7z(saida)
        self.assertEqual(len(erros), 2)
        self.assertEqual(len(atalhos), 2)


class TestRegrasDoInstaller(unittest.TestCase):
    """Leitura conservadora de Distribution/.dist e InstallationCheck (Perl)."""

    def test_distribution_so_conta_recusas_claras_das_funcoes_de_verificacao(self):
        regras = rl._regras_distribution(DIST)
        sistema = sorted((r["origem"], r["op"], r["valor"]) for r in regras if r["tipo"] == "sistema")
        self.assertEqual(sistema, [
            ("Distribution:installationCheck()", "<", "10.4.11"),
            ("Distribution:installationCheck()", ">", "10.4.11"),
            ("Distribution:installationCheck()", ">=", "10.5.0"),
            ("Distribution:requisitosComuns()", "!=", "10.4.11"),
        ])
        self.assertTrue(all(r["efeito"] == "recusa" for r in regras if r["tipo"] == "sistema"))
        # precisaAtualizar() só decide se o Software Update mostra o item: não conta
        self.assertFalse(any("10.4.10" in r["texto"] for r in regras))
        self.assertTrue(any(r["tipo"] == "outro" and "compostas" in r["texto"] for r in regras))

    def test_recusa_nao_vira_exigencia_invertida(self):
        f = {"regras": rl._regras_distribution(DIST)}
        self.assertTrue(rl.instala_em(f, "10.4.11")[0])
        self.assertFalse(rl.instala_em(f, "10.4.10")[0])
        self.assertFalse(rl.instala_em(f, "10.5")[0])
        self.assertFalse(rl.instala_em(f, "10.4")[0])

    def test_recusa_dentro_de_outro_bloco_vale_so_para_aquele_sistema(self):
        # Como o "Pro Applications Update 2008-05": atende o Tiger (10.4.11+) e o Leopard
        # (10.5.5+); o "exige 10.5.5" está dentro do bloco do Leopard.
        dist = ("<volume-check script=\"volumeCheck()\"/><script>"
                "function isTiger() { if ((system.compareVersions(my.target.systemVersion.ProductVersion, '10.4') &gt;= 0) "
                "&amp;&amp; (system.compareVersions(my.target.systemVersion.ProductVersion, '10.5') &lt; 0)) { return true; } return false; }"
                "function isLeopard() { if ((system.compareVersions(my.target.systemVersion.ProductVersion, '10.5') &gt;= 0) "
                "&amp;&amp; (system.compareVersions(my.target.systemVersion.ProductVersion, '10.6') &lt; 0)) { return true; } return false; }"
                "function volumeCheck() {"
                " if (system.compareVersions(my.target.systemVersion.ProductVersion, '10.4') == -1) { my.result.type = 'Fatal'; return false; }"
                " if (isTiger()) { if (system.compareVersions(my.target.systemVersion.ProductVersion, '10.4.11') == -1) { return false; } }"
                " if (isLeopard()) { if (system.compareVersions(my.target.systemVersion.ProductVersion, '10.5.5') == -1) { return false; } }"
                " return true; }</script>")
        regras = rl._regras_distribution(dist)
        sistema = [(r["op"], r["valor"]) for r in regras if r["tipo"] == "sistema"]
        self.assertEqual(sistema, [("<", "10.4")])
        f = {"regras": regras}
        self.assertTrue(rl.instala_em(f, "10.4.11")[0])
        self.assertTrue(rl.instala_em(f, "10.5.8")[0])
        self.assertFalse(rl.instala_em(f, "10.3.9")[0])
        self.assertTrue(any(r["tipo"] == "outro" for r in regras))  # as de dentro viram evidência

    def test_recusa_depois_de_um_aceite_antecipado_nao_conta(self):
        # Como o "Aluminum Keyboard Software Update 2.0": serve do 10.5.8 ao 10.6, e só depois
        # recusa abaixo do 10.6.2 (para quem já está no 10.6).
        dist = ("<installation-check script='InstallationCheck()'/><script>"
                "function InstallationCheck() { return rootVolumeOSGood(); }"
                "function rootVolumeOSGood() {"
                " if (-1 == system.compareVersions(system.version.ProductVersion, '10.5.8')) { return false; }"
                " if (-1 == system.compareVersions(system.version.ProductVersion, '10.6')) { return true; }"
                " if (-1 == system.compareVersions(system.version.ProductVersion, '10.6.2')) { return false; }"
                " return false; }</script>")
        regras = rl._regras_distribution(dist)
        self.assertEqual([(r["op"], r["valor"]) for r in regras if r["tipo"] == "sistema"],
                         [("<", "10.5.8")])
        self.assertTrue(rl.instala_em({"regras": regras}, "10.5.8")[0])

    def test_funcao_chamada_dentro_de_um_if_nao_vira_recusa_geral(self):
        dist = ("<volume-check script='vc()'/><script>"
                "function vc() { if (isSnow()) { return checaSnow(); } return true; }"
                "function isSnow() { return true; }"
                "function checaSnow() { if (system.compareVersions(system.version.ProductVersion, '10.6.2') &lt; 0) "
                "{ return false; } return true; }</script>")
        regras = rl._regras_distribution(dist)
        self.assertFalse([r for r in regras if r["tipo"] == "sistema"])
        self.assertTrue(rl.instala_em({"regras": regras}, "10.5.8")[0])

    def test_condicao_nao_entendida_nao_tira_o_pacote_da_rota(self):
        dist = ("<installation-check script='ic()'/><script>function ic() {"
                "if (system.compareVersions(system.version.ProductVersion, '10.5') &lt; 0 &amp;&amp; x()) "
                "{ return false; } return true; }</script>")
        f = {"regras": rl._regras_distribution(dist)}
        self.assertTrue(rl.instala_em(f, "10.4.11")[0])
        self.assertEqual([r["tipo"] for r in f["regras"]], ["outro"])

    def test_perl_so_conta_if_que_sai_com_erro(self):
        regras = rl._regras_do_script(PANTHER_CHECK + PERL_EXTRA, "InstallationCheck")
        sistema = [(r["op"], r["valor"]) for r in regras if r["tipo"] == "sistema"]
        self.assertEqual(sistema, [("<", "10.3"), (">=", "10.4"), ("<", "10.3.2")])
        outros = sorted(r["valor"] for r in regras if r["tipo"] == "outro")
        self.assertEqual(outros, ["10.3.4", "10.3.5"])


class TestCache(unittest.TestCase):
    def test_falha_nao_fica_no_cache_e_e_tentada_de_novo(self):
        import json
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            it = item("10.3-sec-x", nome="SU x")
            pacote_tar(base / it["caminho_relativo"], "SecUpdX.pkg", {"a": (1, 1, 1)}, PANTHER_CHECK)
            with mock.patch.object(rl, "analisar_arquivo",
                                   side_effect=rl.ErroAnalise("7-Zip ausente (simulado)")):
                r1 = rl.analisar_pasta(base, [it], ["10.3"])
            self.assertEqual(r1["versoes"]["10.3"][0]["decisao"], rl.NAO_ANALISADO)
            cache = json.loads((base / rl.NOME_CACHE).read_text(encoding="utf-8"))
            self.assertEqual(cache["fichas"], {})
            vistos = []
            r2 = rl.analisar_pasta(base, [it], ["10.3"], lambda n, t, i: vistos.append(i["id"]))
            self.assertEqual(vistos, ["10.3-sec-x"])
            self.assertEqual(r2["versoes"]["10.3"][0]["decisao"], rl.INSTALAR)
            cache = json.loads((base / rl.NOME_CACHE).read_text(encoding="utf-8"))
            self.assertEqual(len(cache["fichas"]), 1)
            self.assertTrue(all(v.get("ficha") and "erro" not in v for v in cache["fichas"].values()))

    def test_cache_de_versao_antiga_e_ignorado(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            it = item("10.3-sec-y", nome="SU y")
            pacote_tar(base / it["caminho_relativo"], "SecUpdY.pkg", {"a": (1, 1, 1)}, PANTHER_CHECK)
            st = (base / it["caminho_relativo"]).stat()
            chave = f"{it['caminho_relativo']}|{st.st_size}|{st.st_mtime_ns}"
            (base / rl.NOME_CACHE).write_text(json.dumps(
                {"versao": 2, "fichas": {chave: {"ficha": None, "erro": "falha antiga"}}}),
                encoding="utf-8")
            r = rl.analisar_pasta(base, [it], ["10.3"])
            self.assertEqual(r["versoes"]["10.3"][0]["decisao"], rl.INSTALAR)


class TestPastaDeVerdade(unittest.TestCase):
    """De ponta a ponta numa pasta com .tar montados aqui (funciona em qualquer sistema)."""

    def test_analisa_pasta_e_grava_relatorios(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            itens = [item("10.3-sec-2007-007", decisao="PULAR — SUBSTITUÍDO", nome="SU 2007-007"),
                     item("10.3-sec-2007-008", nome="SU 2007-008"),
                     item("10.3-sec-2006-005", nome="SU 2006-005"),
                     item("10.3-sec-nao-baixado", nome="não baixado")]
            pacote_tar(base / itens[0]["caminho_relativo"], "SecUpd2007-007Pan.pkg",
                       {"usr/bin/a": (100, 1, 5), "usr/bin/b": (100, 2, 5)}, PANTHER_CHECK,
                       readme=r"{\rtf1 Security Update 2007-007 includes 2007-006\par}")
            pacote_tar(base / itens[1]["caminho_relativo"], "SecUpd2007-008Pan.pkg",
                       {"usr/bin/a": (200, 3, 5), "usr/bin/b": (200, 4, 5), "usr/bin/c": (200, 5, 5)},
                       PANTHER_CHECK)
            pacote_tar(base / itens[2]["caminho_relativo"], "SecUpd2006-005Pan.pkg",
                       {"System/Library/Extensions/AirPort": (50, 9, 5)}, PANTHER_CHECK)
            vistos = []
            res = rl.analisar_pasta(base, itens, ["10.3"], lambda n, t, it: vistos.append(it["id"]))
            self.assertEqual(len(vistos), 3)
            d10_3 = decisoes(res["versoes"]["10.3"])
            self.assertEqual(d10_3, {"10.3-sec-2007-007": rl.PULAR_COBERTO,
                                     "10.3-sec-2007-008": rl.INSTALAR,
                                     "10.3-sec-2006-005": rl.INSTALAR})
            self.assertEqual(res["nao_baixados"]["10.3"], 1)
            e7 = next(e for e in res["versoes"]["10.3"] if e["item"]["id"] == "10.3-sec-2007-007")
            self.assertIn("Security Update 2007-007", e7["ficha"]["mencoes"])
            self.assertIn("This update requires Mac OS X version 10.3.", e7["ficha"]["mensagens"])
            saidas = rl.gravar_relatorios(res, base)
            html = saidas["html"].read_text(encoding="utf-8")
            self.assertIn("Não precisa instalar", html)
            self.assertIn("SU 2007-007", html)
            self.assertIn(rl.PULAR_COBERTO, saidas["csv"].read_text(encoding="utf-8-sig"))
            # 2.ª vez usa o cache (não reabre nada) e dá o mesmo resultado
            vistos.clear()
            res2 = rl.analisar_pasta(base, itens, ["10.3"], lambda n, t, it: vistos.append(it["id"]))
            self.assertEqual(decisoes(res2["versoes"]["10.3"]), d10_3)
            self.assertTrue((base / rl.NOME_CACHE).is_file())

    def test_opcao_analisar_da_linha_de_comando(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            itens = app.carregar_catalogo(app.localizar_catalogo())[1]
            alvo = next(i for i in itens if i["id"] == "10.3-drv-desktop-video-1.2.1")
            pacote_tar(base / alvo["caminho_relativo"], "DesktopVideoOutUpdate.pkg",
                       {"System/Library/Extensions/x.kext": (1, 1, 1)}, PANTHER_CHECK)
            import contextlib
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                codigo = app.main(["--analisar", "--destino", str(base), "--versoes", "10.3"])
            self.assertEqual(codigo, 0, saida.getvalue())
            self.assertIn(rl.NOME_HTML, saida.getvalue())
            self.assertTrue((base / rl.NOME_HTML).is_file())


class TestBotaoDaJanela(unittest.TestCase):
    """O botão "Ver o Que Instalar" roda em segundo plano e mostra o resultado."""

    app = None

    def setUp(self):
        try:
            import tkinter as tk
            from tkinter import filedialog, font, ttk
            from tkinter.scrolledtext import ScrolledText
            self.root = tk.Tk()
        except Exception as e:  # sem tkinter ou sem tela
            if os.environ.get("EXIGIR_GUI") == "1":
                raise
            self.skipTest(f"sem interface gráfica: {e}")
        self.addCleanup(self.fechar_janela)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        import queue
        from unittest import mock
        self.caixas = mock.Mock()
        self.caixas.askyesno.return_value = False  # não abre o navegador no teste
        itens = app.carregar_catalogo(app.localizar_catalogo())[1]
        por_id = {i["id"]: i for i in itens}
        for id_, nome, arq in (("10.3-sec-2007-007", "SecUpd2007-007Pan.pkg", {"a": (100, 1, 1)}),
                               ("10.3-sec-2007-008", "SecUpd2007-008Pan.pkg",
                                {"a": (200, 2, 1), "b": (200, 3, 1)})):
            pacote_tar(app.destino_do_item(self.base, por_id[id_]), nome, arq, PANTHER_CHECK)
        self.app = app.App(self.root, tk, ttk, filedialog, self.caixas, font, ScrolledText, queue,
                           app.localizar_catalogo(), {}, itens, self.base)

    def fechar_janela(self):
        """O Tk só pode ser descartado na thread que o criou: recolhe a janela aqui, antes que o
        coletor de lixo rode na thread da análise do teste seguinte."""
        import gc
        if self.app and self.app.analise:
            self.app.analise.join(30)
        for tarefa in self.root.tk.splitlist(self.root.tk.call("after", "info")):
            self.root.tk.call("after", "cancel", tarefa)  # o destroy() apaga o comando
        self.root.destroy()
        self.root = self.app = None
        gc.collect()

    def test_analisa_pela_janela(self):
        import time
        self.app.analisar_rota()
        self.assertEqual(str(self.app.btn_analisar["state"]), "disabled")
        fim = time.monotonic() + 60
        while time.monotonic() < fim and str(self.app.btn_analisar["state"]) == "disabled":
            self.root.update()
            time.sleep(0.05)
        self.assertEqual(str(self.app.btn_analisar["state"]), "normal")
        self.assertTrue(self.caixas.askyesno.called)
        texto = self.caixas.askyesno.call_args[0][1]
        self.assertIn("instalar 1, não precisa 1", texto)
        self.assertEqual(self.app.btn_analisar["text"], "Ver o Que Instalar")
        self.assertTrue((self.base / rl.NOME_HTML).is_file())
        self.assertIn("O que instalar", self.app.txt_log.get("1.0", "end"))

    def ler(self, pasta):
        import time
        from unittest import mock
        self.app.filedialog = mock.Mock()
        self.app.filedialog.askdirectory.return_value = str(pasta)
        self.app.btn_ler.invoke()
        fim = time.monotonic() + 60
        while time.monotonic() < fim and self.app.analise and str(self.app.btn_ler["state"]) == "disabled":
            self.root.update()
            time.sleep(0.05)
        self.assertEqual(str(self.app.btn_ler["state"]), "normal")

    def test_balao_diz_o_que_e_o_update(self):
        self.app.var_escopo.set("acervo")
        self.app.atualizar_resumo()
        texto = self.app._texto_dica("10.3-app-qt-7.4.5")
        self.assertIn("QuickTime 7.4.5, para vídeo e áudio", texto)
        self.assertIn("Não precisa: use QuickTime 7.5 (Panther)", texto)
        self.assertIn("Opcional", self.app._texto_dica("10.3-app-isync-1.5"))
        self.app.dica.mostrar("10.3-app-qt-7.4.5", 100, 100)
        self.root.update()
        self.assertEqual(self.app.dica.janela.winfo_children()[0]["text"], texto)
        self.app.dica.esconder()
        self.assertIsNone(self.app.dica.janela)

    def test_tela_sem_os_nomes_internos_do_catalogo(self):
        def textos(w):
            for f in w.winfo_children():
                try:
                    yield str(f["text"])
                except self.app.tk.TclError:
                    pass
                yield from textos(f)
        tudo = " ".join(textos(self.root)).upper()
        self.assertNotIn("CONDICIONAL", tudo)
        self.assertNotIn("PULAR", tudo)
        self.assertNotIn("decisao", self.app.tree["columns"])

    def test_ler_meus_arquivos_em_outra_pasta(self):
        for v in self.app.var_versoes.values():
            v.set(False)
        self.app.var_versoes["10.5"].set(True)  # a leitura ignora a seleção e vê todas as versões
        with tempfile.TemporaryDirectory() as d:
            pacote_tar(Path(d) / "sub" / "SecUpdRaro.tar", "R.pkg", {"r": (1, 1, 1)}, PANTHER_CHECK)
            self.ler(d)
            self.assertTrue((Path(d) / rl.NOME_INVENTARIO).is_file())
            self.assertFalse((self.base / rl.NOME_INVENTARIO).exists())
        texto = self.caixas.askyesno.call_args[0][1]
        self.assertIn("Li 1 instalador. 1 o app ainda não sabe baixar.", texto)
        self.assertIn("instalar 1", texto)
        self.assertEqual(self.app.destino(), self.base)  # o destino dos downloads não muda

    def test_ler_pasta_que_nao_aceita_gravacao(self):
        from unittest import mock
        original = rl.gravar_relatorios
        with tempfile.TemporaryDirectory() as d:
            pacote_tar(Path(d) / "SecUpdRaro.tar", "R.pkg", {"r": (1, 1, 1)}, PANTHER_CHECK)

            def gravar(res, base):
                if Path(base) == Path(d):
                    raise PermissionError("somente leitura")
                return original(res, base)
            with mock.patch.object(rl, "gravar_relatorios", gravar):
                self.ler(d)
        self.assertTrue((self.base / rl.NOME_INVENTARIO).is_file())
        self.assertIn(str(self.base), self.caixas.askyesno.call_args[0][1])

    def test_ler_pasta_vazia_ou_desistir(self):
        self.ler("")  # fechou a janela de escolha
        self.assertIsNone(self.app.analise)
        with tempfile.TemporaryDirectory() as d:
            self.ler(d)
        self.assertIn("Não achei nenhum instalador", self.caixas.showinfo.call_args[0][1])


class TestReconhecerDescompactados(unittest.TestCase):
    """O Mac abre sozinho a embalagem de fora: X.tar vira X.pkg.tar, e este vira a pasta X.pkg."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.itens = app.carregar_catalogo(app.localizar_catalogo())[1]

    def pasta_pkg(self, rel, arquivos, check=PANTHER_CHECK, **kw):
        """Grava um .pkg como pasta, do jeito que o Finder deixa."""
        tar = self.base / "provisorio.tar"
        destino = self.base / rel
        pacote_tar(tar, destino.name, arquivos, check, **kw)
        with tarfile.open(tar) as tf:
            tf.extractall(destino.parent)
        tar.unlink()

    def analisar(self):
        res = rl.analisar_pasta(self.base, self.itens)
        return res, {x["arquivo"]: x for x in res["inventario"]}

    def test_reconhece_pelo_nome_e_pelo_tamanho(self):
        r = rl.Reconhecedor(self.itens)
        casos = (("Keynote2.0.2.pkg.tar", 22958080, "10.3-swcdn-061-1820-keynote2.0.2"),
                 ("CompressorUpdate2.0.1.mpkg.tar", 49264640, "10.3-swcdn-061-1857-compressorupdate2.0.1"),
                 ("iPhoto_606.pkg.tar", 7690240, "10.3-app-iphoto-6.0.6"),
                 ("DesktopVideoOutUpdate.pkg", None, "10.3-drv-desktop-video-1.2.1"),
                 ("PMG5FirmwareUpdate.pkg", None, "10.3-fw-pmg5-5.1.8f7"),
                 ("SafariUpdate1.3.1.pkg", None, "10.3-app-safari-1.3.1"),
                 ("Java142Update2.pkg", None, "10.3-rt-java-1.4.2-u2"),
                 ("iCal155.dmg", 6253851, "10.3-app-ical-1.5.5"),
                 ("SecUpd2005-001Pan.dmg", 6670480, "10.3-sec-2005-001"))
        for nome, tam, id_ in casos:
            with self.subTest(nome):
                self.assertEqual([i["id"] for i in r.candidatos(nome, tam, "10.3")], [id_])
        self.assertEqual(r.candidatos("Keynote2.0.2.pkg.tar", 123, "10.3"), [])  # outro conteúdo

    def test_pasta_pkg_entra_na_analise_uma_vez_so(self):
        self.pasta_pkg("Apps/SafariUpdate1.3.1.pkg", {"s": (1, 1, 1)})
        self.pasta_pkg("SafariUpdate1.3.1.pkg", {"s": (1, 1, 1), "outro": (1, 2, 3)})
        res, inv = self.analisar()
        self.assertEqual([e["item"]["id"] for e in res["versoes"]["10.3"]], ["10.3-app-safari-1.3.1"])
        self.assertEqual({x["id_catalogo"] for x in inv.values()}, {"10.3-app-safari-1.3.1"})
        self.assertEqual(len(inv), 2)
        self.assertEqual(res["fora_da_rota"], [])

    def test_so_aceita_uma_versao_intermediaria(self):
        self.pasta_pkg("Raro.pkg", {"r": (1, 1, 1)}, "", info_extra={"IFRequirementDicts": [
            {"Level": "requires", "SpecType": "plist", "TestOperator": "eq", "TestObject": "10.3.7",
             "SpecArgument": "/System/Library/CoreServices/SystemVersion.plist",
             "SpecProperty": "ProductVersion"}]})
        res, _ = self.analisar()
        self.assertEqual([(e["item"]["nome_oficial"], e["decisao"]) for e in res["versoes"]["10.3"]],
                         [("Raro.pkg", rl.NAO_INSTALA)])

    def test_serve_em_varias_versoes_fica_com_a_da_pasta(self):
        self.pasta_pkg("Livre.pkg", {"l": (1, 1, 1)}, "", readme=r"{\rtf1 Conserta a impressora.}")
        res, inv = self.analisar()
        self.assertEqual(len(res["fora_da_rota"]), 1)  # sozinho, não dá para saber
        self.assertIn("Conserta a impressora", inv["Livre.pkg"]["o_que_e"])
        self.pasta_pkg("SafariUpdate1.3.1.pkg", {"s": (1, 1, 1)})
        res, _ = self.analisar()
        self.assertEqual(res["fora_da_rota"], [])
        self.assertEqual({e["item"]["nome_oficial"] for e in res["versoes"]["10.3"]},
                         {"Livre.pkg", "Safari 1.3.1 Update (10.3.9)"})

    def test_x11_do_panther_nao_vira_o_do_tiger(self):
        self.pasta_pkg("X11User.pkg", {"x": (1, 1, 1)})
        res, inv = self.analisar()
        self.assertEqual([e["item"]["id"] for e in res["versoes"]["10.3"]], ["10.3-app-x11-base"])
        self.assertEqual(inv["X11User.pkg"]["id_catalogo"], "10.3-app-x11-base")


@unittest.skipUnless(REDE, "defina TESTES_REDE=1")
class TestPacotesReais(unittest.TestCase):
    """Baixa 4 pacotes pequenos da Apple (~3,5 MB) e analisa de verdade."""

    IDS = ["10.3-sec-2006-005", "10.3-sec-2007-002", "10.3-drv-desktop-video-1.2.1",
           "10.5-sec-2012-003"]

    def test_abre_e_le_pacotes_reais(self):
        if not MAC and not rl.achar_7z():
            self.skipTest("fora do macOS a análise precisa do 7-Zip")
        itens = app.carregar_catalogo(app.localizar_catalogo())[1]
        sel = [i for i in itens if i["id"] in self.IDS]
        self.assertEqual(len(sel), len(self.IDS))
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            for it in sel:
                destino = app.destino_do_item(base, it)
                app.baixar_arquivo(app.url_do_item(it), destino, it.get("tamanho_bytes"), app.Controle())
            res = rl.analisar_pasta(base, itens, ["10.3", "10.5"])
            ents = [e for v in res["versoes"].values() for e in v]
            self.assertEqual(len(ents), len(self.IDS))
            for e in ents:
                self.assertNotEqual(e["decisao"], rl.NAO_ANALISADO, f"{e['item']['id']}: {e['motivo']}")
                self.assertGreater(len(e["ficha"]["arquivos"]), 0, e["item"]["id"])
            su = next(e for e in ents if e["item"]["id"] == "10.3-sec-2006-005")
            self.assertTrue(any(r["texto"].endswith(">= 10.4") for r in su["ficha"]["regras"]))
            self.assertEqual(su["decisao"], rl.INSTALAR)


FICAM = (rl.INSTALAR, rl.ANTES_COMBO, rl.SEM_ARQUIVOS)


def checar_invariantes(teste, entradas):
    """Nada some e nenhum pré-requisito vem depois de quem o exige."""
    fica = [e for e in entradas if e["decisao"] in FICAM]
    for e in entradas:
        if e["decisao"] in (rl.PULAR_COBERTO, rl.PULAR_COMBO, rl.PULAR_IDENTICO) \
                and not e["motivo"].startswith("ele mesmo não aceita"):
            for p, (mt, ck) in (e["ficha"].get("arquivos") or {}).items():
                teste.assertTrue(any(rl._cobre(mt, ck, o["ficha"]["arquivos"].get(p)) for o in fica),
                                 f"{e['item']['id']}: o arquivo {p} sumiu da rota")
    ordem = {e["item"]["id"]: e["ordem"] for e in fica}
    teste.assertEqual(sorted(ordem.values()), list(range(1, len(fica) + 1)))
    nomes = {}
    for o in fica:
        for n in rl._nomes_pacote(o["ficha"]):
            nomes.setdefault(n, o["item"]["id"])
    for e in fica:
        for r in e["ficha"].get("regras", []):
            alvo = nomes.get(str(r.get("alvo", "")).lower())
            if r.get("tipo") == "recibo" and r.get("existe") and alvo and alvo != e["item"]["id"] \
                    and not any("circular" in x for x in e["evidencias"]):
                teste.assertLess(ordem[alvo], ordem[e["item"]["id"]],
                                 f"{alvo} precisa vir antes de {e['item']['id']}")


def exige(alvo):
    return {"tipo": "recibo", "alvo": alvo, "existe": True, "texto": f"exige {alvo}"}


class TestCoberturaCombinada(unittest.TestCase):
    """Pacote coberto pela SOMA dos pacotes que ficam (o caso dos Security Updates do Panther)."""

    def test_soma_de_dois_pacotes_cobre_o_antigo(self):
        ents = [{"item": item("2005-001", nome="SU 2005-001"), "ficha": ficha({"x": (100, 1), "y": (100, 2)})},
                {"item": item("2006-002", nome="SU 2006-002"), "ficha": ficha({"x": (200, 3), "w": (200, 4)})},
                {"item": item("2007-008", nome="SU 2007-008"), "ficha": ficha({"y": (300, 5), "z": (300, 6)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents), {"2005-001": rl.PULAR_COBERTO, "2006-002": rl.INSTALAR,
                                          "2007-008": rl.INSTALAR})
        e = ents[0]
        self.assertEqual(sorted(e["cobertos_por"]), ["2006-002", "2007-008"])
        self.assertEqual(e["coberto_por"], " + ".join(e["cobertos_por"]))
        self.assertIn("soma de", e["motivo"])
        self.assertIn("SU 2006-002 (1 arquivo(s))", e["motivo"])
        self.assertIn("SU 2007-008 (1 arquivo(s))", e["motivo"])
        checar_invariantes(self, ents)

    def test_combo_mais_security_update(self):
        combo = item("10.3-sys-combo-10.3.9", categoria="Sistema e Combos", nome="Combo 10.3.9")
        ents = [{"item": combo, "ficha": ficha({"k": (500, 1)}, [recusa(">=", "10.3.9"), recusa("<", "10.3")])},
                {"item": item("su-antigo"), "ficha": ficha({"k": (400, 2), "s": (400, 3)})},
                {"item": item("su-novo"), "ficha": ficha({"s": (600, 4)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents)["su-antigo"], rl.PULAR_COBERTO)
        self.assertEqual(ents[1]["cobertos_por"][0], "10.3-sys-combo-10.3.9")  # o Combo primeiro
        checar_invariantes(self, ents)

    def test_empate_de_datas_nao_elimina_os_dois(self):
        # Cada um está na soma dos outros dois (mesma data e checksum). Só UM pode sair.
        ents = [{"item": item("a"), "ficha": ficha({"x": (100, 1), "y": (100, 2)})},
                {"item": item("b"), "ficha": ficha({"y": (100, 2), "z": (100, 3)})},
                {"item": item("c"), "ficha": ficha({"x": (100, 1), "z": (100, 3)})}]
        rl.calcular_rota(ents, "10.3")
        d = decisoes(ents)
        self.assertEqual(d, {"a": rl.PULAR_COBERTO, "b": rl.INSTALAR, "c": rl.INSTALAR})
        checar_invariantes(self, ents)

    def test_nao_remove_quando_falta_um_arquivo(self):
        ents = [{"item": item("velho"), "ficha": ficha({"x": (100, 1), "y": (100, 2), "solto": (100, 3)})},
                {"item": item("n1"), "ficha": ficha({"x": (200, 4)})},
                {"item": item("n2"), "ficha": ficha({"y": (200, 5)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(set(decisoes(ents).values()), {rl.INSTALAR})

    def test_script_proprio_mantem_o_pacote(self):
        proprio = {"SecUpd.pkg/postflight": "d1", "SecUpd.pkg/postflight_actions/remove_jsa": "r1"}
        ents = [{"item": item("velho"), "ficha": ficha({"x": (100, 1), "y": (100, 2)}, scripts=proprio)},
                {"item": item("n1"), "ficha": ficha({"x": (200, 3)}, scripts={"N1.pkg/postflight": "d1"})},
                {"item": item("n2"), "ficha": ficha({"y": (200, 4)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents)["velho"], rl.INSTALAR)
        self.assertIn("script de instalação próprio", ents[0]["motivo"])
        self.assertTrue(any("remove_jsa" in x for x in ents[0]["evidencias"]))
        # com o mesmo script num dos que ficam, ele pode sair
        ents[2]["ficha"]["scripts"] = {"N2.pkg/postflight_actions/remove_jsa": "r1"}
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents)["velho"], rl.PULAR_COBERTO)
        checar_invariantes(self, ents)

    def test_opcional_nao_cobre_pacote_da_rota(self):
        app_ = item("itunes", categoria="Aplicativos")
        ents = [{"item": item("su"), "ficha": ficha({"x": (100, 1), "y": (100, 2)})},
                {"item": item("su-novo"), "ficha": ficha({"x": (200, 3)})},
                {"item": app_, "ficha": ficha({"y": (300, 4), "z": (300, 5)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents)["su"], rl.INSTALAR)
        # nem sozinho: um aplicativo com todos os arquivos do SU também não serve
        ents = [{"item": item("su"), "ficha": ficha({"x": (100, 1)})},
                {"item": item("itunes", categoria="Aplicativos"), "ficha": ficha({"x": (300, 2)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents)["su"], rl.INSTALAR)
        # o contrário vale: um opcional pode ser coberto pela rota
        ents = [{"item": item("itunes", categoria="Aplicativos"), "ficha": ficha({"x": (100, 1)})},
                {"item": item("su"), "ficha": ficha({"x": (300, 2)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents)["itunes"], rl.PULAR_COBERTO)

    def test_pasta_de_verdade_com_scripts(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            its = [item("10.3-sec-a", nome="SU A"), item("10.3-sec-b", nome="SU B"),
                   item("10.3-sec-c", nome="SU C")]
            comum = {"postflight": "#!/usr/bin/perl\n# despacha as acoes\n",
                     "postflight_actions/kextRebuild.sh": "#!/bin/sh\ntouch /System/Library/Extensions\n"}
            pacote_tar(base / its[0]["caminho_relativo"], "SecUpdA.pkg",
                       {"usr/bin/x": (100, 1, 1), "usr/bin/y": (100, 2, 1)}, PANTHER_CHECK, scripts=comum)
            pacote_tar(base / its[1]["caminho_relativo"], "SecUpdB.pkg",
                       {"usr/bin/x": (200, 3, 1), "usr/bin/w": (200, 4, 1)}, PANTHER_CHECK, scripts=comum)
            pacote_tar(base / its[2]["caminho_relativo"], "SecUpdC.pkg",
                       {"usr/bin/y": (300, 5, 1)}, PANTHER_CHECK)
            res = rl.analisar_pasta(base, its, ["10.3"])
            ents = res["versoes"]["10.3"]
            self.assertEqual(decisoes(ents), {"10.3-sec-a": rl.PULAR_COBERTO, "10.3-sec-b": rl.INSTALAR,
                                              "10.3-sec-c": rl.INSTALAR})
            self.assertEqual(sorted(ents[0]["ficha"]["scripts"]),
                             ["SecUpdA.pkg/postflight", "SecUpdA.pkg/postflight_actions/kextRebuild.sh"])
            checar_invariantes(self, ents)
            html = rl.gravar_relatorios(res, base)["html"].read_text(encoding="utf-8")
            self.assertIn("soma de", html)


class TestRecibosEOrdem(unittest.TestCase):
    def test_pre_requisito_vem_antes_mesmo_sendo_mais_novo(self):
        ents = [{"item": item("depende"), "ficha": ficha({"a": (100, 1)}, [exige("Base.pkg")])},
                {"item": item("base"), "ficha": ficha({"b": (900, 2)}, nomes=["Base.pkg"])},
                {"item": item("meio"), "ficha": ficha({"c": (500, 3)})}]
        rl.calcular_rota(ents, "10.3")
        ordem = {e["item"]["id"]: e["ordem"] for e in ents}
        self.assertEqual(ordem, {"meio": 1, "base": 2, "depende": 3})  # a data sozinha poria "depende" em 1.º
        checar_invariantes(self, ents)

    def test_ciclo_de_recibos_nao_trava(self):
        ents = [{"item": item("a"), "ficha": ficha({"a": (100, 1)}, [exige("B.pkg")], nomes=["A.pkg"])},
                {"item": item("b"), "ficha": ficha({"b": (200, 2)}, [exige("A.pkg")], nomes=["B.pkg"])}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(sorted(e["ordem"] for e in ents), [1, 2])
        self.assertTrue(any("circular" in x for e in ents for x in e["evidencias"]))

    def test_recibo_traz_de_volta_antes_do_combo(self):
        combo = item("10.3-sys-combo-10.3.9", categoria="Sistema e Combos", nome="Combo 10.3.9")
        ents = [{"item": combo, "ficha": ficha({"k": (500, 1)}, [recusa(">=", "10.3.9"), recusa("<", "10.3")])},
                {"item": item("so-na-base"), "ficha": ficha({"k": (100, 2)}, [recusa(">", "10.3")],
                                                            nomes=["Antigo.pkg"])},
                {"item": item("su"), "ficha": ficha({"s": (600, 3)}, [exige("Antigo.pkg")])}]
        rl.calcular_rota(ents, "10.3")
        d = decisoes(ents)
        self.assertEqual(d["so-na-base"], rl.ANTES_COMBO)
        ordem = {e["item"]["id"]: e["ordem"] for e in ents}
        self.assertEqual(ordem, {"so-na-base": 1, "10.3-sys-combo-10.3.9": 2, "su": 3})

    def test_recibo_de_quem_nao_instala_nao_volta(self):
        ents = [{"item": item("so-tiger"), "ficha": ficha({"t": (100, 1)}, [recusa("<", "10.4")],
                                                          nomes=["Tiger.pkg"])},
                {"item": item("su"), "ficha": ficha({"s": (200, 2)}, [exige("Tiger.pkg")])}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(decisoes(ents), {"so-tiger": rl.NAO_INSTALA, "su": rl.INSTALAR})
        self.assertTrue(any("pode recusar" in x for x in ents[1]["evidencias"]))

    def test_opcional_exigido_entra_na_rota_principal(self):
        ents = [{"item": item("qt", categoria="Aplicativos"), "ficha": ficha({"q": (900, 1)}, nomes=["QT.pkg"])},
                {"item": item("su"), "ficha": ficha({"s": (100, 2)}, [exige("QT.pkg")])}]
        rl.calcular_rota(ents, "10.3")
        qt = ents[0]
        self.assertTrue(qt["exigido_pela_rota"])
        self.assertTrue(rl.na_rota_principal(qt))
        self.assertLess(qt["ordem"], ents[1]["ordem"])

    def test_regras_de_recibo_no_perl(self):
        perl = '''
if (-e "/Library/Receipts/SecUpd2005-009Pan.pkg") { $EXIT_VALUE = 20; last; }
if (! -e '/Library/Receipts/Java142Update2.pkg') { exit(1); }
if (-e "/Library/Receipts/Mensagem.pkg") { $mostra = 1; }
if (-e $RECIBO) { $EXIT_VALUE = 20; }
if (-e "/Library/Receipts/Combinado.pkg" && $x) { $EXIT_VALUE = 20; }
'''
        r = [(x["alvo"], x["existe"]) for x in rl._regras_do_script(perl, "VolumeCheck") if x["tipo"] == "recibo"]
        self.assertEqual(r, [("SecUpd2005-009Pan.pkg", False), ("Java142Update2.pkg", True)])

    def test_regras_de_recibo_no_distribution(self):
        dist = ("<installation-check script='ic()'/><script>function ic() {"
                "if (!my.target.receiptForIdentifier('com.apple.pkg.Base')) { return false; }"
                "if (my.target.receiptForIdentifier(\"com.apple.pkg.Novo\")) return false;"
                "var r = my.target.receiptForIdentifier('com.apple.pkg.Var'); if (!r) { return false; }"
                "return true; }"
                "function so_mostra() { if (!my.target.receiptForIdentifier('com.apple.pkg.X')) return false; }"
                "</script>")
        r = [(x["alvo"], x["existe"]) for x in rl._regras_distribution(dist) if x["tipo"] == "recibo"]
        self.assertEqual(r, [("com.apple.pkg.Base", True), ("com.apple.pkg.Novo", False)])


def cpio_odc(arquivos: dict) -> bytes:
    out = b""
    for nome, dados in list(arquivos.items()) + [("TRAILER!!!", b"")]:
        n = nome.encode() + b"\0"
        modo = 0o100755 if nome != "TRAILER!!!" else 0
        out += (b"070707" + b"%06o" % 0 + b"%06o" % 1 + b"%06o" % modo + b"%06o" % 0 + b"%06o" % 0
                + b"%06o" % 1 + b"%06o" % 0 + b"%011o" % 1234 + b"%06o" % len(n) + b"%011o" % len(dados)
                + n + dados)
    return out


class TestOrdemPelosArquivos(unittest.TestCase):
    """O Instalador grava por cima sem comparar: arquivo antigo tem de vir antes do novo."""

    COMBO = item("combo-10.3.9", categoria="Sistema e Combos", nome="Combo 10.3.9")

    def rota(self, *ents):
        ents = [{"item": i, "ficha": f} for i, f in ents]
        rl.calcular_rota(ents, "10.3")
        checar_invariantes(self, [e for e in ents if e["decisao"] != rl.PULAR_COMBO])
        return {e["item"]["id"]: e for e in ents}

    def test_opcional_antigo_vem_antes_da_correcao(self):
        r = self.rota((self.COMBO, ficha({"k": (500, 1)})),
                      (item("airport", categoria="Aplicativos"), ficha({"wifi": (600, 2), "app": (600, 3)})),
                      (item("outro", categoria="Aplicativos"), ficha({"o": (550, 8)})),
                      (item("su-0"), ficha({"z": (510, 9)})),
                      (item("su-wifi", nome="SU Wi-Fi"), ficha({"wifi": (700, 4)})))
        self.assertEqual({k: e["ordem"] for k, e in r.items()},
                         {"combo-10.3.9": 1, "airport": 2, "su-0": 3, "su-wifi": 4, "outro": 5})
        self.assertIn("SU Wi-Fi (1 arquivo(s))", r["airport"]["motivo"])
        self.assertFalse(any("atenção" in x for e in r.values() for x in e["evidencias"]))
        self.assertFalse(rl.na_rota_principal(r["airport"]))

    def test_opcional_mais_novo_continua_no_fim(self):
        r = self.rota((item("qt", categoria="Aplicativos"), ficha({"qtjava": (800, 1), "q": (100, 2)}, data=100)),
                      (item("su"), ficha({"qtjava": (300, 3), "s": (700, 4)})))
        self.assertLess(r["su"]["ordem"], r["qt"]["ordem"])

    def test_conflito_nos_dois_sentidos_nao_trava_e_avisa(self):
        r = self.rota((item("a"), ficha({"x": (100, 1), "y": (900, 2), "w": (100, 7)})),
                      (item("b"), ficha({"x": (200, 3), "y": (800, 4), "w": (200, 8)})))
        self.assertLess(r["a"]["ordem"], r["b"]["ordem"])  # desfaz 1 arquivo em vez de 2
        self.assertTrue(any("deixa 1 arquivo(s)" in x for x in r["b"]["evidencias"]))

    def test_ciclo_de_datas_nao_trava(self):
        r = self.rota((item("a"), ficha({"x": (1, 1), "z": (9, 2)})), (item("b"), ficha({"x": (2, 3), "y": (1, 4)})),
                      (item("c"), ficha({"y": (2, 5), "z": (8, 6)})))
        self.assertEqual(sorted(e["ordem"] for e in r.values()), [1, 2, 3])

    def test_programa_que_o_combo_ja_traz_mais_novo(self):
        combo = ficha({"iChat": (500, 1), "lib": (400, 2)})
        idioma = "iChat.app/Dutch.lproj/a.nib"
        ichat = lambda extra: ficha({"iChat": (300, 3), "lib": (400, 2), idioma: (300, 4), **extra})
        r = self.rota((self.COMBO, combo), (item("ichat", categoria="Aplicativos"), ichat({})))
        self.assertEqual(r["ichat"]["decisao"], rl.PULAR_COMBO)
        r = self.rota((self.COMBO, combo), (item("ichat", categoria="Aplicativos"), ichat({"novo": (300, 5)})))
        self.assertEqual(r["ichat"]["decisao"], rl.INSTALAR)  # traz algo além de idioma
        r = self.rota((self.COMBO, combo), (item("su"), ichat({})))
        self.assertEqual(r["su"]["decisao"], rl.INSTALAR)  # segurança nunca é pulada por esta regra


class TestPartesDoPacote(unittest.TestCase):
    """O iTunes 7.7.1 instala no 10.3.9; só o suporte ao iPhone, uma parte dele, exige o 10.4."""

    TIGER = 'if(CheckVersion("$SYSTEM_VERS", "10.4", "ProductVersion", "<")) { $EXIT_VALUE = 1; last; }\n'

    def abrir(self, d, partes):
        raiz = Path(d) / "iTunes.mpkg" / "Contents"
        for nome, arquivos, check in partes:
            c = raiz / "Resources" / nome / "Contents"
            (c / "Resources").mkdir(parents=True)
            (c / "Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier": nome}))
            (c / "Archive.bom").write_bytes(gerar_bom({p: (*v, 10) for p, v in arquivos.items()}))
            if check:
                (c / "Resources" / "VolumeCheck").write_text(check, encoding="utf-8")
        (raiz / "Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier": "mpkg"}))
        f = rl._ficha_bundle(raiz.parent, Path(d))
        return {**ficha(), "arquivos": f["arquivos"], "regras": f["regras"], "partes": f["partes"]}

    def test_versao_velha_do_mesmo_programa_sai(self):
        velho = {**item("qt745", categoria="Aplicativos"), "substituido_por": "qt75"}
        ents = [{"item": velho, "ficha": ficha({"a": (100, 1), "so_no_velho": (100, 2)})},
                {"item": item("qt75", categoria="Aplicativos"), "ficha": ficha({"a": (200, 3)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual([e["decisao"] for e in ents], [rl.PULAR_COBERTO, rl.INSTALAR])
        self.assertEqual(ents[0]["coberto_por"], "qt75")

    def test_recusa_que_so_vem_de_um_if_de_dentro(self):
        # Caso real: QuickTime 6.5.3 para o Jaguar, que aparecia como "não instala nesta versão".
        perl = ('if(CheckVersion("$SYSTEM_VERS", "10.3", "ProductVersion", "<")) {\n'
                '  @r = X();\n  if ($r[0] > $p[0]) { $EXIT_VALUE = ((1 << 6)); }\n}\n'
                'if(CheckVersion("$SYSTEM_VERS", "10.2.8", "ProductVersion", "!=")) {\n'
                '  $EXIT_VALUE = ((1 << 6) | 16 );\n}\n')
        regras = [r for r in rl._regras_do_script(perl, "InstallationCheck") if r["tipo"] == "sistema"]
        self.assertEqual([(r["op"], r["valor"]) for r in regras], [("!=", "10.2.8")])

    def test_recibo_guardado_numa_variavel(self):
        # Caso real: Compressor 2.0.1 e Qmaster 2.0.1 (10.3) pedem o ProApps Update 2005-01 antes.
        perl = ('my $PROAPP = "$ARGV[0]"."/Library/Receipts/ProAppsUpdate2005-01.pkg";\n'
                'my $JAM = "/Library/Receipts/Jam.pkg";\nmy $OUTRO = "/Library/Receipts/Outro.pkg";\n'
                '# if(!-e "$OUTRO") { $EXIT_VALUE = 1; }\n'
                'if(!-e "$PROAPP") {\n  $EXIT_VALUE = (( 1 << 6 ) | 21 );\n  last;\n}\n'
                'unless(-e $JAM) {\n  $EXIT_VALUE = 18;\n  last;\n}\n')
        self.assertEqual([(r["alvo"], r["existe"]) for r in rl._regras_do_script(perl, "VolumeCheck")],
                         [("ProAppsUpdate2005-01.pkg", True), ("Jam.pkg", True)])

    def test_quicktime_vem_antes_de_quem_confere_a_versao_dele(self):
        # Caso real: o iDVD 7.0.4 pede o QuickTime 7.5; o iPhoto 7.1.5 também.
        confere = [{"tipo": "quicktime", "texto": "confere o QuickTime"}]
        ents = [{"item": item("idvd", categoria="Aplicativos"), "ficha": ficha({"d": (100, 1)}, confere)},
                {"item": item("qt", categoria="Aplicativos"), "ficha": ficha({rl.QUICKTIME: (300, 1)})},
                {"item": item("outro", categoria="Aplicativos"), "ficha": ficha({"o": (200, 1)})}]
        rl.calcular_rota(ents, "10.4")
        self.assertEqual([e["item"]["id"] for e in sorted(ents, key=lambda e: e["ordem"])],
                         ["outro", "qt", "idvd"])
        t = ['system.files.bundleAtPath("/System/Library/Frameworks/QuickTime.framework")']
        self.assertEqual([r["tipo"] for r in rl._regra_quicktime(t, {})], ["quicktime"])
        self.assertEqual(rl._regra_quicktime(t, {rl.QUICKTIME: (1, 1)}), [])

    def test_ical_vem_antes_do_isync(self):
        # Caso real (10.3): o iSync 1.5 recusa sem o CALCore 1.5, que vem no iCal 1.5.5.
        calcore = rl.CONFERIDOS["calcore"][0]
        regra = rl._regra_quicktime(['my $CALCORE = "/System/Library/PrivateFrameworks/CALCore.framework/'
                                     'Versions/A/Resources/version.plist";'], {})
        self.assertEqual([r["tipo"] for r in regra], ["calcore"])
        ents = [{"item": item("isync", categoria="Aplicativos"), "ficha": ficha({"s": (100, 1)}, regra)},
                {"item": item("ical", categoria="Aplicativos"), "ficha": ficha({calcore: (300, 1)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual([e["ordem"] for e in ents], [2, 1])

    def test_versao_velha_e_nova_nao_se_dispensam(self):
        # Caso real: os dois firmwares do Power Mac G5 (10.4). O velho traz todos os arquivos do novo.
        velho = {**item("fw10", categoria="Aplicativos"), "substituido_por": "fw11"}
        ents = [{"item": velho, "ficha": ficha({"a": (100, 1), "b": (100, 2)})},
                {"item": item("fw11", categoria="Aplicativos"), "ficha": ficha({"a": (100, 1)})}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual([e["decisao"] for e in ents], [rl.PULAR_COBERTO, rl.INSTALAR])

    def test_parte_recusada_nao_derruba_o_pacote(self):
        with tempfile.TemporaryDirectory() as d:
            f = self.abrir(d, [("X.pkg", {"a": (100, 1), "b": (100, 2), "comum": (100, 3)}, ""),
                               ("iPhone.pkg", {"usb": (100, 4), "comum": (100, 3)}, self.TIGER)])
        ents = [{"item": item("itunes", categoria="Aplicativos"), "ficha": f}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(ents[0]["decisao"], rl.INSTALAR)
        nomes = {p.lstrip("./") for p in ents[0]["ficha"]["arquivos"]}
        self.assertEqual(nomes, {"a", "b", "comum"})  # o que não vai ser instalado não cobre ninguém
        self.assertTrue(any("iPhone.pkg não instala no 10.3.9" in x for x in ents[0]["evidencias"]))

    def test_parte_principal_recusada_vale_para_o_todo(self):
        with tempfile.TemporaryDirectory() as d:
            f = self.abrir(d, [("X.pkg", {"a": (100, 1), "b": (100, 2)}, self.TIGER), ("mini.pkg", {"c": (100, 3)}, "")])
        ents = [{"item": item("so-tiger", categoria="Aplicativos"), "ficha": f}]
        rl.calcular_rota(ents, "10.3")
        self.assertEqual(ents[0]["decisao"], rl.NAO_INSTALA)


class TestInstaladoresDaPasta(unittest.TestCase):
    """Instaladores que o app não baixou, mas já estão na pasta do usuário."""

    def test_acha_reconhece_e_faz_o_log(self):
        perdido = {**item("10.3-java-u2", categoria="Java e Runtimes", nome="Java 1.4.2 Update 2"),
                   "arquivo_esperado": "Java142Update2.tar", "arquivo_destino": None,
                   "caminho_relativo": None, "download_direto": False}
        baixado = item("su", nome="SU")
        outro = {**item("10.1-x", os_="10.1"), "os_nome": "10.1 Puma",
                 "sha1": hashlib.sha1(b"renomeado").hexdigest()}
        with tempfile.TemporaryDirectory() as d:
            b = Path(d)
            bom = lambda n: {n: (100, 1, 10)}
            pacote_tar(b / baixado["caminho_relativo"], "SU.pkg", bom("s"), PANTHER_CHECK)
            pacote_tar(b / "meus" / "Java 1.4.2 Update2.tar", "J.pkg", bom("j"), PANTHER_CHECK)
            pacote_tar(b / "meus" / "SecUpdRaro.tar", "R.pkg", bom("r"), PANTHER_CHECK)
            pacote_tar(b / "meus" / "misterio.tar", "M.pkg", bom("m"))
            pacote_tar(b / "disco.tar", "OSInstall.mpkg", bom("d"), PANTHER_CHECK)
            pacote_tar(b / "SecUpdSrvr.tar", "S.pkg", bom("v"), PANTHER_CHECK)
            shutil.copy(b / baixado["caminho_relativo"], b / "meus" / "su.tar")  # cópia
            (b / "Panther CD1.iso").write_bytes(b"x")
            (b / "outro nome.iso").write_bytes(b"renomeado")
            (b / "foto.jpg").write_bytes(b"x")
            antes = sorted(p for p in b.rglob("*"))
            res = rl.analisar_pasta(b, [perdido, baixado, outro], ["10.3"])
            saidas = rl.gravar_relatorios(res, b)
            self.assertTrue(set(antes) <= set(b.rglob("*")))  # nada foi movido nem apagado
            r = {e["item"]["id"]: e for e in res["versoes"]["10.3"]}
            self.assertEqual(set(r), {"su", "10.3-java-u2", "pasta:meus/SecUpdRaro.tar", "pasta:meus/misterio.tar"})
            self.assertIn("mais de uma versão", " ".join(r["pasta:meus/misterio.tar"]["evidencias"]))
            self.assertEqual({e["decisao"] for e in r.values()}, {rl.INSTALAR})
            self.assertEqual(r["pasta:meus/SecUpdRaro.tar"]["item"]["categoria"], "Segurança")
            self.assertIsNone(r["pasta:meus/SecUpdRaro.tar"]["concorda_catalogo"])
            fora = {x["arquivo"]: x["motivo"] for x in res["fora_da_rota"]}
            self.assertEqual(set(fora), {"disco.tar", "SecUpdSrvr.tar"})
            self.assertIn("disco de instalação", fora["disco.tar"])
            texto = saidas["inventario"].read_text(encoding="utf-8-sig")
            linhas = {l["arquivo"]: l for l in csv.DictReader(io.StringIO(texto), delimiter=";")}
            self.assertNotIn("foto.jpg", linhas)
            self.assertNotIn(b.name, texto)  # só caminhos relativos
            java = linhas["meus/Java 1.4.2 Update2.tar"]
            self.assertEqual((java["situacao"], java["id_catalogo"]), (rl.FALTA_LINK, "10.3-java-u2"))
            dados = (b / "meus" / "Java 1.4.2 Update2.tar").read_bytes()
            self.assertEqual(java["sha1"], hashlib.sha1(dados).hexdigest())
            self.assertEqual((linhas["outro nome.iso"]["id_catalogo"], linhas["outro nome.iso"]["situacao"]),
                             ("10.1-x", rl.TEM_LINK))
            self.assertEqual(linhas["Panther CD1.iso"]["situacao"], rl.FORA_CATALOGO)
            self.assertEqual(linhas[baixado["caminho_relativo"]]["situacao"], rl.TEM_LINK)
            self.assertIn(rl.NOME_INVENTARIO, saidas["html"].read_text(encoding="utf-8"))

    def test_nome_ambiguo_nao_e_adivinhado(self):
        v = [{**item(f"10.3-004-{x}"), "arquivo_esperado": "SecUpd2007-004Pan.tar",
              "caminho_relativo": None} for x in ("v1.0", "v1.1")]
        with tempfile.TemporaryDirectory() as d:
            pacote_tar(Path(d) / "SecUpd2007-004Pan.tar", "S.pkg", {"s": (1, 1, 1)}, PANTHER_CHECK)
            achados = rl.listar_pacotes(Path(d), v, ["10.3"])
        self.assertEqual([i.get("avulso") for i, _ in achados], [True])

    def test_soma_da_apple_decide_entre_nomes_iguais(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "SecUpd2007-004Pan.tar"
            pacote_tar(p, "S.pkg", {"s": (1, 1, 1)}, PANTHER_CHECK)
            soma = hashlib.sha1(p.read_bytes()).hexdigest()
            v = [{**item(f"10.3-004-{x}"), "arquivo_esperado": p.name, "caminho_relativo": None,
                  "sha1": s} for x, s in (("v1.0", None), ("v1.1", soma))]
            achados = rl.listar_pacotes(Path(d), v, ["10.3"])
        self.assertEqual([i["id"] for i, _ in achados], ["10.3-004-v1.1"])

    def test_cd_do_sistema_nao_aparece_na_lista(self):
        itens = app.carregar_catalogo(app.localizar_catalogo())[1]
        sel = app.filtrar(itens, ["10.3"], app.TODAS_CATEGORIAS, {"INSTALAR", "CONDICIONAL"})
        ids = {i["id"] for i in sel}
        self.assertNotIn("10.3-sys-base", ids)
        self.assertIn("10.3-app-x11-base", ids)  # vinha só no CD 3; a Apple também o tem para baixar
        self.assertIn("10.3-sys-combo-10.3.9", ids)


class TestScripts(unittest.TestCase):
    def test_scripts_do_bundle(self):
        with tempfile.TemporaryDirectory() as d:
            res = Path(d)
            (res / "postflight").write_bytes(b"#!/usr/bin/perl\n")
            (res / "postflight_actions").mkdir()
            (res / "postflight_actions" / "remove_jsa").write_bytes(b"rm x\n")
            (res / "InstallationCheck").write_bytes(b"nao e script de instalacao")
            s = rl._scripts_bundle(res)
            self.assertEqual(sorted(s), ["postflight", "postflight_actions/remove_jsa"])
            self.assertEqual(s["postflight"], rl._hash(b"#!/usr/bin/perl\n"))

    def test_scripts_do_pkg_flat_em_cpio(self):
        import gzip
        with tempfile.TemporaryDirectory() as d:
            comp = Path(d)
            (comp / "Scripts").write_bytes(gzip.compress(cpio_odc({"./postinstall": b"echo oi\n"})))
            self.assertEqual(rl._scripts_flat(comp), {"postinstall": rl._hash(b"echo oi\n")})
            # mesmo conteúdo, outra data no cpio: o hash do script é o mesmo
            (comp / "Scripts").write_bytes(gzip.compress(cpio_odc({"./postinstall": b"echo oi\n"})
                                                          .replace(b"%011o" % 1234, b"%011o" % 99)))
            self.assertEqual(rl._scripts_flat(comp), {"postinstall": rl._hash(b"echo oi\n")})


class TestScriptsNoWindows(unittest.TestCase):
    """Paridade Windows × macOS: o 7-Zip, abrindo um volume com so_metadados=True, precisa
    trazer os scripts de instalação (senão a proteção da cobertura combinada só vale no Mac)."""

    def test_padroes_do_7zip_incluem_os_scripts(self):
        for p in ("preflight", "postflight", "preinstall", "postinstall", "preupgrade",
                  "postupgrade", "*_actions", "*_actions/*", "Scripts"):
            self.assertIn(p, rl._PADROES_7Z)
        self.assertIn("*.pax.gz", rl._EXCLUIR_7Z)
        self.assertIn("Payload", rl._EXCLUIR_7Z)

    def test_7zip_extrai_os_scripts_e_nao_o_payload(self):
        import zipfile
        if MAC or not rl.achar_7z():
            self.skipTest("precisa do 7-Zip (o macOS usa o hdiutil)")
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            res = "Vol/SecUpd.pkg/Contents/Resources/"
            with zipfile.ZipFile(d / "volume.zip", "w") as z:
                z.writestr("Vol/SecUpd.pkg/Contents/Archive.bom", gerar_bom({"usr/bin/x": (1, 2, 3)}))
                z.writestr("Vol/SecUpd.pkg/Contents/Archive.pax.gz", b"payload que nao deve sair")
                z.writestr("Vol/SecUpd.pkg/Contents/Info.plist", plistlib.dumps({"CFBundleIdentifier": "x"}))
                z.writestr(res + "postflight", "#!/usr/bin/perl\n")
                z.writestr(res + "postflight_actions/remove_jsa", "rm -rf algo\n")
                z.writestr(res + "preinstall", "#!/bin/sh\n")
                z.writestr("Vol/Flat/Comp.pkg/Scripts", b"cpio")
                z.writestr("Vol/Flat/Comp.pkg/Payload", b"payload")
                z.writestr("Vol/Leopard/SecUpd2012-003.pkg", b"xar! um .pkg flat inteiro")
            ab = rl.Abridor(d / "trab")
            saida = ab._7z(d / "volume.zip", so_metadados=True)
            extraidos = sorted(p.relative_to(saida).as_posix() for p in saida.rglob("*") if p.is_file())
            for esperado in (res + "postflight", res + "postflight_actions/remove_jsa", res + "preinstall",
                             "Vol/Flat/Comp.pkg/Scripts", "Vol/Leopard/SecUpd2012-003.pkg",
                             "Vol/SecUpd.pkg/Contents/Archive.bom"):
                self.assertIn(esperado, extraidos)
            self.assertNotIn("Vol/SecUpd.pkg/Contents/Archive.pax.gz", extraidos)
            self.assertNotIn("Vol/Flat/Comp.pkg/Payload", extraidos)
            f = rl._ficha_bundle(saida / "Vol" / "SecUpd.pkg", saida)
            self.assertEqual(sorted(f["scripts"]), ["postflight", "postflight_actions/remove_jsa", "preinstall"])


class TestContratoDeLicenca(unittest.TestCase):
    """O hdiutil nunca recebe "Y": recusa o contrato e, se for preciso, monta uma cópia convertida."""

    PLIST = plistlib.dumps({"system-entities": [{"dev-entry": "/dev/disk9"},
                                                {"mount-point": "/Volumes/SU 2006-005"}]})

    def abridor(self, respostas):
        import subprocess
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        ab = rl.Abridor(Path(d.name))
        chamadas = []

        def rodar(cmd, entrada=None):
            chamadas.append((cmd, entrada))
            rc, saida, erro = respostas.pop(0)
            if cmd[1] == "convert" and rc == 0:
                Path(cmd[cmd.index("-o") + 1]).write_bytes(b"cdr")
            return subprocess.CompletedProcess(cmd, rc, saida, erro)
        ab._rodar = rodar
        return ab, chamadas

    def test_recusa_o_contrato_converte_e_monta_a_copia(self):
        contrato = b"SOFTWARE LICENSE AGREEMENT ... Agree Y/N? "
        ab, chamadas = self.abridor([
            (1, contrato, b"hdiutil: attach canceled\n"),
            (0, b"", b""),
            (0, b"texto solto antes\n" + self.PLIST, b""),
        ])
        self.assertEqual(ab._hdiutil(Path("SecUpd2006-005Pan.dmg")), Path("/Volumes/SU 2006-005"))
        self.assertEqual([c[0][1] for c in chamadas], ["attach", "convert", "attach"])
        self.assertTrue(all(entrada == b"qn\n" for _, entrada in chamadas))
        self.assertTrue(chamadas[2][0][-1].endswith("imagem.cdr"))
        self.assertEqual(ab.montagens, [Path("/Volumes/SU 2006-005")])

    def test_imagem_sem_contrato_nao_converte(self):
        ab, chamadas = self.abridor([(0, self.PLIST, b"")])
        ab._hdiutil(Path("x.dmg"))
        self.assertEqual([c[0][1] for c in chamadas], ["attach"])

    def test_falha_da_conversao_vira_erro_claro(self):
        ab, _ = self.abridor([(1, b"", b"hdiutil: attach failed - license agreement not accepted\n"),
                              (1, b"", b"hdiutil: convert failed\n")])
        with self.assertRaises(rl.ErroAnalise) as ctx:
            ab._hdiutil(Path("x.dmg"))
        self.assertIn("contrato de licença", str(ctx.exception))

    def test_plist_com_texto_em_volta(self):
        self.assertEqual(rl.pontos_de_montagem(b"lixo" + self.PLIST + b"mais lixo"),
                         [Path("/Volumes/SU 2006-005")])
        self.assertEqual(rl.pontos_de_montagem(b"sem plist"), [])


@unittest.skipUnless(REDE, "defina TESTES_REDE=1")
class TestSecurityUpdatesReaisDoPanther(unittest.TestCase):
    """Baixa 6 Security Updates pequenos e reais do 10.3 (~8 MB) e confere as propriedades da
    rota: todo pacote pulado tem cada arquivo na rota que fica, e a ordem respeita os recibos."""

    IDS = ["10.3-sec-2004-09-16", "10.3-sec-2005-004", "10.3-sec-2006-005", "10.3-sec-2007-001",
           "10.3-sec-2007-002", "10.3-sec-2007-006"]

    def test_rota_dos_security_updates_reais(self):
        if not MAC and not rl.achar_7z():
            self.skipTest("fora do macOS a análise precisa do 7-Zip")
        itens = app.carregar_catalogo(app.localizar_catalogo())[1]
        sel = [i for i in itens if i["id"] in self.IDS]
        self.assertEqual(len(sel), len(self.IDS))
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            for it in sel:
                app.baixar_arquivo(app.url_do_item(it), app.destino_do_item(base, it),
                                   it.get("tamanho_bytes"), app.Controle())
            ents = rl.analisar_pasta(base, sel, ["10.3"])["versoes"]["10.3"]
            self.assertEqual(len(ents), len(self.IDS))
            for e in ents:
                self.assertNotEqual(e["decisao"], rl.NAO_ANALISADO, f"{e['item']['id']}: {e['motivo']}")
                self.assertGreater(len(e["ficha"]["arquivos"]), 0, e["item"]["id"])
            checar_invariantes(self, ents)
            self.assertTrue(any(e["ficha"].get("scripts") for e in ents))


if __name__ == "__main__":
    unittest.main()
