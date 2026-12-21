"""Protege o conteúdo do kanji.json (temas, leituras e exemplos). Rode: python -m pytest tools/test_dados.py"""
import json
import re
from pathlib import Path

DADOS = json.loads((Path(__file__).parent.parent / "kanji.json").read_text(encoding="utf-8"))
POR_K = {x["k"]: x for x in DADOS}
TEMAS = set("numeros tempo pessoas governo trabalho lugares corpo saude educacao natureza comida casa animais comunicacao "
            "movimento maos criar mudanca unir conflito dar perceber pensar vida sentimentos carater espirito "
            "formas medidas cores qualidades logica".split())


def tema(t):
    return {x["k"] for x in DADOS if x["th"] == t}


def test_sao_2136_kanji_unicos_com_tema_valido():
    assert len(DADOS) == len(POR_K) == 2136
    assert {x["th"] for x in DADOS} == TEMAS


def test_numeros_so_tem_numerais_e_contagem():
    assert tema("numeros") == set("一二三四五六七八九十百千万億零壱弐半倍数算番号第桁")


def test_intrusos_conhecidos_sairam_dos_temas():
    for k, t in {"靴": "comida", "鉛": "comida", "本": "corpo", "米": "corpo", "栃": "animais", "怪": "animais",
                 "帽": "corpo", "銭": "comunicacao", "物": "pessoas", "臼": "trabalho", "銀": "lugares"}.items():
        assert POR_K[k]["th"] != t, k


def test_leituras_limpas_e_sem_repeticao():
    for x in DADOS:
        assert x["on"] or x["kun"], x["k"]
        assert all(re.fullmatch(r"[ァ-ヶー]+", o) for o in x["on"]), x
        assert all(re.fullmatch(r"[ぁ-ゖ]+(\.[ぁ-ゖ]+)?", o) for o in x["kun"]), x
        assert len(set(x["on"])) == len(x["on"]) and len(set(x["kun"])) == len(x["kun"]), x


def test_leituras_oficiais_de_amostra():
    assert POR_K["日"]["on"] == ["ニチ", "ジツ"] and POR_K["日"]["kun"] == ["ひ", "か"]
    assert "あ.げる" in POR_K["上"]["kun"] and "シャン" not in POR_K["上"]["on"]
    assert "う.まれる" in POR_K["生"]["kun"]
    assert POR_K["貞"] ["on"] == ["テイ"] and POR_K["貞"]["kun"] == []


def test_exemplo_contem_o_kanji_e_tem_leitura_em_hiragana():
    for x in DADOS:
        w, r, pt = x["ex"]
        assert x["k"] in w, x
        assert re.fullmatch(r"[ぁ-ゖー]+", r), x
        assert pt.strip() and "_" not in pt, x


def test_nenhum_grupo_e_gigante():
    from collections import Counter
    n = Counter(x["th"] for x in DADOS)
    assert max(n.values()) <= 180, n.most_common(3)
    assert min(n.values()) >= 20, n.most_common()[-3:]


def test_amostra_dos_grupos_novos():
    for t, ks in {"cores": "赤青白黒緑", "sentimentos": "喜怒哀愛恐", "movimento": "行来走飛歩", "maos": "持投押打握",
                  "formas": "大小長短丸", "pensar": "思考決想忘", "vida": "寝起浴死", "medidas": "多少量全最"}.items():
        assert set(ks) <= tema(t), (t, set(ks) - tema(t))
