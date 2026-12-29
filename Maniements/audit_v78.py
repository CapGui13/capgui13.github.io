"""Reproduce the two V78 defects and verify exact native fixes.
Run: python audit_v78.py (local, no network).
"""
import json
from fractions import Fraction
import engine

def call(action, north, south, **kw):
    response = json.loads(engine.web_call(json.dumps(
        dict(action=action, n=north, s=south, **kw))))
    assert response["status"] == 200, response
    return response["body"]

def choices(j):
    return {(r["seat"], r["card"]): r for r in j["choices"]}

for n,s,seat in [("D9","V87532",2),("V87532","D9",0)]:
    result=call("combination",n,s)
    row=next(r for r in result.get("rows",result["curve"]) if r["target"]==4)
    assert Fraction(row["fraction"])==Fraction(611,1150)
    assert row["safety"]["guaranteed"]==3
    normal=choices(call("playguide",n,s,target=4,history=[]))
    secure=choices(call("playguide",n,s,target=4,history=[],safety=True))
    for rank in ("7","8"):
        assert normal[seat,rank]["quality"]=="optimal"
        assert secure[seat,rank]["quality"]=="worse"
        assert secure[seat,rank]["safety_reason"]=="loses-guarantee"
        assert Fraction(secure[seat,rank]["fraction"])==Fraction(611,1150)
    assert secure[seat,"2"]["quality"]=="optimal"
    assert secure[2-seat,"D"]["safety_reason"]=="loses-target"
    lost=call("playguide",n,s,target=4,history=[[seat,"7"]],safety=True)
    assert lost["safety_status"]=="lost"
    print("PASS security",n,s,flush=True)

expected={
 "N:7": ["154/115","2923/3220","135/322","39/3220"],
 "N:9": ["4169/3220","2923/3220","89/230","0"],
 "N:J": ["10169/8050","2923/3220","5723/16100","0"],
 "N:K": ["154/115","2923/3220","135/322","39/3220"],
}
for r in "346":
    expected["S:"+r]=["807/460","219/230","5143/8050","2629/16100"]

for n,s,flip in [("RV97","643",False),("643","RV97",True)]:
    result=call("departures",n,s,targets=[1,2,3])
    rows=result["root_actions"]
    for k,vals in expected.items():
        key=engine.flip_action(k) if flip else k
        assert list(map(Fraction,rows[key][:4]))==list(map(Fraction,vals)),(key,rows[key],vals)
    print("PASS departure table",n,s,flush=True)
print("PASS 56 exact cells in both orientations")
