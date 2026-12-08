# Course-report plot. Run through make report-figures from the project root.
set term lua tikz standalone color size 7.0in,2.2in clip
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
# Optional compact regeneration from the canonical experiment 58 data.
d = root."/58-canonical-monitor-comparison.dat"
set multiplot layout 1,2
set title '(a) Statistical power'
set xlabel 'Normalized gain'
set ylabel 'Rejection probability'
set yrange [0:1.05]
set key bottom right
plot d index 0 using 1:2 with lines ls 1 title 'Aligned', '' index 0 using 1:3 with lines ls 2 title 'Bonferroni', '' index 0 using 1:4 with lines ls 3 title 'Omnibus', .8 with lines dt 2 ls 5 notitle
set title '(b) Dimension penalty'
set logscale x
set autoscale y
set xlabel 'Monitoring dimension'
set ylabel 'Omnibus / aligned frontier'
set key top left
plot d index 1 using 1:5 with linespoints ls 1 title 'Exact', '' index 1 using 1:6 with lines dt 2 ls 5 title 'Asymptotic'
unset multiplot
