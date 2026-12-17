import json
BASE = {"CEIL_GROW_EVERY":10,"SPAWN_RAMP_MIN":0.3,"SPAWN_RAMP_T":60,"CHARGE_SLOW":0.75,"W_SWISH_MOVE":15}
V = {
 "R70_K2":(70,2,0,0), "R110_K2":(110,2,0,0), "R150_K2":(150,2,0,0),
 "R70_K3":(70,3,0,0), "R110_K3":(110,3,0,0), "R150_K3":(150,3,0,0),
 "S8_K2":(70,2,8,0), "S8_K3":(70,3,8,0),
 "T20_K2":(70,2,20,0,2,300), "T20_K3":(70,3,20,0,2,300), "T30_K3":(70,3,30,0,2,350), "T40_K3":(70,3,40,0,2,400), "T30_K2":(70,2,30,0,2,350),
 "N4_K2":(70,2,0,4), "N4_K3":(70,3,0,4), "N6_K3":(70,3,0,6),
}
def ovr(name):
    R,K,S,N,*x = V[name]; o = dict(BASE, R_WAVE=R, KING_TIME=K)
    if x: o["WAVE_N0"], o["WAVE_CAP"] = x
    if S: o["WAVE_PER"]=S
    if N: o["WAVE_NEAR"]=N
    return o
