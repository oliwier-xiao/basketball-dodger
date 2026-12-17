import re
src = open("tl.py").read()
i0 = src.index("class Bait:"); i1 = src.index("class Farmer:")
code = src[i0:i1].rstrip() + "\n"
code = code.replace("M.B._threats", "_threats").replace("M.B._flee", "_flee").replace("M.B._walls", "_walls").replace("M.B.dir_index", "dir_index").replace("M.B.HeuristicAgent", "HeuristicAgent").replace("M.C", "C")
code = code.replace("        C, B = C, M.B\n", "").replace("        C, B = M.C, M.B\n", "").replace("        C = C\n", "")
code = re.sub(r"        C, B = .*\n", "", code)
code = re.sub(r"        C = C\n", "", code)
code = code.replace("B._threats", "_threats").replace("B._flee", "_flee").replace("B._walls", "_walls").replace("B.dir_index", "dir_index")
header = '''

class BaitAgent:
    """Heurystyka + celowanie w okno swisha (z szumem) + reguła korony: gdy korona jest i mooków >= k,
    idź do korony, stań tuż przy niej i czekaj, aż w R_WAVE będzie >= m mooków albo najbliższy zagrożeniem
    < safe albo korona < 1 s życia; wtedy łap. crown_mode: 'bait' | 'catch' | 'ignore'."""
'''
code = code.replace("class Bait:\n", "class BaitAgent:\n", 1)
# docstring z tl.py zastapiony: usun stary
code = re.sub(r'class BaitAgent:\n    """.*?"""\n', header.lstrip("\n").split("\n",1)[1] if False else 'class BaitAgent:\n    """Heurystyka + celowanie w okno swisha (z szumem) + reguła korony: gdy korona jest i mooków >= k,\n    idź do korony, stań tuż przy niej i czekaj, aż w R_WAVE będzie >= m mooków albo najbliższy zagrożeniem\n    < safe albo korona < 1 s życia; wtedy łap. crown_mode: \'bait\' | \'catch\' | \'ignore\'."""\n    name = "bait"\n', code, count=1, flags=re.S)
code = code.replace("dist(", "dist(")
import shutil
for ver in ("v0_2", "v0_3", "v0_4", "v0_5"):
    p = f"{ver}/hoopdodger/baselines.py"
    shutil.copy(f"old/{ver}/hoopdodger/baselines.py", p)
    s = open(p).read()
    s = s.replace("\n\nAGENTS = {", "\n\n" + code + "\n\nAGENTS = {", 1)
    i = s.rindex("}")
    s = s[:i] + '    "bait": lambda seed=None: BaitAgent(seed or 0),\n    "heur_crown3": lambda seed=None: BaitAgent(seed or 0, plan=%s, aim=False, charge_safe=0.0, k=3),\n' % (ver == "v0_5") + s[i:]
    open(p, "w").write(s)

