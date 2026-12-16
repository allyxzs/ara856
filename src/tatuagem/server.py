import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara856",
                                     "porta": 8560})
                elif self.path == "/api/demo":
                    self._json(200, core.demo())
                elif self.path == "/api/cuidados":
                    self._json(200, core.checklist())
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroTatuagem as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            if self.path != "/api/flash":
                return self._json(404, {"erro": "rota não encontrada"})
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 65536:
                    raise core.ErroTatuagem("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                self._json(200, core.projetar(corpo))
            except (ValueError, core.ErroTatuagem) as e:
                self._json(400, {"erro": str(e)})

        def do_PUT(self):
            self._json(405, {"erro": "método não permitido"})

        do_DELETE = do_PUT
        do_PATCH = do_PUT

    return Handler


def servir(porta=8560):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 856 Tatuagem Design em http://127.0.0.1:{porta} "
          "(Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
