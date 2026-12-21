"""Falas do Tori: tempo na tela, fonte e lembretes das 9h, 15h e 19h30."""
import os
import pytest
from test_escrita import abre
from conftest import ROOT


@pytest.fixture()
def pg(browser, base_url):
    p = abre(browser, base_url, w=360, h=740)
    yield p
    assert p.errors == []
    p.context.close()


def test_popup_fica_pelo_menos_5s_e_mais_se_a_frase_for_longa(pg):
    assert pg.evaluate("tempoToast('Oi')") == 5000
    assert 6000 <= pg.evaluate("tempoToast('x'.repeat(110))") <= 8500


def test_tocar_fecha_na_hora(pg):
    pg.evaluate("toast('oi','Teste')")
    pg.wait_for_selector("#toast.on")
    pg.locator("#toast").click()
    assert pg.locator("#toast.on").count() == 0


def test_popup_continua_visivel_depois_de_4_segundos(pg):
    pg.evaluate("toast('oi','Teste')")
    pg.wait_for_timeout(4200)
    assert pg.locator("#toast.on").count() == 1


def test_fonte_nunito_carrega_com_acentos_e_macron(pg):
    assert pg.evaluate("document.fonts.load('700 16px Nunito','Jōyō ação').then(f=>f.length)") == 2
    assert "Nunito" in pg.evaluate("getComputedStyle(document.querySelector('.top3 button')).fontFamily")


def test_tres_lembretes_por_dia_nos_horarios(pg):
    r = pg.evaluate("lembretes(new Date(2026,11,21,8,0),false).map(x=>[x.id,x.schedule.at.getDate(),x.schedule.at.getHours(),x.schedule.at.getMinutes(),x.body])")
    assert len(r) == 42 and len({x[0] for x in r}) == 42
    assert [x[2:4] for x in r[:3]] == [[9, 0], [15, 0], [19, 30]]
    assert all("Hiromi" in x[4] or len(x[4]) > 15 for x in r)
    noite = [x[4] for x in r[2::3]]
    assert all(a != b for a, b in zip(noite, noite[1:]))


def test_pula_horario_passado_e_o_resto_do_dia_se_ja_estudou(pg):
    q = "(f)=>lembretes(new Date(2026,11,21,10,0),f).filter(x=>x.schedule.at.getDate()===21).map(x=>x.schedule.at.getHours())"
    assert pg.evaluate(q, False) == [15, 19]
    assert pg.evaluate(q, True) == []


def test_frases_condicionais(pg):
    assert pg.evaluate("falaErro({err:0},.1)!==undefined&&F.deNovo.includes(falaErro({err:2},.1))")
    assert pg.evaluate("F.primeira.includes(falaAcerto(undefined,.1))")
    assert not pg.evaluate("F.primeira.includes(falaAcerto({box:1},.1))")


def test_nenhuma_frase_com_buraco(pg):
    t = pg.evaluate("""()=>{const o=[...F.ok,...F.no,...F.deNovo,...F.primeira,...F.goal,...F.streak(1),...F.streak(5),...Object.values(NOTIF).flat().map(f=>f(NOME))];
      const R0=R;for(let i=0;i<300;i++){ST.last=day(-(i%9));ST.streak=5;ST.tn=0;o.push(greet()[1])}return o}""")
    assert not [x for x in t if "undefined" in x or "NaN" in x or "${" in x]


def test_apk_leva_a_fonte():
    assert "fonts" in open(os.path.join(ROOT, "apk", "montar.bat"), encoding="utf-8").read()
    assert os.path.exists(os.path.join(ROOT, "fonts", "OFL.txt"))
