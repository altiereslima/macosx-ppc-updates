"""Testes do INSTALAR_<versão>.command (app/instalador.py).

O script roda no Mac antigo e nunca é instalado de verdade aqui: os testes usam o modo
--simular, ou um `installer` de mentira (TESTE_INSTALLER) que só anota o que recebeu.
Precisam de um `sh` (no Windows, o do Git); sem ele, ficam pulados. O .dmg só é testado
no macOS, onde existe o hdiutil.
"""
from __future__ import annotations

import datetime
import hashlib
import http.server
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))

import instalador  # noqa: E402
import rota_limpa as rl  # noqa: E402

SH = shutil.which("sh")


def item(i, nome, rel, cat, versao="10.3", nome_so="10.3 Panther"):
    return {"id": i, "nome_oficial": nome, "caminho_relativo": rel, "categoria": cat,
            "os_codigo": versao, "os_nome": nome_so}


def entrada(it, decisao, ordem, combo=False):
    return {"item": it, "decisao": decisao, "ordem": ordem, "combo": combo}


def criar_pkg(pasta: Path) -> Path:
    (pasta / "Contents").mkdir(parents=True, exist_ok=True)
    (pasta / "Contents" / "Info.plist").write_text("<plist/>", encoding="utf-8")
    return pasta


