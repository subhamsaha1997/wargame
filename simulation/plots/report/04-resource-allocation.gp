# Course-report plot. Run through make report-figures from the project root.
set term lua tikz standalone color size 7.0in,2.65in clip
root = system("printf '%s' \"${REPORT_DATA_DIR-}\"")
if (strlen(root)==0) root = "results"
set datafile commentschars "#"
set grid ytics lc rgb '#dddddd'
set border 3
set tics nomirror out font ',8'
set key font ',8' samplen 1 spacing .9 opaque
set style fill solid .80 border -1
set style line 1 lc rgb '#0072B2' lw 1.7 pt 7
set style line 2 lc rgb '#E69F00' lw 1.7 pt 5
set style line 3 lc rgb '#009E73' lw 1.7 pt 9
set style line 4 lc rgb '#CC79A7' lw 1.7 pt 11
set style line 5 lc rgb '#666666' lw 1.7 pt 13
set style line 6 lc rgb '#0072B2' lw 1.7 pt 3
a=root."/73-fleet-audit-budget.dat"
b=root."/76-fleet-ablation.dat"
# Fixed margins reserve room for horizontal category labels in panel (b).
set multiplot layout 1,2 margins 0.10,0.97,0.19,0.87 spacing 0.22,0
set title '(a) Audit budget'
set xlabel 'Audits per episode'
set xrange [20:105]
set xtics (25,50,100)
set ylabel 'Unrecovered gain (kUSD)'
set yrange [0:70]
set ytics 10
set key top right font ',8' samplen 1.5 spacing 1
# Experiment 76 now crosses all seven ranking policies with all budgets.
# Weighted uniform coincides with uniform in exposure and is omitted here.
plot b index 0 every 7::6 using 6:($2/1000) with linespoints ls 5 dt 2 title 'Protected', \
     b index 0 every 7::0 using 6:($2/1000) with linespoints ls 1 pt 6 title 'Uniform', \
     b index 0 every 7::1 using 6:($2/1000) with linespoints ls 2 title 'Binary', \
     b index 0 every 7::4 using 6:($2/1000) with linespoints ls 3 title 'Fixed', \
     b index 0 every 7::5 using 6:($2/1000) with linespoints ls 4 title 'Learned', \
     b index 0 every 7::2 using 6:($2/1000) with linespoints ls 6 title 'Continuous omnibus'
set title '(b) Ranking ablation, 100 audits'
set xlabel 'Unrecovered gain (kUSD)'
unset ylabel
set xrange [0:2.5]
set xtics 0,.5,2.5
set yrange [6.6:-.6]
set ytics ('Uniform' 0,'Binary omnibus' 1,'Continuous omnibus' 2,'Weighted uniform' 3,'Fixed weighted' 4,'Adaptive weighted' 5,'Protected weighted' 6) font ',8'
set grid noytics xtics
unset key
# Horizontal bars: explicit x/y bounds avoid rotated LuaTikZ tick labels.
plot b index 0 every ::14::20 using ($2/2000):($1%7):(0):($2/1000):($1%7-.32):($1%7+.32) with boxxyerrorbars lc rgb '#0072B2' notitle
unset multiplot
