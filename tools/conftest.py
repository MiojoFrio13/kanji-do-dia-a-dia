"""Servidor local e navegador usados pelos testes de tela."""
import functools, http.server, os, threading
import pytest
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(scope="session")
def base_url():
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d/index.html" % srv.server_address[1]
    srv.shutdown()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        exe = os.environ.get("CHROME", "/usr/bin/google-chrome")
        kw = {"executable_path": exe, "args": ["--no-sandbox"]} if os.path.exists(exe) else {}
        b = p.chromium.launch(**kw)
        yield b
        b.close()
