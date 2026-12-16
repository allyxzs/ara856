import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from tatuagem import core  # noqa: E402
from tatuagem.server import fazer_handler  # noqa: E402

BASE = {"motivo": "rosa", "estilo": "tradicional", "tamanho_cm": 12,
        "local": "antebraco", "semente": 13}


class TestNucleo(unittest.TestCase):
    def test_flash_deterministico(self):
        a, b = core.projetar(BASE), core.projetar(dict(BASE))
        self.assertEqual(a["svg"], b["svg"])
        self.assertEqual(a["stencil_svg"], b["stencil_svg"])
        self.assertTrue(a["svg"].startswith("<svg"))

    def test_semente_muda_desenho(self):
        outro = core.projetar({**BASE, "motivo": "lua", "semente": 99})
        base = core.projetar({**BASE, "motivo": "lua"})
        self.assertNotEqual(outro["svg"], base["svg"])

    def test_quatro_estilos_distintos(self):
        svgs = {core.projetar({**BASE, "estilo": e})["svg"]
                for e in core.ESTILOS}
        self.assertEqual(len(svgs), 4)
        fine = core.projetar({**BASE, "estilo": "fineline"})["svg"]
        self.assertNotIn("#b23a2e", fine)  # fineline sem cor chapada
        black = core.projetar({**BASE, "estilo": "blackwork"})["svg"]
        self.assertIn("#171512", black)
        aqua = core.projetar({**BASE, "estilo": "aquarela"})["svg"]
        self.assertIn('opacity="0.3"', aqua)  # manchas translúcidas

    def test_todos_motivos_geram(self):
        for motivo in core.MOTIVOS:
            proj = core.projetar({**BASE, "motivo": motivo})
            self.assertGreater(proj["elementos"], 8, motivo)

    def test_stencil_so_contorno_com_regua(self):
        stencil = core.projetar(BASE)["stencil_svg"]
        self.assertIn("12 cm", stencil)
        self.assertIn("imprimir em 100%", stencil)
        self.assertNotIn("#b23a2e", stencil)
        self.assertIn('fill="none"', stencil)

    def test_estimativa_cresce_com_tamanho_e_sessoes(self):
        pequeno = core.projetar({**BASE, "tamanho_cm": 5})["estimativa"]
        grande = core.projetar({**BASE, "tamanho_cm": 30,
                                 "local": "costas"})["estimativa"]
        self.assertLess(pequeno["tempo_total_min"],
                        grande["tempo_total_min"])
        self.assertEqual(pequeno["sessoes_sugeridas"], 1)
        self.assertGreater(grande["sessoes_sugeridas"], 1)
        self.assertLess(grande["faixa_min"][0], grande["tempo_total_min"])
        self.assertGreater(grande["faixa_min"][1],
                           grande["tempo_total_min"])

    def test_local_afeta_tempo_e_aviso_de_tamanho(self):
        pulso = core.projetar({**BASE, "local": "pulso",
                               "tamanho_cm": 12})
        ante = core.projetar(BASE)
        self.assertGreater(pulso["estimativa"]["tempo_total_min"],
                           ante["estimativa"]["tempo_total_min"])
        self.assertTrue(any("pulso" in a for a in pulso["avisos"]))

    def test_validacao(self):
        for ruim in ({"estilo": "x"}, {"motivo": "x"}, {"local": "x"},
                     {"tamanho_cm": 100}, {"tamanho_cm": 1},
                     {"semente": "abc"}):
            with self.assertRaises(core.ErroTatuagem, msg=str(ruim)):
                core.projetar({**BASE, **ruim})
        with self.assertRaises(core.ErroTatuagem):
            core.projetar("não é objeto")

    def test_checklist_com_ressalva(self):
        c = core.checklist()
        texto = json.dumps(c, ensure_ascii=False).lower()
        for termo in ("profissional habilitado", "higiene", "alergias",
                      "descartáveis", "atendimento de saúde"):
            self.assertIn(termo, texto)
        self.assertTrue(c["antes"] and c["no_dia"] and c["depois"])

    def test_demo_e_grafico_deterministicos(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        d = core.demo()
        self.assertEqual(len(d["galeria"]), 4)
        self.assertEqual(d["data_referencia"], "2026-12-15")
        for rotulo in ("Tradicional", "Fineline", "Blackwork", "Aquarela"):
            self.assertIn(rotulo, core.grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0),
                                           fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health_exato(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara856", "porta": 8560})

    def test_demo_e_pagina(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(corpo)["galeria"]), 4)
        status, pagina = self._get("/")
        self.assertEqual(status, 200)
        for termo in ("ESTÚDIO 856", "parede", "moldura", "Ficha do desenho",
                      "stencil"):
            self.assertIn(termo, pagina)
        self.assertNotIn("http://cdn", pagina)
        self.assertNotIn("https://", pagina)

    def test_post_flash_e_erro(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/flash",
            data=json.dumps({**BASE, "estilo": "blackwork"}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            dados = json.loads(r.read())
        self.assertEqual(dados["parametros"]["estilo"], "blackwork")
        self.assertIn("<svg", dados["stencil_svg"])
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/flash",
            data=b'{"estilo": "x"}',
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
