"""Testes da central de disparos (sem acesso à internet). Rode: python3 -m unittest discover disparos/testes"""
import json, os, pathlib, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import conformidade  # noqa: E402
import disparar  # noqa: E402


class TestConformidade(unittest.TestCase):
    def test_bloqueia(self):
        for t in ["Primeira consulta grátis", "Resultado garantido", "Somos o melhor escritório",
                  "Honorários a partir de R$ 500", "Contrate agora", "Nosso cliente recuperou",
                  "Sou especialista em holding", "Conheça também a Lastro"]:
            self.assertTrue(conformidade.verificar(t), t)

    def test_permite(self):
        t = "O mesmo preço pode representar custos diferentes. A CBS passa a valer em 2027."
        self.assertEqual(conformidade.verificar(t), [])


class TestFormatos(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.arq = pathlib.Path(self.dir.name) / "2030-01-01-teste.md"
        self.arq.write_text("---\ntitulo: Título (teste)\ndata: 2030-01-01\nhora: 09:00\ncanais: email, linkedin\n"
                            "link: https://exemplo.com/a\n---\n\nTexto (com **negrito**) e [link](https://exemplo.com).\n\n- item um\n- item dois\n",
                            encoding="utf-8")

    def tearDown(self):
        self.dir.cleanup()

    def test_item(self):
        i = disparar.Item(self.arq)
        self.assertEqual(i.canais, ["email", "linkedin"])
        self.assertEqual(i.quando.hour, 9)
        i.marcar("email", "2030-01-01T09:00-03:00")
        i.salvar()
        self.assertTrue(disparar.Item(self.arq).enviado("email"))

    def test_email_e_linkedin(self):
        i = disparar.Item(self.arq)
        h = disparar.email_html(i)
        self.assertIn("<strong>negrito</strong>", h)
        self.assertIn("{{ unsubscribe }}", h)
        self.assertIn("<li", h)
        li = disparar.texto_linkedin(i)
        self.assertIn("\\(", li)  # parênteses escapados
        self.assertNotIn("**", li)

    def test_telefone(self):
        self.assertEqual(disparar.telefone_e164("(11) 98765-4321"), "5511987654321")
        self.assertEqual(disparar.telefone_e164("123"), "")


class Servidor(BaseHTTPRequestHandler):
    chamadas = []

    def log_message(self, *a):
        pass

    def _resp(self, corpo, cab=None):
        self.send_response(200 if "erro" not in corpo else 400)
        self.send_header("Content-Type", "application/json")
        for k, v in (cab or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(json.dumps(corpo).encode())

    def do_GET(self):
        Servidor.chamadas.append(("GET", self.path, None))
        self._resp({"newsletter": [{"email": "ana@ex.com", "nome": "Ana Lima"}],
                    "whatsapp": [{"telefone": "(11) 98765-4321", "nome": "Ana Lima"}]})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        corpo = json.loads(self.rfile.read(n) or b"null")
        Servidor.chamadas.append(("POST", self.path, corpo))
        if self.path.endswith("/emailCampaigns"):
            return self._resp({"id": 42})
        if self.path.endswith("/rest/posts"):
            return self._resp({}, {"x-restli-id": "urn:li:share:1"})
        self._resp({"ok": True})


class TestEnvio(unittest.TestCase):
    """Envia para um servidor local que imita Brevo, LinkedIn, Meta e a planilha."""

    def test_fluxo_completo(self):
        srv = HTTPServer(("127.0.0.1", 0), Servidor)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_port}"
        reais = disparar.requisicao

        def desviar(metodo, url, *a, **k):
            for externo in ("https://api.brevo.com", "https://api.linkedin.com", "https://graph.facebook.com"):
                url = url.replace(externo, base)
            return reais(metodo, url, *a, **k)

        with tempfile.TemporaryDirectory() as d:
            fila = pathlib.Path(d)
            (fila / "2020-01-01-x.md").write_text(
                "---\ntitulo: Teste\ndata: 2020-01-01\ncanais: email, linkedin, whatsapp\n---\n\nTexto.\n", encoding="utf-8")
            vars_ = {"CONTATOS_URL": f"{base}/planilha", "CONTATOS_TOKEN": "t", "BREVO_API_KEY": "k", "BREVO_LIST_ID": "3",
                     "EMAIL_REMETENTE": "f@ex.com", "LINKEDIN_TOKEN": "t", "LINKEDIN_AUTOR": "urn:li:person:x",
                     "WHATSAPP_TOKEN": "t", "WHATSAPP_NUMERO_ID": "1"}
            with mock.patch.dict(os.environ, vars_), mock.patch.object(disparar, "FILA", fila), \
                    mock.patch.object(disparar, "requisicao", desviar), \
                    mock.patch.object(sys, "argv", ["disparar.py", "--item", "2020-01-01-x", "--agora"]):
                self.assertEqual(disparar.main(), 0)
            item = disparar.Item(fila / "2020-01-01-x.md")
            for canal in ("email", "linkedin", "whatsapp"):
                self.assertTrue(item.enviado(canal), canal)
        srv.shutdown()
        caminhos = [c[1] for c in Servidor.chamadas]
        self.assertIn("/v3/emailCampaigns/42/sendNow", caminhos)
        wpp = [c for c in Servidor.chamadas if c[1].endswith("/messages")][0][2]
        self.assertEqual(wpp["to"], "5511987654321")
        self.assertEqual(wpp["template"]["components"][0]["parameters"][0]["text"], "Ana")


if __name__ == "__main__":
    unittest.main()
