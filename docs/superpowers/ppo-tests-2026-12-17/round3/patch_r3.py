import sys
def patch(game, cfg, base, pkg):
    s=open(game).read()
    assert 'def ceiling' not in s
    s=s.replace("    def spawn_interval(self):",'''    def ceiling(self):
        """Sufit mookow; w P1 rosnie z czasem (CEIL_GROW_EVERY s na mooka, do CEIL_MAX)."""
        c = self.diff["chasers"]
        if C.CEIL_GROW_EVERY:
            c = min(C.CEIL_MAX, c + int(self.ticks * C.DT / C.CEIL_GROW_EVERY))
        return c

    def spawn_interval(self):''',1)
    s=s.replace('if len(self.chasers) >= self.diff["chasers"]:','if len(self.chasers) >= self.ceiling():',1)
    old='o.append(min(1.0, len(self.chasers) / self.diff["chasers"]))'
    assert old in s
    s=s.replace(old,'o.append(min(1.0, len(self.chasers) / (self.diff["chasers"] if not C.CEIL_GROW_EVERY else C.CHASER_NORM)))')
    open(game,'w').write(s)
    c=open(cfg).read()
    c=c.replace("SPAWN_RAMP_T = 90.0","CEIL_GROW_EVERY = None   # P1: sufit +1 co tyle s (None = stary sufit)\nCEIL_MAX = 25\nCHASER_NORM = 15.0       # normalizacja chasers_frac w P1\nSPAWN_RAMP_T = 90.0",1)
    open(cfg,'w').write(c)
    b=open(base).read()
    old='''            if g.charging:
                button = 0 if (ok or (h.time < 1.1 and rn >= d and not blocked)) else 1'''
    assert old in b
    new='''            if g.charging:
                urgent = h.time < 1.1 and rn >= d and not blocked
                if (getattr(C, "W_SWISH_MOVE", None) is not None and getattr(g, "_lm", 0) != 0
                        and not urgent and not blocked and dn > 46 and here and rn >= d - 5):
                    return 0, 1   # M1/M2: stan w miejscu krok przed puszczeniem (okno w biegu jest wezsze)
                button = 0 if (ok or urgent) else 1'''
    b=b.replace(old,new,1)
    open(base,'w').write(b)
a=sys.argv[1:]
for i in range(0,len(a),3):
    patch(a[i],a[i+1],a[i+2],None)
