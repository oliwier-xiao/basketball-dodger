import sys,re
def patch(game, cfg):
    s=open(game).read()
    assert 'prev_move' not in s
    s=s.replace("        self.terminated = False\n","        self.terminated = False\n        self._lm = 0\n        self.prev_move = 0\n",1)
    a="move, button = int(action[0]), int(action[1])\n"
    assert a in s
    s=s.replace(a,a+"        self.prev_move = self._lm   # ruch w poprzednim kroku agenta (M1/M2: 'rusza sie')\n        self._lm = move\n",1)
    b="swish = charged and 0.0 <= shot_range - d <= C.W_SWISH"
    assert b in s
    s=s.replace(b,"w_sw = C.W_SWISH_MOVE if (C.W_SWISH_MOVE is not None and self.prev_move != 0) else C.W_SWISH\n        swish = charged and 0.0 <= shot_range - d <= w_sw")
    open(game,'w').write(s)
    c=open(cfg).read()
    c=c.replace("W_SWISH = 25.0","W_SWISH_MOVE = None      # okno swisha, gdy gracz sie rusza (None = jak W_SWISH)\nW_SWISH = 25.0",1)
    open(cfg,'w').write(c)
for g,c in ((a,b) for a,b in zip(sys.argv[1::2],sys.argv[2::2])): patch(g,c)
