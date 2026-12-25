#!/usr/bin/env python3
"""Testes do Baixador (só biblioteca padrão).

  python3 -m unittest discover -s tests -v

Variáveis opcionais, ligadas no GitHub Actions:
  TESTES_REDE=1   inclui os testes que acessam os servidores da Apple
  EXIGIR_GUI=1    falha, em vez de pular, se não der para abrir a janela
"""
import contextlib
import http.client
import io
import os
import queue
import random
import re
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))
import baixador_macosx_ppc as app  # noqa: E402

LANCADOR = RAIZ / "Baixar_Updates_MacOSX.command"
MAC = sys.platform == "darwin"
REDE = os.environ.get("TESTES_REDE") == "1"
EXIGIR_GUI = os.environ.get("EXIGIR_GUI") == "1"


def itens_do_catalogo():
    return app.carregar_catalogo(app.localizar_catalogo())[1]


class PastaTemporaria(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)


class TestLancador(unittest.TestCase):
    def test_fim_de_linha_do_mac(self):
        # Com CRLF o macOS responde "env: bash\r: No such file or directory" e nada abre.
        dados = LANCADOR.read_bytes()
        self.assertTrue(dados.startswith(b"#!/usr/bin/env bash\n"))
        self.assertNotIn(b"\r", dados)

    def test_permissao_de_execucao_no_git(self):
        r = subprocess.run(["git", "ls-files", "-s", LANCADOR.name], cwd=RAIZ,
                           capture_output=True, text=True)
        if r.returncode or not r.stdout:
            self.skipTest("fora de um repositório git")
        self.assertTrue(r.stdout.startswith("100755"), r.stdout)

    @unittest.skipUnless(MAC, "só no macOS")
    def test_abre_no_mac(self):
        r = subprocess.run([str(LANCADOR), "--dry-run"], cwd="/", capture_output=True, text=True,
                           timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("DRY-RUN OK", r.stdout)


class TestCertificados(unittest.TestCase):
    @contextlib.contextmanager
    def python_sem_certificados(self):
        """Imita o Python do python.org antes do 'Install Certificates.command'."""
        with mock.patch.dict(sys.modules, {"certifi": None}), \
                mock.patch.dict(os.environ, {"SSL_CERT_FILE": "/nao/existe.pem",
                                             "SSL_CERT_DIR": "/nao/existe"}):
            yield

    def test_certificado_malformado_nao_derruba_os_outros(self):
        try:
            import certifi
            pem = Path(certifi.where()).read_text(encoding="utf-8")
        except ImportError:
            pem = app._pem_raizes_macos()
            if not pem and hasattr(ssl, "enum_certificates"):
                pem = "".join(ssl.DER_cert_to_PEM_cert(c)
                              for c, tipo, _ in ssl.enum_certificates("ROOT") if tipo == "x509_asn")
        if not pem:
            self.skipTest("sem certificados para testar")
        bons = pem.count("BEGIN CERTIFICATE")
        ruim = "-----BEGIN CERTIFICATE-----\nMIIBlixo==\n-----END CERTIFICATE-----\n"
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.assertEqual(app._carregar_pem(ctx, ruim + pem), bons)

    def test_validacao_continua_ligada(self):
        self.assertEqual(app.CONTEXTO_SSL.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(app.CONTEXTO_SSL.check_hostname)

    @unittest.skipUnless(MAC, "só no macOS")
    def test_usa_o_chaveiro_do_mac(self):
        # A leitura do chaveiro funciona em qualquer Python: num contexto vazio, só ela conta.
        vazio = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.assertGreater(app._carregar_pem(vazio, app._pem_raizes_macos()), 50)
        with self.python_sem_certificados():
            if ssl.create_default_context().get_ca_certs():
                # O Python da Apple (/usr/bin/python3) já confia no sistema e ignora
                # SSL_CERT_FILE: não dá para imitar o do python.org, e nem precisa.
                return
            self.assertGreater(len(app.criar_contexto_ssl().get_ca_certs()), 50)

    @unittest.skipUnless(MAC and REDE, "só no macOS, com TESTES_REDE=1")
    def test_https_da_apple_so_com_o_chaveiro(self):
        item = next(i for i in itens_do_catalogo() if i["id"] == "10.0-sys-combo-10.0.4")
        url = app.url_do_item(item)
        self.assertTrue(url.startswith("https://"))
        with self.python_sem_certificados():
            ctx = app.criar_contexto_ssl()
        pedido = urllib.request.Request(url, method="HEAD",
                                        headers={"User-Agent": app.USER_AGENT})
        with urllib.request.urlopen(pedido, timeout=60, context=ctx) as r:
            self.assertEqual(int(r.headers["Content-Length"]), item["tamanho_bytes"])


class TestCatalogo(unittest.TestCase):
    def test_dry_run(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            codigo = app.main(["--dry-run"])
        self.assertEqual(codigo, 0, saida.getvalue())
        self.assertIn("DRY-RUN OK", saida.getvalue())

    def test_ilife_e_iwork_so_quando_a_pessoa_marca(self):
        itens = itens_do_catalogo()
        versoes = [v for v, _, _ in app.VERSOES]
        for chave, entra in (("rota", False), ("principal", False), ("tudo", True)):
            p = app.PERFIS[chave]
            for escopo in ("opcionais", p["escopo"]):
                sel = app.filtrar(itens, versoes, p["categorias"], app.ESCOPOS[escopo][1])
                tem = any(it["categoria"] in app.CATEGORIAS_A_PARTE for it in sel)
                self.assertEqual(tem, entra, (chave, escopo))

    def test_programas_do_ilife_ficam_na_categoria_do_ilife(self):
        # Com a caixa do iLife desmarcada, a lista ainda mostrava o iPhoto no 10.1.
        nomes = re.compile(r"(?i)iphoto|imovie|idvd|garage ?band|iweb|iwork|ilife|keynote|"
                           r"\bpages\b|\bnumbers\b|final ?cut|\blogic|aperture|jam ?pack")
        for it in itens_do_catalogo():
            if nomes.search(f"{it['nome_oficial']} {it['arquivo_esperado'] or ''}"):
                self.assertIn(it["categoria"], app.CATEGORIAS_A_PARTE, it["id"])

    def test_lista_so_mostra_o_que_serve(self):
        # Sem link e sem precisar (ex.: Java que já vem no sistema): não aparece nem em Tudo.
        itens = itens_do_catalogo()
        sel = app.filtrar(itens, [v for v, _, _ in app.VERSOES], app.TODAS_CATEGORIAS,
                          app.ESCOPOS["acervo"][1])
        ids = {it["id"] for it in sel}
        for fora in ("10.0-kb-rt-j2se-1.3.0-nativo", "10.1-app-iphoto-dvd", "10.1-sys-10.1.1-10.1.4"):
            self.assertNotIn(fora, ids)
        self.assertIn("10.1-drv-airport-2.0.4", ids)  # alguém pode precisar: continua, sem link
        self.assertEqual({it["id"] for it in itens if app.item_baixavel(it) and not it["repetido_de"]}
                         - ids, set())

    def test_repetido_nao_aparece_mas_o_que_fica_sim(self):
        # Mesmos arquivos em outra embalagem: um só na lista; na pasta o app conhece os dois.
        itens = {it["id"]: it for it in itens_do_catalogo()}
        sel = {it["id"] for it in app.filtrar(itens.values(), [v for v, _, _ in app.VERSOES],
                                              app.TODAS_CATEGORIAS, app.ESCOPOS["acervo"][1])}
        repetidos = [it for it in itens.values() if it["repetido_de"]]
        self.assertTrue(repetidos)
        for it in repetidos:
            self.assertNotIn(it["id"], sel)
            self.assertIn(it["repetido_de"], sel)

    def test_nome_do_update_e_o_da_apple(self):
        # "ImageIO" sozinho não dizia nada e parecia repetido: é peça do iLife Support 8.3.1.
        itens = {it["id"]: it for it in itens_do_catalogo()}
        peca = itens["10.4-swcdn-061-5597-imageio"]
        self.assertEqual(peca["nome_oficial"], "iLife Support 8.3.1 — ImageIO")
        self.assertEqual(peca["categoria"], "iLife / iWork / Pro Apps")
        vistos = {}
        for it in app.filtrar(itens.values(), [v for v, _, _ in app.VERSOES],
                              app.TODAS_CATEGORIAS, app.ESCOPOS["acervo"][1]):
            chave = (it["os_codigo"], it["nome_oficial"])
            self.assertNotIn(chave, vistos, f"{it['id']} e {vistos.get(chave)} com o mesmo nome")
            vistos[chave] = it["id"]

    def test_so_updates_da_apple_para_mac_comum(self):
        for it in itens_do_catalogo():
            self.assertNotIn("Comunidade", it["nome_oficial"], it["id"])   # pacote de fã não entra
            if it["decisao"] != "EXCLUIR — SERVER":
                self.assertNotIn("Mac OS X Server", it["nome_oficial"], it["id"])

    def test_toda_descricao_diz_o_que_e(self):
        # O texto aparece ao passar o mouse: "instalador histórico" não explica nada.
        for it in itens_do_catalogo():
            if it["decisao"] != "EXCLUIR — SERVER":
                self.assertTrue(it["descricao"], it["id"])
                self.assertNotIn("fora da rota limpa", it["descricao"], it["id"])

    def test_destino_nunca_sai_da_pasta(self):
        with self.assertRaises(ValueError):
            app.destino_do_item(Path("pasta"), {"caminho_relativo": "../fora.dmg"})


CONTEUDO = random.Random(1).randbytes(700_000)


class ServidorDeTeste(BaseHTTPRequestHandler):
    """Faz o papel da Apple: /ok aceita retomada; os outros caminhos simulam defeitos."""
    quedas = 0

    def log_message(self, *args):
        pass

    def do_GET(self):
        dados, ini, tipo = CONTEUDO, 0, "application/octet-stream"
        faixa = self.headers.get("Range")
        if self.path == "/sumiu":
            self.send_error(404)
            return
        if self.path == "/html":
            dados, tipo = b"<html><body>Not here</body></html>", "text/html"
        elif self.path == "/html-disfarcado":
            dados = b"<html><body>Not here</body></html>"
        elif faixa and self.path != "/sem-range":
            ini = int(faixa[6:].split("-")[0])
        self.send_response(206 if ini else 200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados) - ini))
        if ini:
            self.send_header("Content-Range", f"bytes {ini}-{len(dados) - 1}/{len(dados)}")
        self.end_headers()
        if self.path == "/cai" and not ini:
            type(self).quedas += 1
            self.wfile.write(dados[:300_000])  # desliga no meio
            return
        self.wfile.write(dados[ini:])


class TestDownload(PastaTemporaria):
    def setUp(self):
        super().setUp()
        ServidorDeTeste.quedas = 0
        srv = ThreadingHTTPServer(("127.0.0.1", 0), ServidorDeTeste)
        srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.url = f"http://127.0.0.1:{srv.server_address[1]}"
        self.destino = self.pasta / "sub" / "arquivo.dmg"
        self.parte = self.destino.with_name("arquivo.dmg.part")

    def baixar(self, caminho, esperado=len(CONTEUDO)):
        controle = app.Controle()
        controle.dormir = lambda seg: None  # sem esperar entre as tentativas
        return app.baixar_arquivo(self.url + caminho, self.destino, esperado, controle)

    def test_baixa_e_depois_pula(self):
        self.assertEqual(self.baixar("/ok"), "BAIXADO")
        self.assertEqual(self.destino.read_bytes(), CONTEUDO)
        self.assertFalse(self.parte.exists())
        self.assertEqual(self.baixar("/ok"), "JA_EXISTIA")

    def test_retoma_do_part(self):
        for caminho in ("/ok", "/sem-range"):
            with self.subTest(caminho):
                self.destino.unlink() if self.destino.exists() else None
                self.parte.parent.mkdir(exist_ok=True)
                self.parte.write_bytes(CONTEUDO[:123_456])
                self.baixar(caminho)
                self.assertEqual(self.destino.read_bytes(), CONTEUDO)

    def test_conexao_cai_no_meio(self):
        self.assertEqual(self.baixar("/cai"), "BAIXADO")
        self.assertEqual(ServidorDeTeste.quedas, 1)
        self.assertEqual(self.destino.read_bytes(), CONTEUDO)

    def test_recusa_o_que_nao_e_o_arquivo(self):
        for caminho, esperado in (("/html", None), ("/html-disfarcado", None), ("/sumiu", None),
                                  ("/ok", 999)):
            with self.subTest(caminho), self.assertRaises(app.ErroDownload):
                self.baixar(caminho, esperado)
            self.assertFalse(self.destino.exists())

    @unittest.skipUnless(REDE, "defina TESTES_REDE=1")
    def test_download_real_da_apple(self):
        item = next(i for i in itens_do_catalogo() if i["id"] == "10.0-fw-scsi-card-updater")
        fila = queue.Queue()
        app.Trabalhador([item], self.pasta, fila, app.Controle()).run()
        resumo = [m for m in list(fila.queue) if m[0] == "fim"][0][1]
        self.assertEqual((resumo["baixados"], resumo["falhas"]), (1, 0), list(fila.queue))
        self.assertTrue(app.arquivo_ja_existe(self.pasta, item))
        self.assertIn(item["caminho_relativo"],
                      (self.pasta / app.NOME_CHECKSUMS).read_text(encoding="utf-8"))


class TestReaproveitar(PastaTemporaria):
    """Arquivos já baixados que mudaram de pasta ou de nome não são baixados de novo."""

    DADOS = b"instalador" * 5000

    def item(self, rel, dados=DADOS, **extra):
        it = {"id": rel, "os_nome": "10.3", "categoria": "Sistema", "decisao": "INSTALAR",
              "nome_oficial": rel, "caminho_relativo": rel,
              "arquivo_destino": rel.split("/")[-1], "tamanho_bytes": len(dados),
              "url_download": "http://127.0.0.1:9/nao-deve-ser-usado", "_baixavel": True,
              "_fonte": app.TIPO_APPLE}
        it.update(extra)
        return it

    def gravar(self, rel, dados=DADOS):
        p = self.pasta.joinpath(*rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(dados)
        return p

    def test_mesmo_nome_em_outra_pasta(self):
        antigo = self.gravar("pasta_velha/Combo.dmg")
        it = self.item("04_10.3_Panther/01_Sistema/Combo.dmg")
        self.assertEqual(app.reaproveitar_arquivos(self.pasta, [it]), 1)
        self.assertFalse(antigo.exists())
        self.assertTrue(app.arquivo_ja_existe(self.pasta, it))

    def test_outro_nome_so_com_hash_conferido(self):
        antigo = self.gravar("renomeado.dmg")
        sha1 = app.hashes_arquivo(antigo)[1]
        sem_hash = self.item("a/SecUpd.dmg")
        self.assertEqual(app.reaproveitar_arquivos(self.pasta, [sem_hash]), 0)
        self.assertTrue(antigo.exists())
        relatorio = app.Relatorio(self.pasta)
        com_hash = self.item("a/SecUpd.dmg", sha1=sha1)
        self.assertEqual(app.reaproveitar_arquivos(self.pasta, [com_hash], relatorio), 1)
        self.assertTrue(app.arquivo_ja_existe(self.pasta, com_hash))
        self.assertEqual(relatorio.cache["a/SecUpd.dmg"]["sha1"], sha1)

    def test_nao_pega_o_arquivo_errado(self):
        self.gravar("outro/Combo.dmg", self.DADOS + b"x")      # mesmo nome, outro tamanho
        self.gravar("outro/Combo.dmg.part")                    # download pela metade
        self.gravar("outro/Combo.dmg.hash_divergente")         # separado por hash errado
        it = self.item("certo/Combo.dmg")
        self.assertEqual(app.reaproveitar_arquivos(self.pasta, [it]), 0)
        self.assertFalse(app.destino_do_item(self.pasta, it).exists())

    def test_nao_tira_arquivo_do_lugar_certo_de_outro_item(self):
        dono = self.gravar("x/Dono.dmg")
        dono_it = self.item("x/Dono.dmg")
        copia_it = self.item("y/Copia.dmg", sha1=app.hashes_arquivo(dono)[1])
        self.assertEqual(app.reaproveitar_arquivos(self.pasta, [dono_it, copia_it]), 0)
        self.assertTrue(dono.exists())

    def test_nao_mexe_se_o_destino_ja_existe(self):
        antigo = self.gravar("velho/Combo.dmg")
        self.gravar("novo/Combo.dmg", b"incompleto")
        self.assertEqual(app.reaproveitar_arquivos(self.pasta, [self.item("novo/Combo.dmg")]), 0)
        self.assertTrue(antigo.exists())

    def test_download_pula_o_reaproveitado(self):
        self.gravar("pasta_velha/Combo.dmg")
        it = self.item("novo/Combo.dmg")
        fila = queue.Queue()
        app.Trabalhador([it], self.pasta, fila, app.Controle()).run()
        msgs = list(fila.queue)
        resumo = [m for m in msgs if m[0] == "fim"][0][1]
        self.assertEqual((resumo["existentes"], resumo["baixados"], resumo["falhas"]), (1, 0, 0),
                         msgs)
        self.assertTrue(any("Reaproveitado" in m[1] for m in msgs if m[0] == "log"))


class PastaComArquivos(PastaTemporaria):
    """Pasta com 2 arquivos completos do catálogo e vários que não podem ser entregues."""

    def setUp(self):
        super().setUp()
        self.base = self.pasta / "base"
        todos = {i["id"]: i for i in itens_do_catalogo() if i["_fonte"]}
        self.combo = todos["10.0-sys-combo-10.0.4"]
        self.multi = next(i for i in todos.values()
                          if i["os_codigo"] == "10.1" and i["compat_max"] == "10.2")
        self.incompleto = next(i for i in todos.values() if i["os_codigo"] == "10.5")
        self.itens = [self.combo, self.multi, self.incompleto]
        for it in self.itens:
            it["tamanho_bytes"] = len(CONTEUDO)
            p = app.destino_do_item(self.base, it)
            p.parent.mkdir(parents=True)
            p.write_bytes(CONTEUDO[:10] if it is self.incompleto else CONTEUDO)
        p = app.destino_do_item(self.base, self.combo)
        p.with_name(p.name + ".part").write_bytes(b"x")
        (self.base / "segredo.txt").write_text("s")
        (self.pasta / "fora.txt").write_text("s")


class TestCompartilhar(PastaComArquivos):
    def setUp(self):
        super().setUp()
        self.registro = []
        self.srv = app.ServidorLocal(self.base, self.itens, self.registro.append,
                                     endereco="127.0.0.1")
        self.srv.iniciar()
        self.addCleanup(lambda: self.srv.parando.is_set() or self.srv.parar())
        self.url_combo = "/" + quote(self.combo["caminho_relativo"])

    def pedir(self, caminho, metodo="GET", **cabecalhos):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.porta, timeout=20)
        self.addCleanup(c.close)
        c.request(metodo, caminho, headers={k.replace("_", "-"): v for k, v in cabecalhos.items()})
        r = c.getresponse()
        return r, r.read()

    def test_paginas_simples_para_navegador_antigo(self):
        r, d = self.pedir("/")
        self.assertEqual(r.status, 200)
        for v, existe in (("10.0", True), ("10.1", True), ("10.2", True), ("10.5", False)):
            self.assertEqual(f'href="/{v}"'.encode() in d, existe, v)
        for v in ("", "10.0", "10.2"):
            d = self.pedir("/" + v)[1]
            self.assertTrue(d.isascii())
            for proibido in (b"<script", b"<style", b"https:"):
                self.assertNotIn(proibido, d.lower())
        self.assertIn(quote(self.multi["caminho_relativo"]).encode(), d)  # vale para 10.1 e 10.2

    def test_download_e_retomada(self):
        r, d = self.pedir(self.url_combo)
        self.assertEqual((r.status, d), (200, CONTEUDO))
        etag = r.headers["ETag"]
        r, d = self.pedir(self.url_combo, Range="bytes=1000-")
        self.assertEqual((r.status, d), (206, CONTEUDO[1000:]))
        self.assertEqual(self.pedir(self.url_combo, Range="bytes=5-9", If_Range=etag)[1],
                         CONTEUDO[5:10])
        self.assertEqual(self.pedir(self.url_combo, Range="bytes=5-9", If_Range='"velho"')[1],
                         CONTEUDO)
        self.assertEqual(self.pedir(self.url_combo, Range="bytes=99999999-")[0].status, 416)
        self.assertEqual(self.pedir(self.url_combo, "HEAD")[1], b"")

    def test_so_entrega_o_que_deve(self):
        for caminho in ("/segredo.txt", "/../fora.txt", "/%2e%2e/fora.txt", "/..%5cfora.txt",
                        "//etc/passwd", "/%00", "//[", self.url_combo + ".part",
                        "/" + quote(self.incompleto["caminho_relativo"])):
            with self.subTest(caminho):
                self.assertEqual(self.pedir(caminho)[0].status, 404)

    def test_so_rede_local(self):
        for ip, aceito in (("192.168.1.5", True), ("10.0.0.2", True), ("169.254.3.4", True),
                           ("8.8.8.8", False), ("200.1.2.3", False)):
            self.assertEqual(self.srv.verify_request(None, (ip, 1)), aceito, ip)

    def test_porta_ocupada_e_encerramento(self):
        outro = app.ServidorLocal(self.base, self.itens, endereco="127.0.0.1")
        outro.server_close()
        self.assertNotEqual(outro.porta, self.srv.porta)
        self.srv.parar()
        with self.assertRaises(OSError):
            socket.create_connection(("127.0.0.1", self.srv.porta), timeout=5).close()


class TestJanela(PastaComArquivos):
    def setUp(self):
        super().setUp()
        try:
            import tkinter as tk
            from tkinter import filedialog, font, messagebox, ttk
            from tkinter.scrolledtext import ScrolledText
            self.root = tk.Tk()
        except Exception as e:  # sem tkinter ou sem tela
            if EXIGIR_GUI:
                raise
            self.skipTest(f"sem interface gráfica: {e}")
        self.avisos = []
        caixas = mock.Mock()
        caixas.askyesno.return_value = True
        caixas.showinfo.side_effect = lambda *a, **k: self.avisos.append(a)
        caixas.showerror.side_effect = lambda *a, **k: self.avisos.append(a)
        cat = app.localizar_catalogo()
        self.app = app.App(self.root, tk, ttk, filedialog, caixas, font, ScrolledText, queue,
                           cat, {}, itens_do_catalogo(), self.pasta / "vazia")
        self.app.itens = self.itens

    def atualizar(self, seg=0.5):
        fim = time.monotonic() + seg
        while time.monotonic() < fim:
            self.root.update()
            time.sleep(0.02)

    def test_ilife_comeca_desmarcado(self):
        def marcados():
            return {c for c, v in self.app.var_categorias.items() if v.get()}
        self.assertEqual(marcados(), set(app.CATEGORIAS_PADRAO))
        self.app.aplicar_perfil("tudo")
        self.assertEqual(marcados(), set(app.TODAS_CATEGORIAS))
        self.app.aplicar_perfil("rota")
        self.assertEqual(marcados(), set(app.CATEGORIAS_PADRAO))

    def test_compartilhar_pela_janela(self):
        self.atualizar()
        self.app.alternar_compartilhamento()
        self.assertIsNone(self.app.servidor)  # pasta vazia: só avisa
        self.assertEqual(len(self.avisos), 1)

        self.app.var_destino.set(str(self.base))
        self.app.alternar_compartilhamento()
        self.atualizar()
        self.assertTrue(self.app.lbl_compartilhar.winfo_ismapped())
        porta = self.app.servidor.porta
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/", timeout=20) as r:
            self.assertEqual(r.status, 200)
        self.atualizar()
        self.assertIn("127.0.0.1", self.app.txt_log.get("1.0", "end"))

        servidor = self.app.servidor
        self.app.ao_fechar()  # fechar a janela também desliga o servidor
        self.assertTrue(servidor.parando.is_set())
        self.assertEqual(len(self.avisos), 1)


if __name__ == "__main__":
    unittest.main()
