set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/11-audit-budget.dat"
set xlabel 'Violation probability'
set ylabel 'Detected violations per month'
set key top left Left reverse opaque box font ',7' samplen 1
set grid ytics
plot for [i=1:4] datafile using (abs($1-real(word('0.1 0.3 0.6 1.0',i)))<1e-6?$2:1/0):5:6 with yerrorlines pt 7 ps .4 lw 1.3 title sprintf('Audit $p=%s$',word('0.1 0.3 0.6 1.0',i))
# The underlying experiment simulates a fixed policy, not a dynamic equilibrium.
