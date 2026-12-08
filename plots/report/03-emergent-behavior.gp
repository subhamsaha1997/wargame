# Course-report plot. Run through make report-figures from the project root.
set term lua tikz standalone color size 7.0in,2.05in clip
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
a=root."/64-multi-stage-games.dat"
b=root."/66-multi-repeated-learning.dat"
set multiplot layout 1,2
set title '(a) Best-response dynamics'
set xrange [-.55:1.55]
set xtics ('Simultaneous' 0,'Sequential' 1)
set ylabel 'Initial profiles'
set yrange [0:55]
set boxwidth .32
set key top left
plot a index 0 using ($1-.17):2 with boxes ls 1 title 'Fixed point', '' index 0 using ($1+.17):3 with boxes ls 2 title 'Two-cycle'
set title '(b) Frozen Q1L policies'
set xrange [-.5:2.5]
set xtics ('Above Nash' 0,'On-path' 1,'All-state' 2)
set ylabel 'Fraction of 50 runs'
set yrange [0:1.08]
set boxwidth .58
unset key
plot b index 0 using ($1==3?0:1/0):4 with boxes ls 1, '' index 0 using ($1==3?1:1/0):5 with boxes ls 2, '' index 0 using ($1==3?2:1/0):6 with boxes ls 3
unset multiplot
