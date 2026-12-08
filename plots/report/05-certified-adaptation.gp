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
a=root."/75-fleet-feasibility.dat"
b=root."/77-fleet-adaptation.dat"
# Column 20: conservative bound, 14: fine, 12: certified fraction, 6: audits.
stats a index 0 using 20 nooutput
gmax=STATS_mean
set multiplot layout 1,2
set title '(a) Stagewise feasibility'
set xlabel 'Audit budget'
set ylabel 'Fixed fine (USD)'
set xrange [40:160]
set xtics (50,100,150)
set yrange [0:2600]
set key top right
plot gmax*(500/x-1) with lines ls 5 title 'Uniform bound', a index 0 using (int($1)%2==1 && $12==1?$6:1/0):14 with points ls 3 ps 1.1 title 'Certified', '' index 0 using (int($1)%2==1 && $12==0?$6:1/0):14 with points ls 2 ps 1.1 title 'Not certified'
set title '(b) Belief learner: defense switch'
set xlabel 'Decision window'
set ylabel 'Violation fraction'
set xrange [1:50]
set xtics 10
set yrange [0:1.05]
set arrow 1 from 25.5, graph 0 to 25.5, graph 1 nohead dt 2 lc rgb '#777777'
set key top right
plot b index 1 using ($1==2?$2:1/0):4 with lines ls 5 dt 2 title 'D0 throughout', '' index 1 using ($1==3?$2:1/0):4 with lines ls 1 title 'D0 to D2'
unset arrow 1
unset multiplot
