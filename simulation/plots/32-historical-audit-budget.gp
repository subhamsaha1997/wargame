set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/32-historical-audit-budget.dat"
set xlabel 'Daily audit budget'
set ylabel 'Average count per day'
set key top left opaque box font ',7' samplen 1
set grid ytics
# Points: rows for the three audit probabilities are interleaved.
plot datafile using (($2==1) ? $1 : 1/0):3 with points pt 7 ps .7 lc rgb '#0072B2' title 'All audits', \
     '' using (($2==1) ? $1 : 1/0):4 with points pt 5 ps .7 lc rgb '#D55E00' title 'Verified shortfalls', \
     '' using (($2==1) ? $1 : 1/0):5 with points pt 9 ps .7 lc rgb '#009E73' title 'Audits without shortfall'
