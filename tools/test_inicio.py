"""Testes da tela inicial (seções de grupos)."""
from test_escrita import abre


def test_todo_kanji_aparece_em_um_grupo_da_tela_inicial(browser, base_url):
    pg = abre(browser, base_url)
    assert pg.evaluate("DATA.filter(c=>!TH[c.th]).length") == 0
    ids = pg.evaluate("SECOES.flatMap(s=>s[1])")
    assert sorted(ids) == sorted(pg.evaluate("Object.keys(TH)")) and len(ids) == len(set(ids))
    assert pg.locator(".deck").count() == len(ids)
    assert pg.locator(".sec").count() == pg.evaluate("SECOES.length")


def test_grupo_novo_abre(browser, base_url):
    pg = abre(browser, base_url, w=360, h=740)
    pg.get_by_role("button", name="Cores e luz").click()
    assert "Cores e luz" in pg.locator("#h1").inner_text()
    assert pg.evaluate("document.documentElement.scrollWidth") <= 360
    assert not pg.errors
