set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/25-sequential-budget.dat"
set xlabel 'Remaining audit budget'
set ylabel 'Operator value (synthetic units)'
set xtics 0,1,4
set key top right opaque box font ',7' samplen 1
set grid ytics
# All curves are for 12 remaining windows; policy is fixed, not optimized.
plot datafile using (($1==0 && $2==0 && $3==12) ? $4 : 1/0):5 with linespoints pt 7 ps .45 lw 1.3 lc rgb '#555555' title 'No audit', \
     '' using (($1==0.5 && $2==0 && $3==12) ? $4 : 1/0):5 with linespoints pt 5 ps .45 lw 1.3 lc rgb '#0072B2' title 'Alarm 0.5', \
     '' using (($1==1 && $2==0 && $3==12) ? $4 : 1/0):5 with linespoints pt 9 ps .45 lw 1.3 lc rgb '#D55E00' title 'Alarm 1', \
     '' using (($1==1 && $2==0.2 && $3==12) ? $4 : 1/0):5 with linespoints pt 11 ps .45 lw 1.3 lc rgb '#009E73' title 'Alarm 1, no alarm 0.2'
