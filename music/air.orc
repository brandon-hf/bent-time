sr=48000
ksmps=16
nchnls=2
0dbfs=1
instr 1
 kA line 0,p3,1
 kF expseg 310,p3,11400
 aL rnd31 1,1,346
 aR rnd31 1,1,513
 a1 reson aL,kF,kF*.38,1
 a2 reson aR,kF,kF*.39,1
 aE linseg 0,.04,1,p3-.085,1,.045,0
 outs a1*aE*p4*kA*.59,a2*aE*p4*kA*.59
endin
instr 2
 aL rnd31 1,1,71
 aR rnd31 1,1,64
 kF expseg 10600,p3,440
 a1 reson aL,kF,kF*.81,1
 a2 reson aR,kF,kF*.82,1
 aE expseg 1,p3,.001
 kP expseg 95,.145,42,p3-.145,36
 aP oscili 1,kP
 aHit expseg 1,.85,.001,p3-.85,.0001
 outs (a1*aE*.54+aP*aHit)*p4,(a2*aE*.54+aP*aHit)*p4
endin
instr 3
 kF expseg 233.082,p3,1864.65
 aL vco2 .52,kF
 aR vco2 .52,kF*1.007
 aSub oscili .48,kF*.5
 aE linseg 0,p3*.84,.6,p3*.15,1,p3*.01,0
 kW expseg 1,p3,30
 aW oscili .31,kW
 outs (aL+aSub)*aE*(.67+aW)*p4,(aR+aSub)*aE*(.67+aW)*p4
endin
