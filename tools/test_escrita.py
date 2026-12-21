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


# ---------- aba Escrever: tela de escrita (toque, como no APK) ----------
TRACO = [(0.3, 0.2), (0.5, 0.5), (0.7, 0.8)]


def traco(page, pts=TRACO):
    page.evaluate("""(pts)=>{const c=document.getElementById('wcv'),b=c.getBoundingClientRect();
      const ev=(t,p)=>c.dispatchEvent(new PointerEvent(t,{pointerId:1,pointerType:'touch',isPrimary:true,bubbles:true,cancelable:true,clientX:b.left+p[0]*b.width,clientY:b.top+p[1]*b.height}));
      ev('pointerdown',pts[0]);pts.slice(1).forEach(p=>ev('pointermove',p));ev('pointerup',pts[pts.length-1])}""", pts)


def botao(page, nome):
    return page.get_by_role("button", name=nome)


def abre_escrita(page, tema="tempo"):
    page.evaluate("openWrite(%r)" % tema)
    page.wait_for_selector("#wcv")


def revela(page):
    botao(page, "Ver resposta").click()
    page.wait_for_function("document.querySelector('#wmsg').textContent.length>0")


def test_fluxo_acerto(page):
    abre_escrita(page)
    assert page.evaluate("cur.k") == "日"
    assert page.inner_text(".wbig") == "dia; sol" or "□" in page.inner_text(".wbig")
    for _ in range(4):
        traco(page)
    assert page.inner_text("#wcnt") == "Traços: 4"
    revela(page)
    page.wait_for_function("document.querySelectorAll('#wans path').length===4", timeout=8000)
    assert "✓" in page.inner_text("#wmsg")
    botao(page, "Acertei").click()
    assert page.evaluate("S['日'].box") == 1


def test_refazer_conta_primeiro_erro(page):
    abre_escrita(page)
    k = page.evaluate("cur.k")
    traco(page)
    revela(page)
    botao(page, "Refazer").click()
    assert page.evaluate("S[%r].err" % k) == 1
    assert page.evaluate("S[%r].due" % k) == page.evaluate("day(1)")
    assert page.evaluate("cur.k") == k
    assert "tentativa 2" in page.inner_text(".wsub")
    assert page.inner_text("#wcnt") == "Traços: 0"
    traco(page)
    revela(page)
    assert botao(page, "Errei").count() == 0 and botao(page, "Acertei").count() == 0
    botao(page, "Próximo").click()
    assert page.evaluate("S[%r].err" % k) == 1
    assert page.evaluate("cur.k") != k


def test_desfazer_e_limpar(page):
    abre_escrita(page)
    for _ in range(3):
        traco(page)
    botao(page, "Desfazer").click()
    assert page.inner_text("#wcnt") == "Traços: 2"
    botao(page, "Limpar").click()
    assert page.inner_text("#wcnt") == "Traços: 0"


def test_pointer_extra_ignorado(page):
    abre_escrita(page)
    page.evaluate("""()=>{const c=document.getElementById('wcv'),b=c.getBoundingClientRect();
      const ev=(t,id,pr,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:id,pointerType:'touch',isPrimary:pr,bubbles:true,cancelable:true,clientX:b.left+x*b.width,clientY:b.top+y*b.height}));
      ev('pointerdown',1,true,.2,.2);ev('pointerdown',2,false,.8,.8);ev('pointermove',2,false,.7,.7);ev('pointerup',2,false,.7,.7);
      ev('pointermove',1,true,.4,.4);ev('pointerup',1,true,.5,.5)}""")
    assert page.inner_text("#wcnt") == "Traços: 1"


def test_sem_strokes_carregando(browser, base_url):
    pg = abre(browser, base_url)
    pg.route("**/strokes.json", lambda r: r.abort())
    abre_escrita(pg)
    traco(pg)
    traco(pg)
    revela(pg)
    assert "Não consegui carregar os traços" in pg.inner_text("#wmsg")
    botao(pg, "Acertei").click()
    assert pg.evaluate("S['日'].box") == 1
    assert pg.errors == []
    pg.context.close()


def test_kanji_sem_traco_no_mapa(page):
    abre_escrita(page)
    page.evaluate("loadStrokes().then(()=>{delete STROKES[cur.k]})")
    page.wait_for_function("STROKES && !STROKES[cur.k]")
    traco(page)
    revela(page)
    assert "Sem animação" in page.inner_text("#wmsg")
    assert page.inner_text("#wtxt") == page.evaluate("cur.k")
    botao(page, "Errei").click()


