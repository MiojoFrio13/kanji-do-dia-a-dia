"""Testes da página (Playwright + Chrome, viewport de celular com toque).
Rodar: python -m pytest tools/test_escrita.py -v
Precisa: pip install playwright pytest  (e um Chrome; defina CHROME=caminho se não for /usr/bin/google-chrome)
"""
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


def abre(browser, base_url, w=390, h=780):
    ctx = browser.new_context(viewport={"width": w, "height": h}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg = ctx.new_page()
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.goto(base_url)
    pg.wait_for_function("DATA.length>2000")
    return pg


@pytest.fixture()
def page(browser, base_url):
    pg = abre(browser, base_url)
    yield pg
    assert pg.errors == []
    pg.context.close()


def test_romaji(page):
    got = page.evaluate("['にほん','がっこう','すいじゅん','にほんじん','きょう'].map(romaji)")
    assert got == ["nihon", "gakkou", "suijun", "nihonjin", "kyou"]


def test_desafio(page):
    assert page.evaluate("desafio(DATA.find(c=>c.k==='日'),0).titulo") == "dia; sol"
    assert page.evaluate("desafio(DATA.find(c=>c.k==='日'),1).titulo") == "□本 (nihon)"
    assert page.evaluate("desafio(DATA.find(c=>c.k==='人'),1).titulo") == "日本□ (nihonjin)"


def test_checa_tracos(page):
    assert page.evaluate("checaTracos(4,4).ok") is True
    r = page.evaluate("checaTracos(5,4)")
    assert r["ok"] is False and "5" in r["msg"] and "4" in r["msg"]
