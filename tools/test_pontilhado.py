"""Opção Pontilhado da tela Escrever: o kanji aparece em pontinhos para passar por cima."""
import pytest
from test_escrita import abre, botao, traco


@pytest.fixture()
def pg(browser, base_url):
    p = abre(browser, base_url, w=360, h=740)
    p.evaluate("openWrite('cores')")
    p.wait_for_function("STROKES&&document.getElementById('wcv')")
    yield p
    assert p.errors == []
    p.context.close()


def tinta(p):
    """Quantos pixels do quadro são da cor dos pontinhos."""
    return p.evaluate("""()=>{const c=$('wcv'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;
      for(let i=0;i<d.length;i+=4)if(d[i+3]>200&&Math.abs(d[i]-138)<6&&Math.abs(d[i+1]-150)<6&&Math.abs(d[i+2]-224)<6)n++;return n}""")


def test_comeca_desligado_e_o_botao_mostra_os_pontos(pg):
    assert tinta(pg) == 0
    botao(pg, "Pontilhado").click()
    assert tinta(pg) > 200
    botao(pg, "Pontilhado").click()
    assert tinta(pg) == 0


def test_escolha_fica_guardada_e_vale_no_proximo_kanji(pg):
    botao(pg, "Pontilhado").click()
    traco(pg)
    botao(pg, "Ver resposta").click()
    antes = pg.evaluate("cur.k")
    botao(pg, "Próximo").click()
    assert pg.evaluate("cur.k") != antes and tinta(pg) > 200
    pg.reload()
    pg.wait_for_function("DATA.length>2000")
    pg.evaluate("openWrite('cores')")
    pg.wait_for_function("STROKES&&document.getElementById('wcv')")
    pg.wait_for_timeout(100)
    assert tinta(pg) > 200


def test_treino_nao_conta_acerto_nem_erro(pg):
    botao(pg, "Pontilhado").click()
    k = pg.evaluate("cur.k")
    botao(pg, "Ver resposta").click()
    assert botao(pg, "Acertei").count() == 0 and botao(pg, "Errei").count() == 0
    botao(pg, "Repetir").click()
    botao(pg, "Ver resposta").click()
    botao(pg, "Próximo").click()
    assert pg.evaluate("[okc,noc]") == [0, 0]
    assert pg.evaluate("k=>S[k]===undefined", k)


def test_depois_do_treino_tenta_sem_os_pontos_valendo_nota(pg):
    botao(pg, "Pontilhado").click()
    k = pg.evaluate("cur.k")
    botao(pg, "Ver resposta").click()
    botao(pg, "Agora sem pontilhado").click()
    assert pg.evaluate("cur.k") == k and tinta(pg) == 0 and pg.evaluate("W.tr.length") == 0
    traco(pg)
    botao(pg, "Ver resposta").click()
    botao(pg, "Acertei").click()
    assert pg.evaluate("okc") == 1
    assert tinta(pg) > 200


def test_cabe_na_tela_sem_rolar(pg):
    botao(pg, "Pontilhado").click()
    assert pg.evaluate("$('main').scrollHeight<=$('main').clientHeight+1")
    assert botao(pg, "Pontilhado").bounding_box()["height"] >= 44


def test_no_celular_o_quadro_cresce_com_o_pontilhado(pg):
    lado = lambda: pg.locator("#wdraw").bounding_box()["width"]
    antes = lado()
    botao(pg, "Pontilhado").click()
    assert lado() > antes * 1.8
    c = pg.evaluate("[$('wcv').width/devicePixelRatio,$('wcv').getBoundingClientRect().width]")
    assert abs(c[0] - c[1]) <= 1
    botao(pg, "Ver resposta").click()
    assert abs(lado() - antes) < 2 and pg.locator("#wabox").is_visible()


def test_numeros_dos_tracos_nao_se_encavalam(pg):
    ruins = pg.evaluate("""()=>Object.keys(STROKES).filter(k=>{const L=lugares(STROKES[k]);
      return L.some((a,i)=>L.some((b,j)=>j>i&&Math.abs(a[0]-b[0])<6&&Math.abs(a[1]-b[1])<5))})""")
    assert len(ruins) <= 20, (len(ruins), ruins[:30])