def test_alvos_de_toque_e_sem_scroll(browser, base_url):
    pg = abre(browser, base_url, 360, 740)
    abre_escrita(pg)
    traco(pg)
    revela(pg)
    for b in pg.query_selector_all(".wr button"):
        if b.is_visible():
            assert b.bounding_box()["height"] >= 44, b.inner_text()
    assert pg.locator("#wdraw").bounding_box()["width"] >= 150
    assert pg.locator("#wabox").bounding_box()["width"] >= 150
    assert pg.evaluate("getComputedStyle(document.getElementById('wcv')).touchAction") == "none"
    pg.context.close()


def test_tablet_paisagem(browser, base_url):
    pg = abre(browser, base_url, 1280, 800)
    abre_escrita(pg)
    traco(pg)
    revela(pg)
    assert pg.evaluate("(m=>m.scrollHeight<=m.clientHeight+1)(document.getElementById('main'))")
    pg.context.close()


def test_resize_mantem_traco(page):
    abre_escrita(page)
    traco(page)
    page.set_viewport_size({"width": 780, "height": 390})
    page.wait_for_timeout(300)
    assert page.evaluate("W.tr.length") == 1
    assert page.evaluate("(c=>Math.abs(c.width-c.getBoundingClientRect().width*devicePixelRatio)<2)(document.getElementById('wcv'))")


def test_voltar_desliga_write(page):
    abre_escrita(page)
    page.evaluate("home()")
    assert page.evaluate("WRITE") is False
    page.evaluate("openDeck(null)")
    page.wait_for_selector("#drag")


def test_traco_chega_ate_o_fim(page):
    abre_escrita(page)
    traco(page, [(0.3, 0.2), (0.3, 0.8)])
    alfa = page.evaluate("""()=>{const c=document.getElementById('wcv'),x=c.getContext('2d');
      return x.getImageData(Math.round(c.width*0.3),Math.round(c.height*0.78),1,1).data[3]}""")
    assert alfa > 0


def test_interrogacao_some_ao_mostrar_resposta(page):
    abre_escrita(page)
    assert page.locator("#wq").is_visible()
    traco(page)
    revela(page)
    assert not page.locator("#wq").is_visible()


# ---------- entradas, créditos e empacotamento ----------
def test_entrada_na_home_e_credito(browser, base_url):
    pg = abre(browser, base_url, 360, 740)
    assert "KanjiVG" in pg.inner_text(".foot")
    b = botao(pg, "Escrever")
    assert b.bounding_box()["height"] >= 44
    b.click()
    pg.wait_for_selector("#wcv")
    assert pg.evaluate("WRITE") is True
    assert pg.errors == []
    pg.context.close()


def test_entrada_no_tema(page):
    page.evaluate("openTheme('tempo')")
    botao(page, "Escrever este tema").click()
    page.wait_for_selector("#wcv")
    assert page.evaluate("DECK") == "tempo" and page.evaluate("cur.th") == "tempo"


def test_empacotamento_e_documentos():
    def ler(*p):
        return open(os.path.join(ROOT, *p), encoding="utf-8").read()
    assert "strokes.json" in ler("apk", "montar.bat")
    assert "strokes.json" in ler("apk", "LEIA-ME.md")
    readme = ler("README.md")
    assert "KanjiVG" in readme and "strokes.json" in readme and "Escrever" in readme


# ---------- achados da revisão final ----------
def test_romaji_katakana_ponto_e_tchi(page):
    got = page.evaluate("['ホンコン','メガネ','かお.る','まっち','エツ'].map(romaji)")
    assert got == ["honkon", "megane", "kaoru", "matchi", "etsu"]


def test_resposta_atrasada_nao_aparece_na_tela_errada(page):
    page.evaluate("STROKES=null;STRP=new Promise(r=>{window.__rs=r});0")
    abre_escrita(page)
    traco(page)
    k = page.evaluate("cur.k")
    botao(page, "Ver resposta").click()
    botao(page, "Acertei").click()
    assert page.evaluate("cur.k") != k
    page.evaluate("fetch('strokes.json').then(r=>r.json()).then(j=>{STROKES=j;window.__rs(j)})")
    page.wait_for_timeout(800)
    assert page.inner_text("#wmsg") == "" and page.locator("#wans path").count() == 0


def test_teclado_no_modo_escrever_nao_quebra(page):
    abre_escrita(page)
    for tecla in ("Space", "Enter", "ArrowRight", "ArrowLeft"):
        page.keyboard.press(tecla)
    assert page.locator("#wcv").is_visible()
