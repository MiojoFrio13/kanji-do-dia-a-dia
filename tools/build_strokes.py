"""Gera strokes.json (traços na ordem) a partir do KanjiVG e do kanji.json.

Uso: python tools/build_strokes.py --src <pasta do KanjiVG com kanji/*.svg>
Traços: KanjiVG (c) Ulrich Apel, CC BY-SA 3.0.
"""
import argparse, json, os, re
import xml.etree.ElementTree as ET

SVG = "{http://www.w3.org/2000/svg}"
STROKE_ID = re.compile(r"^kvg:[0-9a-f]+-s\d+$")


def svg_name(k):
    return "%05x.svg" % ord(k)


def parse_strokes(svg_text):
    root = ET.fromstring(svg_text)
    return [p.get("d") for p in root.iter(SVG + "path")
            if STROKE_ID.match(p.get("id", ""))]


NUM = re.compile(r"-?\d+\.\d+")


def round_path(d, nd=1):
    """Arredonda os decimais do path para economizar espaço (0,1 em 109 não aparece)."""
    def r(m):
        v = round(float(m.group()), nd)
        t = ("%.*f" % (nd, v)).rstrip("0").rstrip(".")
        if t in ("-0", ""):
            # mantém o "-" se o original era negativo: ele separa este número do anterior
            return "-0" if m.group().startswith("-") else "0"
        return t
    return NUM.sub(r, d)


def build(kanji, src_dir):
    strokes, faltando, divergentes = {}, [], []
    for c in kanji:
        path = os.path.join(src_dir, "kanji", svg_name(c["k"]))
        if not os.path.isfile(path):
            faltando.append(c["k"])
            continue
        paths = [round_path(d) for d in parse_strokes(open(path, encoding="utf-8").read())]
        if not paths:
            faltando.append(c["k"])
            continue
        strokes[c["k"]] = paths
        if len(paths) != c["tr"]:
            divergentes.append((c["k"], c["tr"], len(paths)))
    return strokes, {"faltando": faltando, "divergentes": divergentes}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    a = ap.parse_args()
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    kanji = json.load(open(os.path.join(root, "kanji.json"), encoding="utf-8"))
    strokes, rel = build(kanji, a.src)
    with open(os.path.join(root, "strokes.json"), "w", encoding="utf-8") as f:
        json.dump(strokes, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(root, "strokes-report.txt"), "w", encoding="utf-8") as f:
        f.write("kanjis: %d\ncompletos: %d\nfaltando: %d\ndivergentes: %d\n\n" % (
            len(kanji), len(strokes), len(rel["faltando"]), len(rel["divergentes"])))
        f.write("FALTANDO: %s\n\n" % " ".join(rel["faltando"]))
        f.write("DIVERGENTES (kanji, tr do kanji.json, traços do KanjiVG):\n")
        for k, tr, n in rel["divergentes"]:
            f.write("%s %d %d\n" % (k, tr, n))
    print("ok:", len(strokes), "faltando:", len(rel["faltando"]), "divergentes:", len(rel["divergentes"]))


if __name__ == "__main__":
    main()