def criar_tar(destino: Path, nome_pkg: str, aninhado: bool = False) -> Path:
    """Um .tar como os do servidor da Apple: um .pkg dentro (ou outro .tar dentro)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        criar_pkg(tmp / nome_pkg)
        destino.parent.mkdir(parents=True, exist_ok=True)
        if aninhado:
            interno = tmp / (nome_pkg + ".tar")
            with tarfile.open(interno, "w") as t:
                t.add(tmp / nome_pkg, arcname=nome_pkg)
            with tarfile.open(destino, "w") as t:
                t.add(interno, arcname=interno.name)
        else:
            with tarfile.open(destino, "w") as t:
                t.add(tmp / nome_pkg, arcname=nome_pkg)
    return destino


def rodar(pasta: Path, script: str, respostas: str, env_extra: dict, simular=True):
    env = dict(os.environ, **env_extra)
    args = [SH, script] + (["--simular"] if simular else [])
    r = subprocess.run(args, cwd=pasta, input=respostas.encode(), capture_output=True,
                       env=env, timeout=120)
    return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


# --------------------------------------------------------------------------------------
# O Assistente compila no PRÓPRIO Mac antigo (gcc 3.3 do Panther, Objective-C 1.0). O Mac do
# GitHub só tem o compilador atual, que aceita coisas que o antigo recusa; estas checagens
# pegam essas coisas aqui mesmo, em qualquer sistema.
# --------------------------------------------------------------------------------------
_TIPOS_C = (r"(?:const\s+)?(?:unsigned|int|char|BOOL|float|double|long|short|id|SEL|FILE|OSStatus|"
            r"Authorization\w+|NS[A-Z]\w*|CF\w+)")
_DECL_C = re.compile(r"^\s*" + _TIPOS_C + r"\b[\s\*]*\w+\s*(?:\[[^\]]*\])?\s*(?:=|;|,)")


def _sem_comentarios_e_textos(texto):
    texto = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), texto, flags=re.S)
    texto = re.sub(r"//[^\n]*", "", texto)
    texto = re.sub(r'@?"(?:[^"\\\n]|\\.)*"', '""', texto)
    return re.sub(r"'(?:[^'\\\n]|\\.)*'", "''", texto)


def declaracoes_depois_de_comandos(texto):
    """Linhas com declaração depois de um comando no mesmo bloco (o gcc 3.3 recusa em C89)."""
    pilha, achadas, continua = [], [], False
    for n, bruta in enumerate(_sem_comentarios_e_textos(texto).split("\n"), 1):
        l = bruta.strip()
        if not l or l.startswith("#"):
            continue
        if pilha and not continua and l not in ("{", "}") and not l.startswith("}"):
            if _DECL_C.match(l):
                if pilha[-1]:
                    achadas.append((n, l))
            else:
                pilha[-1] = True
        for c in l:
            if c == "{":
                pilha.append(False)
            elif c == "}" and pilha:
                pilha.pop()
                if pilha:
                    pilha[-1] = True
        rotulo = re.match(r"^(?:case\b.*|default|\w+)\s*:$", l)
        continua = not (l.endswith((";", "{", "}")) or rotulo) and not l.startswith(("-", "+", "@"))
    return achadas


class TestPassos(unittest.TestCase):
    def test_registro_da_apple(self):
        def f(*pacotes):
            return {"pacotes": [dict(zip(("nome", "versao", "data_build"), p)) for p in pacotes]}
        reg = instalador.registro_da_apple
        self.assertEqual(reg(f(("Helium.pkg", "2.1.2", "2008-12-13 04:21:55"))),
                         ("Helium.pkg", "2.1.2", ""))
        self.assertEqual(reg(f(("ImageIO.pkg", "1.0", "2008-10-31 23:45:03"))),
                         ("ImageIO.pkg", "1.0", "20081031234503"))
        self.assertEqual(reg(f(("Java142.pkg", None, None))), ("Java142.pkg", "", ""))
        for ruim in (None, f(("Update.pkg", None, None)), f(("a.pkg", "1", None), ("b.pkg", "1", None)),
                     f(("7z1", "1.0", None))):
            self.assertEqual(reg(ruim), ("", "", ""))
        self.assertEqual(instalador.programa_itunes(f(("iTunes.mpkg", "7.7.1", None))),
                         ("/Applications/iTunes.app", "", "7.7.1", "0"))
        self.assertEqual(instalador.programa_itunes(f(("Helium.pkg", "2.1", None))), ("",) * 4)

    def test_fases_e_firmware(self):
        ent = [
            entrada(item("10.3-sec-a", "Antes", "a.dmg", "Segurança"), rl.ANTES_COMBO, 1),
            entrada(item("10.3-sys-combo-10.3.9", "Combo", "c.dmg", "Sistema e Combos"),
                    rl.INSTALAR, 2, combo=True),
            entrada(item("10.3-app-x", "Programa", "x.pkg", "Aplicativos"), rl.INSTALAR, 3),
            entrada(item("10.3-fw-g5", "Firmware G5", "f.tar", "Drivers e Firmwares"),
                    rl.INSTALAR, 4),
            entrada(item("10.3-sec-b", "Seg", "b.dmg", "Segurança"), rl.INSTALAR, 5),
            entrada(item("10.3-sec-velho", "Velho", "v.dmg", "Segurança"), rl.PULAR_COBERTO, None),
        ]
        p = instalador.passos_da_versao(ent)
        self.assertEqual([x["id"] for x in p],
                         ["10.3-sec-a", "10.3-sys-combo-10.3.9", "10.3-app-x", "10.3-fw-g5",
                          "10.3-sec-b"])
        self.assertEqual([x["fase"] for x in p], ["antes", "combo", "depois", "manual", "depois"])
        self.assertEqual([x["essencial"] for x in p], [True, True, False, False, True])

    def test_imagem_antiga_so_e_manual_no_modo_silencioso(self):
        ent = [entrada(item("x", "Antiga", "a/SecUpd.dmg.bin", "Segurança"), rl.INSTALAR, 1)]
        self.assertEqual(instalador.passos_da_versao(ent, "10.3")[0]["fase"], "manual")
        self.assertEqual(instalador.passos_da_versao(ent, "10.1")[0]["fase"], "depois")

    def test_nome_e_texto_ascii(self):
        self.assertEqual(instalador.nome_script("10.3", "10.3 Panther"),
                         "INSTALAR_10.3_Panther.command")
        texto = instalador.gerar_script("10.3", "10.3 Panther", [{
            "fase": "depois", "essencial": True, "id": "10.3-x", "nome": "Atualização d'Apple — 1",
            "arquivo": "pasta/x.pkg"}], "2026-12-24 10:00")
        self.assertTrue(texto.startswith("#!/bin/sh\n"))
        texto.encode("ascii")  # nada de acento no texto do script
        self.assertIn("'Atualizacao d'\\''Apple - 1'", texto)
        self.assertIn("MODO='silencioso'", texto)
        self.assertIn("MODO='guiado'", instalador.gerar_script("10.1", "10.1 Puma", [], "x"))
        self.assertNotIn("\r", texto)

    def test_grava_e_apaga(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            res = {"versoes": {"10.3": [entrada(item("10.3-x", "X", "x.pkg", "Segurança"),
                                                 rl.INSTALAR, 1)]}, "gerado_em": "agora"}
            feitos = instalador.gravar_scripts(res, base)
            alvo = base / "INSTALAR_10.3_Panther.command"
            self.assertEqual(feitos, {"10.3": alvo})
            if os.name == "posix":
                self.assertTrue(os.access(alvo, os.X_OK))
            self.assertEqual(instalador.scripts_na_pasta(base), {"10.3": alvo})
            # Nada mais a instalar nessa versão: o script velho sai.
            res["versoes"]["10.3"][0]["ordem"] = None
            self.assertEqual(instalador.gravar_scripts(res, base), {})
            self.assertFalse(alvo.exists())


@unittest.skipUnless(SH, "sem sh")
class TestScriptSimulado(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        pan = "04_10.3_Panther"
        self.ent = [
            entrada(item("10.3-sec-2003-10-28", "Security Update 2003-10-28",
                         f"{pan}/02_Seguranca/SecurityUpd2003-10-28.dmg", "Segurança"),
                    rl.ANTES_COMBO, 1),
            entrada(item("10.3-sys-combo-10.3.9", "Mac OS X 10.3.9 Combo Update",
                         f"{pan}/01_Sistema_e_Combos/MacOSXUpdateCombo10.3.9.dmg",
                         "Sistema e Combos"), rl.INSTALAR, 2, combo=True),
            entrada(item("10.3-app-safari", "Safari 1.3.1", f"{pan}/04_Aplicativos/Safari.pkg",
                         "Aplicativos"), rl.INSTALAR, 3),
            entrada(item("10.3-sec-2007-008", "Security Update 2007-008",
                         f"{pan}/02_Seguranca/SecUpd2007-008Pan.dmg", "Segurança"), rl.INSTALAR, 4),
            entrada(item("10.3-fw-g5", "Power Mac G5 Firmware", f"{pan}/05/G5.tar",
                         "Drivers e Firmwares"), rl.INSTALAR, 5),
        ]
        for e in self.ent:
            p = self.base / e["item"]["caminho_relativo"]
            if e["item"]["id"] == "10.3-sec-2007-008":
                p = self.base / p.name  # cópia "achatada": baixada para a mesma pasta do script
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"x")
        instalador.gravar_scripts({"versoes": {"10.3": self.ent}, "gerado_em": "agora"}, self.base)
        self.script = "INSTALAR_10.3_Panther.command"
        self.env = {"ARQUIVO_ESTADO": str(self.base / "estado.txt")}

    def tearDown(self):
        self.tmp.cleanup()

    def estado(self):
        p = self.base / "estado.txt"
        return p.read_text().split() if p.exists() else []

    def test_sintaxe(self):
        r = subprocess.run([SH, "-n", self.script], cwd=self.base, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode())

    def test_combo_reinicia_e_depois_continua(self):
        cod, saida = rodar(self.base, self.script, "s\nn\n", dict(self.env, VERSAO_DE_TESTE="10.3.5"))
        self.assertEqual(cod, 3, saida)  # 3 = Combo instalado, falta reiniciar
        self.assertIn("Instalando 1 de 2: Security Update 2003-10-28", saida)
        self.assertIn("Instalando 2 de 2: Mac OS X 10.3.9 Combo Update", saida)
        self.assertIn("precisa reiniciar 1 vez", saida)
        self.assertNotIn("Safari", saida.split("Comecar?")[1])
        self.assertEqual(self.estado(), ["10.3-sec-2003-10-28", "10.3-sys-combo-10.3.9"])
        self.assertIn("Power Mac G5 Firmware", saida)  # listado para fazer à mão

        # Depois de reiniciar: o Combo conta como feito; opcionais aceitos.
        cod, saida = rodar(self.base, self.script, "s\ns\nn\n", dict(self.env, VERSAO_DE_TESTE="10.3.9"))
        self.assertEqual(cod, 0, saida)
        self.assertIn("[ja feito ] Mac OS X 10.3.9 Combo Update", saida)
        depois = saida.split("Comecar?")[1]
        self.assertLess(depois.index("Safari 1.3.1"), depois.index("Security Update 2007-008"))
        self.assertNotIn("Instalando 3", depois)
        self.assertIn("Pronto: 2 instalado(s)", saida)
        self.assertEqual(self.estado()[2:], ["10.3-app-safari", "10.3-sec-2007-008"])

        cod, saida = rodar(self.base, self.script, "", dict(self.env, VERSAO_DE_TESTE="10.3.9"))
        self.assertIn("Nada a fazer", saida)

    def test_sem_opcionais(self):
        # Mac já no 10.3.9, e o usuário diz não aos opcionais.
        cod, saida = rodar(self.base, self.script, "s\n\nn\n", dict(self.env, VERSAO_DE_TESTE="10.3.9"))
        self.assertEqual(cod, 0, saida)
        self.assertNotIn("Instalando 1 de 1: Safari", saida)
        self.assertIn("Instalando 1 de 1: Security Update 2007-008", saida)

    def test_versao_errada_e_desistencia(self):
        cod, saida = rodar(self.base, self.script, "", dict(self.env, VERSAO_DE_TESTE="10.4.11"))
        self.assertEqual(cod, 1)
        self.assertIn("Este instalador e para o Mac OS X 10.3 Panther", saida)
        cod, saida = rodar(self.base, self.script, "n\n", dict(self.env, VERSAO_DE_TESTE="10.3.9"))
        self.assertEqual(cod, 2)  # 2 = nada feito
        self.assertIn("Nada foi instalado", saida)
        self.assertEqual(self.estado(), [])

    def test_modo_guiado_no_10_1(self):
        rel = "02_10.1_Puma/02_Seguranca/SecurityUpdate7-18-02.dmg.bin"
        (self.base / rel).parent.mkdir(parents=True)
        (self.base / rel).write_bytes(b"x")
        ent = [entrada(item("10.1-sec-7-18-02", "Security Update 7-18-02", rel, "Segurança",
                            "10.1", "10.1 Puma"), rl.INSTALAR, 1)]
        instalador.gravar_scripts({"versoes": {"10.1": ent}, "gerado_em": "agora"}, self.base)
        cod, saida = rodar(self.base, "INSTALAR_10.1_Puma.command", "s\ns\nn\n",
                           dict(self.env, VERSAO_DE_TESTE="10.1.5"))
        self.assertEqual(cod, 0, saida)
        self.assertIn("so existe a", saida)  # sem o comando installer
        self.assertIn("(simulado) abriria SecurityUpdate7-18-02.dmg.bin", saida)
        self.assertEqual(self.estado(), ["10.1-sec-7-18-02"])


@unittest.skipUnless(SH and shutil.which("tar"), "sem sh ou tar")
class TestScriptComInstallerFalso(unittest.TestCase):
    """Abre de verdade .tar e .pkg; só o `installer` é de mentira."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / "pasta com espaço"
        self.base.mkdir()
        self.log = Path(self.tmp.name) / "installer.log"
        falso = Path(self.tmp.name) / "installer_falso"
        falso.write_bytes(b'#!/bin/sh\necho "$2" >> "$LOG_FALSO"\n'
                          b'case "$2" in *Quebra*) exit 1 ;; esac\nexit 0\n')
        os.chmod(falso, 0o755)
        self.env = {"TESTE_INSTALLER": str(falso).replace("\\", "/"), "LOG_FALSO": str(self.log),
                    "ARQUIVO_ESTADO": str(Path(self.tmp.name) / "estado.txt"),
                    "VERSAO_DE_TESTE": "10.4.11"}

    def tearDown(self):
        self.tmp.cleanup()

    def instalados(self):
        return [Path(l).name for l in self.log.read_text().split("\n") if l] if self.log.exists() else []

    def gravar(self, ent):
        instalador.gravar_scripts({"versoes": {"10.4": ent}, "gerado_em": "agora"}, self.base)
        return "INSTALAR_10.4_Tiger.command"

    def test_tar_aninhado_pkg_e_erros(self):
        t = "05_10.4_Tiger"
        criar_tar(self.base / t / "a" / "Java.tar", "JavaUpdate.pkg")
        criar_tar(self.base / t / "a" / "iTunes.tar", "iTunes.mpkg", aninhado=True)
        criar_pkg(self.base / t / "b" / "Quebra Opcional.pkg")
        criar_pkg(self.base / t / "b" / "Seg Final.pkg")
        ent = [
            entrada(item("10.4-rt-java", "Java", f"{t}/a/Java.tar", "Java e Runtimes",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 1),
            entrada(item("10.4-app-itunes", "iTunes", f"{t}/a/iTunes.tar", "Aplicativos",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 2),
            entrada(item("10.4-app-quebra", "Quebra", f"{t}/b/Quebra Opcional.pkg", "Aplicativos",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 3),
            entrada(item("10.4-sec-final", "Seg", f"{t}/b/Seg Final.pkg", "Segurança",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 4),
        ]
        script = self.gravar(ent)
        cod, saida = rodar(self.base, script, "s\ns\nn\n", self.env, simular=False)
        self.assertEqual(cod, 0, saida)
        # O .tar com outro .tar dentro também chega ao .mpkg; o opcional que falha não para.
        self.assertEqual(self.instalados(), ["JavaUpdate.pkg", "iTunes.mpkg",
                                             "Quebra Opcional.pkg", "Seg Final.pkg"])
        self.assertIn("Nao instalou", saida)
        self.assertIn("Pronto: 3 instalado(s), 1 com problema", saida)
        self.assertFalse(any(Path("/tmp").glob(f"mac_updater_work.*/tar/JavaUpdate.pkg")))

    def test_essencial_que_falha_para(self):
        t = "05_10.4_Tiger"
        criar_pkg(self.base / t / "Quebra Seg.pkg")
        criar_pkg(self.base / t / "Depois.pkg")
        ent = [
            entrada(item("10.4-sec-quebra", "Quebra", f"{t}/Quebra Seg.pkg", "Segurança",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 1),
            entrada(item("10.4-sec-depois", "Depois", f"{t}/Depois.pkg", "Segurança",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 2),
        ]
        cod, saida = rodar(self.base, self.gravar(ent), "s\n", self.env, simular=False)
        self.assertEqual(cod, 1, saida)
        self.assertIn("ERRO: nao consegui instalar Quebra", saida)
        self.assertEqual(self.instalados(), ["Quebra Seg.pkg"])  # parou antes do próximo

    def test_arquivo_que_falta(self):
        ent = [entrada(item("10.4-sec-x", "Some", "05_10.4_Tiger/Sumiu.dmg", "Segurança",
                            "10.4", "10.4 Tiger"), rl.INSTALAR, 1)]
        cod, saida = rodar(self.base, self.gravar(ent), "s\n", self.env, simular=False)
        self.assertEqual(cod, 1, saida)
        self.assertIn("Arquivo nao encontrado nesta pasta: 05_10.4_Tiger/Sumiu.dmg", saida)

    def test_lista_para_a_janela(self):
        t = "05_10.4_Tiger"
        criar_pkg(self.base / t / "Seg Um.pkg")
        ent = [
            entrada(item("10.4-sys-combo-10.4.11", "Combo", f"{t}/Combo.dmg", "Sistema e Combos",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 1, combo=True),
            entrada(item("10.4-sec-um", "Seg Um", f"{t}/Seg Um.pkg", "Segurança",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 2),
            entrada(item("10.4-app-opc", "Opcional", f"{t}/Falta.pkg", "Aplicativos",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 3),
        ]
        cod, saida = rodar(self.base, self.gravar(ent), "", self.env, simular=False)
        script = "INSTALAR_10.4_Tiger.command"
        r = subprocess.run([SH, script, "--lista"], cwd=self.base, capture_output=True,
                           env=dict(os.environ, **self.env), timeout=60)
        linhas = [l.split("\t") for l in r.stdout.decode().splitlines()
                  if l.startswith(("SISTEMA\t", "ITEM\t"))]
        self.assertEqual(linhas[0], ["SISTEMA", "10.4.11", "10.4", "10.4.11", "silencioso",
                                      "escolher"])
        itens = {l[3]: l for l in linhas[1:]}
        self.assertEqual(itens["10.4-sys-combo-10.4.11"][7], "1")  # Mac já no 10.4.11
        self.assertTrue(itens["10.4-sec-um"][6].endswith("Seg Um.pkg"))
        self.assertEqual(itens["10.4-app-opc"][6], "")  # não está na pasta
        self.assertEqual(itens["10.4-app-opc"][2], "0")  # opcional

    def test_automatico_com_marcas(self):
        t = "05_10.4_Tiger"
        criar_pkg(self.base / t / "Seg Um.pkg")
        criar_pkg(self.base / t / "Prog.pkg")
        ent = [
            entrada(item("10.4-sec-um", "Seg Um", f"{t}/Seg Um.pkg", "Segurança",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 1),
            entrada(item("10.4-app-prog", "Prog", f"{t}/Prog.pkg", "Aplicativos",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 2),
        ]
        script = self.gravar(ent)
        r = subprocess.run([SH, script, "--automatico"], cwd=self.base, capture_output=True,
                           stdin=subprocess.DEVNULL, env=dict(os.environ, **self.env), timeout=60)
        marcas = [l.split("\t") for l in r.stdout.decode().splitlines() if l.startswith("@@")]
        self.assertEqual(marcas, [["@@ITEM", "1", "1", "Seg Um"], ["@@OK", "10.4-sec-um"],
                                  ["@@FIM", "0", "1 instalado(s), 0 com problema"]])
        self.assertEqual(self.instalados(), ["Seg Um.pkg"])  # sem --com-opcionais
        r = subprocess.run([SH, script, "--automatico", "--com-opcionais"], cwd=self.base,
                           capture_output=True, stdin=subprocess.DEVNULL,
                           env=dict(os.environ, **self.env), timeout=60)
        self.assertIn("@@OK\t10.4-app-prog", r.stdout.decode())
        r = subprocess.run([SH, script, "--automatico"], cwd=self.base, capture_output=True,
                           stdin=subprocess.DEVNULL, env=dict(os.environ, **self.env), timeout=60)
        self.assertIn("@@FIM\t2\tnada a fazer", r.stdout.decode())

    def test_automatico_combo_e_erro(self):
        t = "05_10.4_Tiger"
        criar_pkg(self.base / t / "Combo.pkg")
        criar_pkg(self.base / t / "Quebra Seg.pkg")
        ent = [
            entrada(item("10.4-sys-combo-10.4.11", "Combo", f"{t}/Combo.pkg", "Sistema e Combos",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 1, combo=True),
            entrada(item("10.4-sec-quebra", "Quebra", f"{t}/Quebra Seg.pkg", "Segurança",
                         "10.4", "10.4 Tiger"), rl.INSTALAR, 2),
        ]
        script = self.gravar(ent)
        env = dict(os.environ, **self.env)
        env["VERSAO_DE_TESTE"] = "10.4.6"
        r = subprocess.run([SH, script, "--automatico"], cwd=self.base, capture_output=True,
                           stdin=subprocess.DEVNULL, env=env, timeout=60)
        self.assertEqual(r.returncode, 3)
        self.assertIn("@@FIM\t3\t10.4.11", r.stdout.decode())
        env["VERSAO_DE_TESTE"] = "10.4.11"
        r = subprocess.run([SH, script, "--automatico"], cwd=self.base, capture_output=True,
                           stdin=subprocess.DEVNULL, env=env, timeout=60)
        self.assertEqual(r.returncode, 1)
        self.assertIn("@@FALHOU\t10.4-sec-quebra", r.stdout.decode())
        self.assertIn("@@FIM\t1\tQuebra", r.stdout.decode())

    @unittest.skipUnless(sys.platform == "darwin" and shutil.which("hdiutil"), "só no macOS")
    def test_dmg_monta_instala_e_desmonta(self):
        with tempfile.TemporaryDirectory() as src:
            criar_pkg(Path(src) / "SecUpd Teste.pkg")
            dmg = self.base / "05_10.4_Tiger" / "SecUpdTeste.dmg"
            dmg.parent.mkdir(parents=True)
            r = subprocess.run(["hdiutil", "create", "-quiet", "-srcfolder", src, "-volname",
                                "SecUpd Teste", "-format", "UDZO", str(dmg)], capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        ent = [entrada(item("10.4-sec-teste", "Teste", "05_10.4_Tiger/SecUpdTeste.dmg",
                            "Segurança", "10.4", "10.4 Tiger"), rl.INSTALAR, 1)]
        cod, saida = rodar(self.base, self.gravar(ent), "s\nn\n", self.env, simular=False)
        self.assertEqual(cod, 0, saida)
        linha = self.log.read_text().strip()
        self.assertTrue(linha.startswith("/Volumes/") and linha.endswith("/SecUpd Teste.pkg"), linha)
        self.assertFalse(Path(linha).exists(), "o volume deveria ter sido desmontado")


@unittest.skipUnless(SH and shutil.which("tar") and shutil.which("curl"), "sem sh, tar ou curl")
class TestListaPronta(unittest.TestCase):
    """A lista que vai dentro do Assistente: qualquer pasta, e baixa os essenciais que faltam.

    O `curl` e o servidor são de verdade (neste computador); só o `installer` é de mentira."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        self.base = self.raiz / "Meus updates" / "10.4"
        self.base.mkdir(parents=True)
        self.site = self.raiz / "site"
        criar_tar(self.site / "Seg.tar", "Seg.pkg")
        criar_tar(self.site / "Combo.tar", "Combo.pkg")
        self.pedidos = pedidos = []
        site = self.site

        class Servidor(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                dados = (site / self.path.lstrip("/")).read_bytes()
                inicio = int((self.headers.get("Range") or "bytes=0-")[6:].split("-")[0])
                pedidos.append((self.path, inicio))
                self.send_response(206 if inicio else 200)
                if inicio:
                    self.send_header("Content-Range", f"bytes {inicio}-{len(dados) - 1}/{len(dados)}")
                self.send_header("Content-Length", str(len(dados) - inicio))
                self.end_headers()
                self.wfile.write(dados[inicio:])

            def log_message(self, *a):
                pass

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Servidor)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        falso = self.raiz / "installer_falso"
        falso.write_bytes(b'#!/bin/sh\necho "$2" >> "$LOG_FALSO"\nexit 0\n')
        os.chmod(falso, 0o755)
        self.log = self.raiz / "installer.log"
        self.env = dict(os.environ, TESTE_INSTALLER=falso.as_posix(), LOG_FALSO=str(self.log),
                        ARQUIVO_ESTADO=str(self.raiz / "estado.txt"), VERSAO_DE_TESTE="10.4.11",
                        TESTE_RECIBOS=(self.raiz / "Receipts").as_posix(), no_proxy="127.0.0.1",
                        TESTE_RAIZ=(self.raiz / "disco").as_posix())
        self.passos = [self.passo("combo", "Combo", baixa=True, fase="combo"),
                       self.passo("velho", "Velho", se_falta="novo"),
                       self.passo("novo", "Novo"),
                       self.passo("seg", "Seg", baixa=True, recibo="Seg.pkg")]

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def programa(self, caminho, versao):
        p = self.raiz / "disco" / caminho / "Contents" / "Info.plist"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "wb") as f:
            plistlib.dump({"CFBundleShortVersionString": versao}, f)

    def passo(self, id_, nome, baixa=False, fase="depois", se_falta="", recibo="", programa=(),
              registro=None):
        arq = self.site / f"{nome}.tar"
        if not arq.exists():
            criar_tar(arq, f"{nome}.pkg")
        return {"fase": fase, "essencial": baixa, "baixa": baixa, "id": id_, "nome": nome,
                "arquivo": f"05_10.4_Tiger/x/{nome}.tar", "tamanho": arq.stat().st_size,
                "url": f"http://127.0.0.1:{self.srv.server_address[1]}/{nome}.tar",
                "sha1": hashlib.sha1(arq.read_bytes()).hexdigest() if baixa else "",
                "registro": registro or (recibo, "", ""), "se_falta": se_falta, "programa": programa}

    def registro(self, nome, versao, data=None):
        p = self.raiz / "Receipts" / nome / "Contents" / "Info.plist"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "wb") as f:
            plistlib.dump({"CFBundleShortVersionString": versao, **({"IFPkgBuildDate": data} if data else {})}, f)

    def rodar(self, *opcoes, **env):
        lista = self.raiz / "Assistente.app" / "LISTA_10.4.sh"  # longe da pasta dos updates
        lista.parent.mkdir(exist_ok=True)
        lista.write_bytes(instalador.gerar_script("10.4", "10.4 Tiger", self.passos, "agora",
                                                  pronta=True).encode("ascii"))
        r = subprocess.run([SH, lista.as_posix(), *opcoes, "--pasta=" + self.base.as_posix()],
                           cwd=self.raiz, capture_output=True, stdin=subprocess.DEVNULL,
                           env=dict(self.env, **env), timeout=90)
        return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")

    def itens(self, **env):
        cod, saida = self.rodar("--lista", **env)
        self.assertEqual(cod, 0, saida)
        return {c[3]: c for c in (l.split("\t") for l in saida.splitlines()) if c[0] == "ITEM"}

    def instalados(self):
        return [Path(l).name for l in self.log.read_text().split("\n") if l] if self.log.exists() else []

    def test_pasta_vazia_baixa_so_o_essencial(self):
        itens = self.itens()
        self.assertEqual(set(itens), {"combo", "seg"})  # opcional que não está na pasta não aparece
        self.assertEqual(itens["combo"][7:], ["1", ""])  # o Mac já está no 10.4.11
        self.assertEqual(itens["seg"][8], str(self.passos[3]["tamanho"]))
        self.assertEqual(self.pedidos, [])  # listar não baixa nada
        cod, saida = self.rodar("--automatico")
        self.assertEqual(cod, 0, saida)
        self.assertIn("@@BAIXANDO\t1\t1\tSeg", saida)
        self.assertIn("@@OK\tseg", saida)
        self.assertEqual(self.instalados(), ["Seg.pkg"])
        self.assertEqual((self.base / "Seg.tar").read_bytes(), (self.site / "Seg.tar").read_bytes())
        self.assertEqual([p.name for p in self.base.iterdir()], ["Seg.tar"])  # sem restos

    def test_sistema_antigo_baixa_tudo_antes_do_combo(self):
        cod, saida = self.rodar("--automatico", VERSAO_DE_TESTE="10.4.6")
        self.assertEqual(cod, 3, saida)
        self.assertLess(saida.index("@@BAIXANDO\t2\t2\tSeg"), saida.index("@@ITEM"))
        self.assertEqual(self.instalados(), ["Combo.pkg"])
        self.assertTrue((self.base / "Seg.tar").is_file())  # depois de reiniciar, já está aqui

    def test_arquivo_adulterado_nao_e_instalado(self):
        self.passos[3]["sha1"] = "0" * 40
        cod, saida = self.rodar("--automatico")
        self.assertEqual(cod, 5, saida)
        self.assertIn("@@FIM\t5\tSeg", saida)
        self.assertEqual(self.instalados(), [])
        self.assertFalse((self.base / "Seg.tar").exists())

    def test_continua_de_onde_parou_e_avisa_sem_internet(self):
        (self.base / "Seg.tar.baixando").write_bytes((self.site / "Seg.tar").read_bytes()[:3000])
        cod, saida = self.rodar("--automatico")
        self.assertEqual(cod, 0, saida)
        self.assertEqual(self.pedidos, [("/Seg.tar", 3000)])
        self.passos[3].update(id="outro", nome="Outro", arquivo="Outro.tar", recibo="",
                              url="http://127.0.0.1:9/Outro.tar")
        cod, saida = self.rodar("--automatico")
        self.assertEqual(cod, 5, saida)
        self.assertIn("Confira se este Mac esta na internet", saida)
        self.assertEqual(self.instalados(), ["Seg.pkg"])  # nada além do que já tinha entrado

    def test_reconhece_os_arquivos_da_pessoa(self):
        # Seg inteiro numa subpasta, Novo já aberto pelo Mac (o .tar de dentro) e Velho em pasta.
        (self.base / "seg").mkdir()
        shutil.copy(self.site / "Seg.tar", self.base / "seg" / "Seg.tar")
        with open(self.base / "Novo.pkg.tar", "wb") as f:
            f.write(b"x" * (self.passos[2]["tamanho"] - 10240))
        criar_pkg(self.base / "Velho.pkg")
        itens = self.itens()
        self.assertEqual(set(itens), {"combo", "novo", "seg"})  # o Novo dispensa o Velho
        self.assertTrue(itens["seg"][6].endswith("seg/Seg.tar"))
        self.assertEqual(itens["seg"][8], "")
        (self.base / "Novo.pkg.tar").write_bytes(b"x")  # outro tamanho: não é ele
        self.assertEqual(set(self.itens()), {"combo", "velho", "seg"})
        (self.base / "seg" / "Seg.tar").write_bytes(b"pela metade")
        self.assertNotEqual(self.itens()["seg"][8], "")  # incompleto: baixa de novo

    def test_update_so_aparece_se_o_programa_existir(self):
        # Relato de usuário (24/12/2026): o update do iPhoto só entra com o iLife instalado.
        iphoto = "/Applications/iWork '08/iPhoto.app"
        self.passos += [self.passo("ip6", "iPhoto604", programa=(iphoto, "6", "6.0.4", "1")),
                        self.passo("ip7", "iPhoto715", programa=(iphoto, "7", "7.1.5", "1"))]
        for nome in ("iPhoto604", "iPhoto715"):
            shutil.copy(self.site / f"{nome}.tar", self.base)
        cod, saida = self.rodar("--lista")
        self.assertEqual([l.split("\t")[1] for l in saida.splitlines() if l.startswith("FORA")],
                         ["ip6", "ip7"])
        self.assertNotIn("ip7", self.itens())
        self.programa(iphoto[1:], "7.1.4")
        itens = self.itens()
        self.assertNotIn("ip6", itens)  # o update do 6 não serve no 7
        self.assertEqual(itens["ip7"][7], "0")
        cod, saida = self.rodar("--automatico", "--com-opcionais")
        self.assertEqual(cod, 0, saida)
        self.assertEqual(self.instalados(), ["Seg.pkg", "iPhoto715.pkg"])
        self.programa(iphoto[1:], "7.1.5")
        self.assertEqual(self.itens()["ip7"][7], "1")

    def test_itunes_trocado_por_um_antigo_volta_para_a_lista(self):
        # Relato de usuário: o DVD do iLife põe um iTunes antigo por cima do 9.2.1.
        self.passos.append(self.passo("itunes", "iTunes9.2.1",
                                      programa=("/Applications/iTunes.app", "", "9.2.1", "0")))
        shutil.copy(self.site / "iTunes9.2.1.tar", self.base)
        self.assertEqual(self.itens()["itunes"][7], "0")  # sem iTunes nenhum: instala
        (self.raiz / "estado.txt").write_text("itunes\n")
        self.programa("Applications/iTunes.app", "9.2.1")
        self.assertEqual(self.itens()["itunes"][7], "1")
        self.programa("Applications/iTunes.app", "7.3")
        self.assertEqual(self.itens()["itunes"][7], "0")
        self.programa("Applications/iTunes.app", "10.0")
        self.assertEqual(self.itens()["itunes"][7], "1")  # mais novo: não volta atrás

    def test_instala_so_os_escolhidos(self):
        # Pedido de usuário (24/12/2026): uma caixa de seleção em cada update.
        self.passos.append(self.passo("outro", "Outro"))
        for nome in ("Novo", "Outro"):
            shutil.copy(self.site / f"{nome}.tar", self.base)
        cod, saida = self.rodar("--automatico", "--escolhidos=outro")
        self.assertEqual(cod, 0, saida)
        self.assertEqual(self.instalados(), ["Outro.pkg"])  # opcional marcado, sem --com-opcionais
        self.assertEqual(self.pedidos, [])  # o essencial desmarcado não é baixado
        self.assertIn("@@ITEM\t1\t1\tOutro", saida)
        cod, saida = self.rodar("--lista", "--escolhidos=outro")
        self.assertIn("\tseg\t", saida)  # a lista da janela mostra todos
        cod, saida = self.rodar("--automatico", "--escolhidos=seg,novo")
        self.assertEqual(cod, 0, saida)
        self.assertEqual(self.instalados(), ["Outro.pkg", "Novo.pkg", "Seg.pkg"])  # na ordem da lista

    def test_escolhidos_com_o_combo(self):
        shutil.copy(self.site / "Novo.tar", self.base)
        cod, saida = self.rodar("--automatico", "--escolhidos=combo,novo", VERSAO_DE_TESTE="10.4.6")
        self.assertEqual(cod, 3, saida)
        self.assertEqual(self.instalados(), ["Combo.pkg"])
        self.assertEqual([p for p, _ in self.pedidos], ["/Combo.tar"])  # sem o Seg, desmarcado

    def test_reconhece_o_que_foi_instalado_por_outro_meio(self):
        # Relato de usuário (24/12/2026): estava tudo instalado e ele só viu o Combo e o Security.
        dia = datetime.datetime
        for id_, versao, data in (("h20", "2.0.5", "20060515213938"), ("h21", "2.1.2", "20081213042155")):
            self.passos.append(self.passo(id_, "Pacote_" + id_, registro=("Helium.pkg", versao, data)))
            shutil.copy(self.site / f"Pacote_{id_}.tar", self.base)
        feitos = lambda: [i for i, c in self.itens().items() if c[7] == "1" and i != "combo"]
        self.assertEqual(feitos(), [])
        self.registro("Helium.pkg", "2.0.5", dia(2006, 5, 15, 21, 39, 38))
        self.assertEqual(feitos(), ["h20"])
        self.registro("Helium.pkg", "2.1.2", dia(2007, 1, 1))  # mesma versão, pacote mais antigo
        self.assertEqual(feitos(), ["h20"])
        self.registro("Helium.pkg", "2.1.2", dia(2008, 12, 13, 4, 21, 55))
        self.assertEqual(feitos(), ["h20", "h21"])
        self.registro("Helium.pkg", "2.1.2")  # registro sem data: vale a versão
        self.assertEqual(feitos(), ["h20", "h21"])
        cod, saida = self.rodar("--automatico", "--com-opcionais")
        self.assertEqual(self.instalados(), ["Seg.pkg"])  # nada por cima do que já estava

    def test_opcional_que_da_para_baixar(self):
        # Pedido de usuário (24/12/2026): "ele não consegue ver ou baixar on-line".
        self.passos += [{**self.passo("qt", "QT", baixa=True), "essencial": False},
                        {**self.passo("ip7", "iPhoto715", baixa=True, programa=(
                            "/Applications/iPhoto.app", "7", "7.1.5", "1")), "essencial": False}]
        itens = self.itens()
        self.assertEqual(itens["qt"][2], "0")
        self.assertEqual(itens["qt"][8], str(self.passos[4]["tamanho"]))
        self.assertNotIn("ip7", itens)  # sem o programa, nem oferece
        cod, saida = self.rodar("--automatico")
        self.assertEqual(self.instalados(), ["Seg.pkg"])  # sem marcar, não baixa
        cod, saida = self.rodar("--automatico", "--com-opcionais")
        self.assertEqual(self.instalados(), ["Seg.pkg"])
        cod, saida = self.rodar("--automatico", "--escolhidos=qt")
        self.assertEqual(cod, 0, saida)
        self.assertEqual(self.instalados(), ["Seg.pkg", "QT.pkg"])
        self.assertEqual([p for p, _ in self.pedidos], ["/Seg.tar", "/QT.tar"])

    def test_opcional_que_nao_baixou_nao_para_o_resto(self):
        self.passos.insert(1, {**self.passo("qt", "QT", baixa=True), "essencial": False,
                               "url": "http://127.0.0.1:9/QT.tar"})
        cod, saida = self.rodar("--automatico", "--escolhidos=qt,seg")
        self.assertEqual(cod, 0, saida)
        self.assertIn("E opcional: sigo sem ele", saida)
        self.assertEqual(self.instalados(), ["Seg.pkg"])

    def test_sem_espaco_no_disco(self):
        # 2 milhões de MB: nenhum disco de teste tem.
        self.passos[3]["tamanho"] = 9 * 10**15
        cod, saida = self.rodar("--automatico")
        self.assertEqual(cod, 6, saida)
        self.assertEqual(self.pedidos, [])

    def test_o_novo_volta_por_cima_do_antigo(self):
        # Instalar um update antigo que faltava não pode deixar arquivos velhos sobre os novos.
        self.passos[2]["depois_dele"] = "seg"
        self.passos[3]["depois_dele"] = ""
        for nome in ("Novo", "Seg"):
            shutil.copy(self.site / f"{nome}.tar", self.base)
        self.registro("Seg.pkg", "1.0")
        self.assertEqual(self.itens()["seg"][7], "1")
        cod, saida = self.rodar("--automatico", "--escolhidos=novo")
        self.assertEqual(cod, 0, saida)
        self.assertEqual(self.instalados(), ["Novo.pkg", "Seg.pkg"])
        self.assertIn("@@ITEM\t2\t2\tSeg", saida)
        self.log.unlink()
        cod, saida = self.rodar("--automatico", "--escolhidos=novo,seg")  # nada mudou: nada a fazer
        self.assertEqual((cod, self.instalados()), (2, []), saida)

    def test_dispensado_por_um_que_ja_esta_instalado(self):
        shutil.copy(self.site / "Velho.tar", self.base)
        self.assertIn("velho", self.itens())
        self.passos[2]["registro"] = ("Novo.pkg", "", "")
        self.registro("Novo.pkg", "1.0")
        self.assertNotIn("velho", self.itens())  # o Novo já trouxe tudo dele

    def test_pedaco_vai_junto_com_o_principal(self):
        # Caso real: no 10.5 a Apple entregava o iTunes em seis pacotes.
        self.passos.insert(3, {**self.passo("corefp", "CoreFP"), "junto": "itunes"})
        self.passos.append(self.passo("itunes", "iTunes"))
        for nome in ("CoreFP", "iTunes"):
            shutil.copy(self.site / f"{nome}.tar", self.base)
        self.assertNotIn("corefp", self.itens())
        cod, saida = self.rodar("--automatico", "--escolhidos=itunes")
        self.assertEqual(self.instalados(), ["CoreFP.pkg", "iTunes.pkg"], saida)

    def test_versao_minima_e_programas_alternativos(self):
        iphoto, live = "/Applications/iPhoto.app", "/Library/QuickTime/Live Type.component"
        self.passos += [self.passo("ip606", "iPhoto606", programa=(iphoto, "6.0.5", "6.0.6", "1")),
                        self.passo("pro", "Pro", programa=("/Applications/Motion.app|" + live, "", "", "1")),
                        self.passo("gb", "GB", programa=("/Applications/GarageBand.app", "1", "1.1.0", "1"))]
        for nome in ("iPhoto606", "Pro", "GB"):
            shutil.copy(self.site / f"{nome}.tar", self.base)
        self.programa(iphoto[1:], "6.0.1")
        self.programa("Applications/GarageBand.app", "GarageBand 1.0.1 (20)")
        self.assertEqual(set(self.itens()), {"combo", "seg", "gb"})  # o 6.0.6 pede ao menos o 6.0.5
        self.programa(iphoto[1:], "6.0.5")
        self.programa(live[1:], "2.0")
        self.programa("Applications/GarageBand.app", "GarageBand 1.1.0 (26)")
        itens = self.itens()
        self.assertEqual({i: c[7] for i, c in itens.items() if i in ("ip606", "pro", "gb")},
                         {"ip606": "0", "pro": "0", "gb": "1"})

    def test_registro_do_pkgutil(self):
        self.passos[2]["registro"] = ("com.apple.pkg.Novo", "", "")
        shutil.copy(self.site / "Novo.tar", self.base)
        self.assertEqual(self.itens()["novo"][7], "0")
        (self.raiz / "Receipts").mkdir()
        (self.raiz / "Receipts" / "com.apple.pkg.Novo").write_text("")
        self.assertEqual(self.itens()["novo"][7], "1")

    def test_o_que_falhou_aparece_como_falha(self):
        falso = self.raiz / "installer_falso"
        bom = falso.read_bytes()
        falso.write_bytes(b"#!/bin/sh\nexit 1\n")
        shutil.copy(self.site / "Novo.tar", self.base)
        cod, saida = self.rodar("--automatico", "--escolhidos=novo")
        self.assertIn("@@FALHOU\tnovo", saida)
        self.assertEqual(self.itens()["novo"][7], "2")
        falso.write_bytes(bom)
        cod, saida = self.rodar("--automatico", "--escolhidos=novo")
        self.assertEqual(cod, 0, saida)
        self.assertEqual(self.itens()["novo"][7], "1")

    def test_recibo_da_apple_conta_como_instalado(self):
        (self.raiz / "Receipts" / "Seg.pkg").mkdir(parents=True)
        self.assertEqual(self.itens()["seg"][7:], ["1", ""])
        cod, saida = self.rodar("--automatico")
        self.assertIn("@@FIM\t2\tnada a fazer", saida)

    def lista(self, versao):
        """Os passos da lista pronta da versão, depois de conferir o que vale para todas."""
        arq = RAIZ / "mac_antigo" / "AssistenteUpdates" / f"LISTA_{versao}.sh"
        texto = arq.read_bytes().replace(b"\r\n", b"\n").decode("ascii")
        self.assertIn(instalador._MOTOR, texto, "rode scripts/gerar_lista_pronta.py de novo")
        passos = re.findall(r"^  passo (\w+) (\d) '([^']*)' '((?:[^']|'\\'')*)' '([^']*)' '([^']*)' "
                            r"'(\d+)' '([^']*)' '([^']*)' '([^']*)'"
                            r" '((?:[^']|'\\'')*)' '([\d.]*)' '([\d.]*)' '([01]?)' '([\d.]*)' '(\d*)'"
                            r" '([^']*)' '([^']*)'$", texto, re.M)
        self.assertEqual(len(passos), texto.count("\n  passo "))
        ids = [p[2] for p in passos]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([n for n, p in enumerate(passos) if p[0] == "combo"], [0])  # um só, na frente
        self.assertNotIn("antes", [p[0] for p in passos])
        for n, p in enumerate(passos):
            self.assertRegex(p[2], r"^[A-Za-z0-9._+-]+$")  # vão separados por vírgula no --escolhidos
            if p[1] in "23":  # só de onde o Mac antigo consegue baixar, com o SHA-1 para conferir
                self.assertNotIn("http://download.info", p[5])
                self.assertRegex(p[5], r"^(http://([a-z]+\.)?(apple|archive|sdfox7)\.(com|org)/"
                                       r"|https://download\.info\.apple\.com/)")
                self.assertRegex(p[7], r"^[0-9a-f]{40}$")
                self.assertGreater(int(p[6]), 0)
            else:
                self.assertTrue(p[9] or p[0] == "manual" or not p[5], p[2])
            for outro in (*p[9].split(), *p[16].split(), *p[17].split()):  # citam quem vem depois
                self.assertGreater(ids.index(outro), n, (p[2], outro))
            if p[0] == "depois" and not p[8]:  # sem recibo para olhar, tem de haver a versão do programa
                self.assertTrue(p[12], p[2])
        return passos

    def antes(self, passos, *nomes):
        ids = [p[2] for p in passos]
        onde = [next(n for n, i in enumerate(ids) if i.endswith(x)) for x in nomes]
        self.assertEqual(onde, sorted(onde), nomes)

    def test_lista_do_jaguar(self):
        passos = self.lista("10.2")
        self.antes(passos, "combo-10.2.8", "sec-2003-11-19", "sec-2004-05-03", "sec-2004-09-07",
                   "sec-2005-001")
        self.antes(passos, "bluetooth-1.3.3", "bluetooth-1.3.4")
        self.antes(passos, "app-qt-6.5.3", "soundtrackupdate1.2")

    def test_lista_do_panther(self):
        # Relato de usuário (24/12/2026): no 10.3 ele ainda esperava o arquivo do Mac novo.
        passos = self.lista("10.3")
        essenciais = [p[2] for p in passos if p[1] == "2"]
        for i in ("sys-combo-10.3.9", "rt-java-10.3.9-fix", "sec-2006-006", "sec-2007-002",
                  "sec-2007-005", "sec-2007-008"):
            self.assertIn("10.3-" + i, essenciais)
        self.antes(passos, "combo-10.3.9", "rt-java-10.3.9-fix", "sec-2006-006", "sec-2007-002",
                   "rt-java-10.3-u5", "sec-2007-005", "sec-2007-008")
        self.antes(passos, "app-ical-1.5.5", "app-isync-1.5", "sec-2005-004")  # o iSync pede o iCal
        self.antes(passos, "app-qt-7.5", "proappsupdate2005-02", "motion2.0.1")
        self.antes(passos, "proappsupdate2005-01", "qmaster2.0.1", "app-qt-7.5", "compressorupdate2.0.1")
        por_id = {p[2]: p for p in passos}
        self.assertEqual(por_id["10.3-app-iphoto-6.0.6"][10:14],
                         ("/Applications/iPhoto.app", "6.0.5", "6.0.6", "1"))

    def test_lista_do_leopard(self):
        passos = self.lista("10.5")
        self.antes(passos, "combo-10.5.8", "sec-2011-004", "rt-java-u10")
        por_id = {p[2]: p for p in passos}
        self.assertEqual(por_id["10.5-sec-2011-004"][8], "com.apple.pkg.update.security.2011.004.leopard")
        pedacos = [p[2] for p in passos if p[17]]
        self.assertEqual(len(pedacos), 5)
        for i in pedacos:
            self.antes(passos, i, "app-itunes-10.6.3")

    def test_lista_do_tiger(self):
        passos = self.lista("10.4")
        ids = [p[2] for p in passos]
        essenciais = [p[2] for p in passos if p[1] == "2"]
        self.assertEqual(essenciais[0], "10.4-sys-combo-10.4.11")
        self.assertIn("10.4-sec-2009-005", essenciais)
        # A ordem que um usuário usou no Tiger em 24/12/2026 (registro do Instalador): o que
        # depende de outro vem depois dele; o iTunes, depois dos updates do iLife.
        def antes(*nomes):
            self.antes(passos, *nomes)
        antes("combo-10.4.11", "java131and142release2", "j2se50release4", "java-r5", "java-r6",
              "java-r7", "java-r8", "java-r9")
        for programa in ("iphoto-714", "iphoto-715", "imovie-714", "idvd-704"):
            antes("app-qt-7.6.4", programa, "app-itunes-9.2.1")
        antes("sec-2009-005", "app-safari-4.1.3")
        por_id = {p[2]: p for p in passos}
        self.assertEqual(por_id["10.4-swcdn-061-5569-iphoto-715"][10:14],
                         ("/Applications/iPhoto.app", "7", "7.1.5", "1"))
        self.assertEqual(por_id["10.4-rt-java-r9"][8], "JavaForMacOSX10.4Release9.pkg")


class TestRelatorioECompartilhamento(unittest.TestCase):
    def test_relatorio_grava_script_e_avisa_no_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            it = item("10.3-sec-x", "Security Update X", "04/x.dmg", "Segurança")
            e = entrada(it, rl.INSTALAR, 1)
            e.update({"motivo": "m", "evidencias": [], "coberto_por": None, "ficha": {}})
            res = {"base": str(base), "gerado_em": "agora", "plataforma": "teste",
                   "nao_baixados": {}, "versoes": {"10.3": [e]}, "inventario": []}
            saidas = rl.gravar_relatorios(res, base)
            self.assertEqual(saidas["scripts"], {"10.3": base / "INSTALAR_10.3_Panther.command"})
            pagina = saidas["html"].read_text(encoding="utf-8")
            self.assertIn("Instalar sozinho no Mac antigo", pagina)
            self.assertIn("INSTALAR_10.3_Panther.command", pagina)
            # O Assistente (janela de Mac) vai junto, para compilar no Mac antigo.
            self.assertEqual(saidas["assistente"], base / "Compilar o Assistente.command")
            self.assertTrue((base / "Assistente_codigo" / "main.m").is_file())
            self.assertNotIn(b"\r\n", (base / "Assistente_codigo" / "main.m").read_bytes())
            self.assertTrue((base / "Assistente_codigo" / "LISTA_10.4.sh").is_file())
            self.assertIn("Prefere uma janela de Mac?", pagina)
            if os.name == "posix":
                self.assertTrue(os.access(saidas["assistente"], os.X_OK))

    @unittest.skipUnless(SH, "sem sh")
    def test_compilar_avisa_sem_compilador_e_compila_no_mac(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            cmd = instalador.copiar_assistente(base)
            r = subprocess.run([SH, "-n", cmd.name], cwd=base, capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            env = dict(os.environ, ALVO_MINIMO="11.0", NAO_ABRIR="1")
            r = subprocess.run([SH, cmd.name], cwd=base, capture_output=True, env=env, timeout=300)
            saida = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
            binario = base / "Assistente de Updates.app" / "Contents" / "MacOS" / "AssistenteUpdates"
            if sys.platform == "darwin" and shutil.which("cc"):
                # No Mac do GitHub: o mesmo clique, com o compilador atual (confere o código).
                self.assertEqual(r.returncode, 0, saida)
                self.assertTrue(binario.is_file(), saida)
                self.assertTrue((binario.parent.parent / "Info.plist").is_file())
            elif not Path("/usr/bin/gcc").exists() and not Path("/usr/bin/cc").exists():
                self.assertEqual(r.returncode, 1)
                self.assertIn("Xcode Tools 1.5", saida)
                self.assertFalse(binario.exists())

    def test_codigo_compila_com_os_headers_do_panther(self):
        # O Xcode atual não pega isto: no 10.2/10.3 kAuthorizationRightExecute só existe em
        # AuthorizationTags.h, e o gcc antigo reclama de tipos que o clang aceita (erro real
        # de um usuário no Panther, 24/12/2026).
        codigo = (RAIZ / "mac_antigo" / "AssistenteUpdates" / "main.m").read_text(encoding="utf-8")
        self.assertIn('#define kAuthorizationRightExecute "system.privilege.admin"', codigo)
        self.assertIn("(NSApplicationTerminateReply)applicationShouldTerminate:", codigo)
        self.assertNotRegex(codigo, r"\[\[\w+ objectAtIndex:[^\]]+\] length\]")

    @unittest.skipUnless(SH, "sem sh")
    def test_compilar_grava_o_erro_num_arquivo(self):
        falha = ('#!/bin/sh\ncase "$1" in --version) echo "gcc falso 3.3"; exit 0;; esac\n'
                 "echo \"main.m:393: error: \\`kAuthorizationRightExecute' undeclared\" >&2\nexit 1\n")
        sucesso = ('#!/bin/sh\ncase "$1" in --version) echo "gcc falso 3.3"; exit 0;; esac\n'
                   'while [ $# -gt 0 ]; do if [ "$1" = "-o" ]; then : > "$2"; fi; shift; done\n'
                   'echo "main.m:196: warning: so um aviso"\nexit 0\n')
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            cmd = instalador.copiar_assistente(base)
            relato = base / "Erro ao compilar o Assistente.txt"
            binario = base / "Assistente de Updates.app" / "Contents" / "MacOS" / "AssistenteUpdates"
            for nome, script, codigo in (("cc_falha", falha, 1), ("cc_ok", sucesso, 0)):
                cc = base / nome
                cc.write_bytes(script.encode("ascii"))
                cc.chmod(0o755)
                env = dict(os.environ, COMPILADOR_TESTE=cc.as_posix(), NAO_ABRIR="1")
                r = subprocess.run([SH, cmd.name], cwd=base, capture_output=True, env=env, timeout=60)
                saida = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
                self.assertEqual(r.returncode, codigo, saida)
                self.assertFalse((base / "Erro ao compilar o Assistente.txt.tmp").exists())
                if codigo:
                    texto = relato.read_text(encoding="utf-8", errors="replace")
                    self.assertIn("kAuthorizationRightExecute", texto)
                    self.assertIn("Compilador:", texto)
                    self.assertIn("gcc falso 3.3", texto)
                    self.assertIn("Erro ao compilar o Assistente.txt", saida)
                    self.assertFalse(binario.exists())
                else:
                    self.assertFalse(relato.exists())  # deu certo: o relato antigo some
                    self.assertTrue(binario.is_file())
                    self.assertIn("so um aviso", saida)
                    recursos = binario.parent.parent / "Resources"
                    self.assertTrue((recursos / "LISTA_10.4.sh").is_file())

    def test_codigo_do_assistente_compila_no_gcc_antigo(self):
        codigo = (RAIZ / "mac_antigo" / "AssistenteUpdates" / "main.m").read_text(encoding="utf-8")
        self.assertEqual(declaracoes_depois_de_comandos(codigo), [])
        # Objective-C 1.0 e só o que existe no 10.2
        for proibido in (r"\bNSU?Integer\b", r"@property", r"@synthesize", r"@autoreleasepool",
                         r"\binstancetype\b", r"@\[", r"@\{", r"\^\s*\{", r"for\s*\([^;]*\bin\b",
                         r"for\s*\(\s*(?:unsigned|int|NSString|BOOL|id)\b"):
            self.assertIsNone(re.search(proibido, _sem_comentarios_e_textos(codigo)), proibido)
        acento = [m.group(0) for m in re.finditer(r'@"(?:[^"\\]|\\.)*"', codigo)
                  if any(ord(c) > 127 for c in m.group(0))]
        self.assertEqual(acento, [], "texto com acento vai em T(\"...\"), não em @\"...\"")

    def test_verificador_de_declaracoes_pega_o_erro(self):
        ruim = "void f()\n{\n    int a = 1;\n    a++;\n    int b = 2;\n}\n"
        bom = ("void f()\n{\n    NSString *s = [x metodo:\n        @\"/um/caminho\"];\n    int b;\n"
               "    b = 2;\n    if (b) {\n        int c = b;\n        c++;\n    }\n}\n")
        self.assertEqual(declaracoes_depois_de_comandos(ruim), [(5, "int b = 2;")])
        self.assertEqual(declaracoes_depois_de_comandos(bom), [])

    @unittest.skipUnless(sys.platform == "darwin" and shutil.which("cc") and SH,
                         "compila e roda o Assistente: só num Mac")
    def test_assistente_acha_o_instalador(self):
        # Compila o Assistente de verdade e roda a MESMA busca da janela (--procurar).
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp).resolve()
            kit = raiz / "kit"
            kit.mkdir()
            cmd = instalador.copiar_assistente(kit)
            env = dict(os.environ, ALVO_MINIMO="11.0", NAO_ABRIR="1")
            r = subprocess.run([SH, cmd.name], cwd=kit, capture_output=True, env=env, timeout=300)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            binario = kit / "Assistente de Updates.app" / "Contents" / "MacOS" / "AssistenteUpdates"
            # Sem a senha de administrador, o --como-root não roda nada.
            r = subprocess.run([str(binario), "--como-root", "/bin/echo"], capture_output=True, timeout=60)
            self.assertEqual(r.stdout.decode(), "@@FIM\t1\tsem a permissao de administrador\n")

            mesa = raiz / "Desktop"
            base = mesa / "Mac_OS_X_PPC_Updates"
            sub = base / "05_10.4_Tiger" / "02_Seguranca"
            sub.mkdir(parents=True)
            tiger = base / "INSTALAR_10.4_Tiger.command"
            panther = base / "INSTALAR_10.3_Panther.command"
            for f in (tiger, panther):
                f.write_text("#!/bin/sh\n", encoding="utf-8")
            codigo = mesa / "mac" / "mac_antigo"
            (codigo / "AssistenteUpdates").mkdir(parents=True)
            (codigo / "AssistenteUpdates" / "main.m").write_text("// código", encoding="utf-8")
            (codigo / "Compilar o Assistente.command").write_text("#!/bin/sh\n", encoding="utf-8")
            vazia = raiz / "vazia"
            vazia.mkdir()
            so_panther = raiz / "so_panther"
            so_panther.mkdir()
            (so_panther / "INSTALAR_10.3_Panther.command").write_text("#!/bin/sh\n", encoding="utf-8")

            def procurar(caminho, versao="10.4"):
                r = subprocess.run([str(binario), "--procurar", str(caminho), versao],
                                   capture_output=True, timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr)
                return r.stdout.decode("utf-8").strip()

            self.assertEqual(procurar(base), f"ACHEI {tiger}")       # a pasta certa
            self.assertEqual(procurar(mesa), f"ACHEI {tiger}")       # a pasta de cima (a Mesa)
            self.assertEqual(procurar(sub), f"ACHEI {tiger}")        # uma subpasta dos updates
            self.assertEqual(procurar(tiger), f"ACHEI {tiger}")      # o próprio arquivo
            self.assertEqual(procurar(panther), f"ACHEI {tiger}")    # o arquivo errado, mas o certo está ao lado
            self.assertEqual(procurar(base, "10.3"), f"ACHEI {panther}")
            self.assertEqual(procurar(so_panther), f"OUTRA {so_panther / 'INSTALAR_10.3_Panther.command'}")
            self.assertEqual(procurar(codigo), "CODIGO")             # a mac_antigo do ZIP do GitHub
            self.assertEqual(procurar(vazia), "NADA")

    def test_pagina_da_rede_aponta_o_script(self):
        import baixador_macosx_ppc as bx
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            alvo = base / "INSTALAR_10.3_Panther.command"
            alvo.write_text("#!/bin/sh\n", encoding="utf-8")
            scripts = bx.scripts_compartilhaveis(base)
            self.assertEqual(scripts, {"10.3": alvo})
            pagina = bx.pagina_versao("10.3", {}, scripts["10.3"]).decode("ascii")
            self.assertIn('href="/INSTALAR_10.3_Panther.command"', pagina)
            self.assertNotIn("INSTALAR_", bx.pagina_versao("10.4", {}, None).decode("ascii"))
            instalador.copiar_assistente(base)
            kit = bx.kit_compartilhavel(base)
            self.assertEqual(sorted(kit), ["Compilar o Assistente.command", "Info.plist", "LISTA_10.2.sh",
                                           "LISTA_10.3.sh", "LISTA_10.4.sh", "LISTA_10.5.sh", "main.m"])
            pagina = bx.pagina_versao("10.3", {}, scripts["10.3"], kit).decode("ascii")
            self.assertIn('href="/Compilar%20o%20Assistente.command"', pagina)
            self.assertNotIn("Compilar", bx.pagina_versao("10.1", {}, None, kit).decode("ascii"))


if __name__ == "__main__":
    unittest.main()
