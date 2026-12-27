"""Times of the film, read from src/timeline.js (the only truth)."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, '..', 'src', 'timeline.js'), encoding='utf8').read()
_s = re.sub(r'//[^\n]*', '', _s)
_b = re.search(r'export const T\s*=\s*\{(.*?)\}\s*;', _s, re.S).group(1)
T = eval('{' + re.sub(r'(\w+)\s*:', r'"\1":', _b) + '}')
SHOTS = [(a, float(b), float(c)) for a, b, c in re.findall(r"\['(\w+)',\s*([\d.]+),\s*([\d.]+)\]", _s)]
SH = {a: (b, c) for a, b, c in SHOTS}
DUR = float(re.search(r'DUR\s*=\s*([\d.]+)', _s).group(1))
