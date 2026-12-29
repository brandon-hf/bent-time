import("stdfaust.lib");
chor(r) = _ <: _, (de.fdelay(2048,ma.SR*(.012+.0015*os.osc(r))) : *(.31)) :> _;
voice(r) = fi.highpass(2,155) : *(1.4) : ma.tanh : chor(r) : fi.lowpass(2,10900);
process = voice(.43),voice(.61);
