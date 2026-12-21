import os, sys, tempfile, unittest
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
