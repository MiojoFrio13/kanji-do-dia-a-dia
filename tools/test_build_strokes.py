import json, os, random, re, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_strokes as bs

def svg(hexcode, n, extra=""):
    paths = "".join(f'<path id="kvg:{hexcode}-s{i}" d="M{i},{i}"/>' for i in range(1, n + 1))
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:kvg="http://kanjivg.tagaini.net" viewBox="0 0 109 109">'
            f'<g id="kvg:StrokePaths_{hexcode}"><g id="kvg:{hexcode}">{extra}{paths}</g></g></svg>')

class ParseTests(unittest.TestCase):
    def test_parse_strokes_ordem(self):
        s = svg("065e5", 3, extra='<path d="M9,9"/>')
        self.assertEqual(bs.parse_strokes(s), ["M1,1", "M2,2", "M3,3"])

class RoundTests(unittest.TestCase):
    def test_arredonda_coordenadas_a_uma_casa(self):
        self.assertEqual(bs.round_path("M10.123,20.456c-1.2345,0.04"), "M10.1,20.5c-1.2,0")

NUMS = re.compile(r"-?(?:\d+\.?\d*|\.\d+)")
ARIDADE = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "z": 0}


class RoundSinalTests(unittest.TestCase):
    def test_negativo_que_vira_zero_mantem_o_sinal_separador(self):
        self.assertEqual(bs.round_path("c3.6-0.02,5"), "c3.6-0,5")

    def test_preserva_a_quantidade_de_numeros(self):
        rnd = random.Random(7)
        for _ in range(300):
            nums = [rnd.choice([-1, 1]) * rnd.choice([0.01, 0.04, 0.5, 3.6, 12.34]) for _ in range(12)]
            d = "c" + "".join(("%s" % n) if n < 0 or i == 0 else "," + ("%s" % n) for i, n in enumerate(nums))
            self.assertEqual(len(NUMS.findall(bs.round_path(d))), len(NUMS.findall(d)), d)

    def test_strokes_json_entregue_tem_argumentos_validos(self):
        dados = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "strokes.json"), encoding="utf-8"))
        ruins = []
        for k, paths in dados.items():
            for d in paths:
                for cmd, args in re.findall(r"([MmLlHhVvCcSsQqTtZz])([^A-Za-z]*)", d):
                    n, a = len(NUMS.findall(args)), ARIDADE[cmd.lower()]
                    if (a == 0 and n) or (a and n % a):
                        ruins.append(k)
        self.assertEqual(sorted(set(ruins)), [])


class BuildTests(unittest.TestCase):
    def test_nome_do_arquivo(self):
        self.assertEqual(bs.svg_name("日"), "065e5.svg")

    def test_build_marca_faltando_e_divergentes(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "kanji"))
            open(os.path.join(d, "kanji", "065e5.svg"), "w").write(svg("065e5", 4))
            open(os.path.join(d, "kanji", "05c71.svg"), "w").write(svg("05c71", 2))
            kanji = [{"k": "日", "tr": 4}, {"k": "山", "tr": 3}, {"k": "X", "tr": 1}]
            strokes, rel = bs.build(kanji, d)
        self.assertEqual(sorted(strokes), ["山", "日"])
        self.assertEqual(rel["faltando"], ["X"])
        self.assertEqual(rel["divergentes"], [("山", 3, 2)])
        self.assertEqual(strokes["日"][0], "M1,1")

if __name__ == "__main__":
    unittest.main()
