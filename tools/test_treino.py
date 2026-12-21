"""Escrever continua de onde parou, Pular, e treino de um kanji só a partir da lista do tema."""
import pytest
from test_escrita import abre, botao, traco


@pytest.fixture()
def pg(browser, base_url):
    p = abre(browser, base_url, w=360, h=740)
    p.evaluate("loadStrokes()&&0")
    yield p
    assert p.errors == []
    p.context.close()


def fila(p, tema="cores"):
    p.evaluate("t=>openWrite(t)", tema)
    return p.evaluate("queue.map(c=>c.k)")


def faz(p, n, fim):
    ks = []
    for _ in range(n):
        ks.append(p.evaluate("cur.k"))
        botao(p, "Ver resposta").click()
        botao(p, fim).click()
    return ks


def test_com_pontilhado_continua_de_onde_parou(pg):
    q = fila(pg)
    botao(pg, "Pontilhado").click()
    feitos = faz(pg, 5, "Próximo")
    assert feitos == q[:5]
    pg.reload()
    pg.wait_for_function("DATA.length>2000")
    assert fila(pg)[0] == q[5] and not set(feitos) & set(fila(pg)[:15])


def test_sair_depois_de_ver_a_resposta_ja_conta_como_treinado(pg):
    q = fila(pg)
    botao(pg, "Ver resposta").click()
    pg.locator("#back").click()
    assert fila(pg)[0] == q[1]


def test_acertar_na_leitura_nao_tira_da_escrita(pg):
    k = fila(pg)[0]
    pg.evaluate("k=>{S[k]={box:3,due:day(8),err:0};save();home()}", k)
    assert fila(pg)[0] == k


def test_no_dia_seguinte_voltam_ate_5_treinados_e_o_resto_e_novo(pg):
    q = fila(pg)
    botao(pg, "Pontilhado").click()
    faz(pg, 8, "Próximo")
    pg.evaluate("Object.values(E).forEach(e=>e.d=day(-1))")
    q2 = fila(pg)
    assert q2[:5] == q[:5] and q2[5] == q[8]


def test_pular_vai_para_o_proximo_e_nao_volta_no_comeco(pg):
    q = fila(pg)
    botao(pg, "Pular").click()
    assert pg.evaluate("cur.k") == q[1]
    assert pg.evaluate("[okc,noc]") == [0, 0] and pg.evaluate("k=>S[k]===undefined", q[0])
    assert fila(pg)[0] == q[1]


def test_tema_todo_treinado_ainda_tem_sessao(pg):
    pg.evaluate("DATA.filter(c=>c.th==='cores').forEach((c,i)=>E[c.k]={n:1,s:'ok',d:day(),u:i+1})")
    assert len(fila(pg)) == 20


def test_tocar_no_kanji_abre_ficha_e_treina_so_ele(pg):
    pg.evaluate("openTheme('cores')")
    pg.locator(".tile", has_text="緑").click()
    assert "verde" in pg.inner_text(".mbox") and "みどり" in pg.inner_text(".mbox")
    botao(pg, "Treinar a escrita").click()
    assert pg.evaluate("[MODE,cur.k,guiaOn()]") == ["solo", "緑", True]
    for _ in range(3):
        traco(pg)
        botao(pg, "Ver resposta").click()
        botao(pg, "Repetir").click()
    assert pg.evaluate("[cur.k,E['緑'].n]") == ["緑", 3]
    assert pg.evaluate("S['緑']===undefined") and pg.evaluate("localStorage.getItem('kanji-guia')") is None
    pg.locator("#back").click()
    assert pg.evaluate("[MODE,DECK]") == ["theme", "cores"]


def test_treino_solo_anda_para_o_vizinho_e_alterna_pontilhado(pg):
    pg.evaluate("openTheme('cores');treinaSo('白')")
    viz = pg.evaluate("(()=>{const L=DATA.filter(c=>c.th==='cores').map(c=>c.k);return L[L.indexOf('白')+1]})()")
    botao(pg, "Pontilhado").click()
    assert pg.evaluate("guiaOn()") is False
    botao(pg, "Ver resposta").click()
    botao(pg, "Agora com pontilhado").click()
    assert pg.evaluate("[cur.k,guiaOn()]") == ["白", True]
    botao(pg, viz + " ›").click()
    assert pg.evaluate("cur.k") == viz
    assert pg.evaluate("$('main').scrollHeight<=$('main').clientHeight+1")


def test_backup_leva_a_escrita_e_o_antigo_ainda_restaura(pg):
    fila(pg)
    botao(pg, "Ver resposta").click()
    txt = pg.evaluate("exportText()")
    pg.evaluate("E={};saveE();home()")
    for t, n in ((txt, 1), ('{"v":1,"S":{},"ST":{}}', 0)):
        pg.evaluate("openRestore()")
        pg.fill("#rs", t)
        pg.get_by_role("button", name="Restaurar", exact=True).last.click()
        assert pg.evaluate("Object.keys(E).length") == n
        pg.evaluate("closeModal()")


def test_pagina_do_tema_mostra_quanto_ja_foi_escrito(pg):
    fila(pg)
    botao(pg, "Pontilhado").click()
    faz(pg, 2, "Próximo")
    pg.evaluate("openTheme('cores')")
    assert "2 de 31" in botao(pg, "Escrever este tema").inner_text()
    assert pg.locator(".tile .wd").count() == 2


def tinta(p):
    return p.evaluate("""()=>{const c=$('wcv'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;
      for(let i=0;i<d.length;i+=4)if(d[i+3]>200&&d[i]<50&&d[i+1]<60&&d[i+2]<90)n++;return n}""")


def test_escolhe_traco_fino_e_fica_guardado(pg):
    fila(pg)
    traco(pg)
    grosso = tinta(pg)
    botao(pg, "Fino").click()
    assert 0 < tinta(pg) < grosso * 0.65
    assert pg.evaluate("W.tr.length") == 1
    assert botao(pg, "Fino").get_attribute("aria-pressed") == "true"
    pg.reload()
    pg.wait_for_function("DATA.length>2000")
    fila(pg)
    assert botao(pg, "Fino").get_attribute("aria-pressed") == "true"
    botao(pg, "Grosso").click()
    traco(pg)
    assert abs(tinta(pg) - grosso) < grosso * 0.05


def test_treino_livre_cabe_na_tela_com_todos_os_botoes(pg):
    pg.evaluate("openTheme('cores');treinaSo('緑')")
    assert pg.evaluate("$('main').scrollHeight<=$('main').clientHeight+1")
    assert botao(pg, "Fino").bounding_box()["height"] >= 40
