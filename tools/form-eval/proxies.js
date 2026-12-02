// Test-only configs for UI-PRMD / KneE-PAD movements that differ from the app's own exercises
FX.rx={v:{side:{k:'armSide',lbl:'Arm back',prim:m=>m.back,s0:0,s1:40,live:FX.rw.v.side.live,rep:[['short','Pull back',r=>r.peak<.9]]}}};
FX.st={v:{side:{k:'leg',lbl:'Knee bend',prim:m=>m.bend,s0:5,s1:80,live:FX.sq.v.side.live,rep:FX.sq.v.side.rep}}};
FX.kxf={v:{side:{...FX.kx.v.side,s0:90,s1:5,rep:FX.kx.v.side.rep.filter(x=>x[0]!=='over')}}};
