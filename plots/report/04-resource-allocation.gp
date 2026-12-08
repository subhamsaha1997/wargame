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
a=root."/73-fleet-audit-budget.dat"
b=root."/76-fleet-ablation.dat"
set multiplot layout 1,2
set title '(a) Audit budget'
set xlabel 'Audits per episode'
set xrange [20:105]
set xtics (25,50,100)
set ylabel 'Unrecovered gain (kUSD)'
set yrange [0:70]
set key top right
plot for [j=0:4] a index 0 using (int($1)%5==j?$6:1/0):($2/1000) with linespoints ls (j+1) title word("Uniform D0 D1 D2 D3",j+1)
set title '(b) Defense ablation, 100 audits'
set xlabel ''
set xrange [-.5:6.5]
set xtics ('Uniform' 0,'Alarm' 1,'Omni-risk' 2,'W-uniform' 3,'W-fixed' 4,'W-learned' 5,'Protected' 6) rotate by -45 font ',7'
set ylabel 'Unrecovered gain (kUSD)'
set yrange [0:2.5]
set boxwidth .65
unset key
plot b index 0 using 1:($2/1000) with boxes ls 1
unset multiplot
