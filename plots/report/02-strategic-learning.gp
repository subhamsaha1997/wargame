# Course-report plot. Run through make report-figures from the project root.
set term lua tikz standalone color size 7.0in,2.15in clip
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
a=root."/71-fleet-strategies.dat"
b=root."/72-fleet-learning.dat"
set multiplot layout 1,2
set title '(a) Strategic reporting'
set xrange [-.6:5.6]
set yrange [0:115]
set xtics ('Truth' 0,'Random' 1,'Fixed' 2,'Nash' 3,'Belief' 4,'Value' 5) rotate by -35
set ylabel 'Unrecovered gain (kUSD)'
set boxwidth .32
set key top left
plot a index 0 using ($1<6?$1-.17:1/0):($2/1000) with boxes ls 1 title 'No audits', '' index 0 using ($1>=6?$1-6+.17:1/0):($2/1000) with boxes ls 2 title '50 audits'
set title '(b) Finite-horizon learning'
set xrange [15:105]
set xtics (20,50,100) rotate by 0
set xlabel 'Decision windows'
set ylabel 'Violation fraction'
set yrange [0:1.08]
set key top right
plot b index 0 using (int($1)%3==0?$6:1/0):5 with linespoints ls 1 title 'Belief', '' index 0 using (int($1)%3==1?$6:1/0):5 with linespoints ls 2 title 'Value', '' index 0 using (int($1)%3==2?$6:1/0):5 with linespoints ls 5 title 'Fixed'
unset multiplot
