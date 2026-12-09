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
b=root."/88-fleet-learning-factorial.dat"
# Both panels compare discrete experimental treatments.
# Select the learning arms by record stride and use categorical horizon
# positions, so every policy has a separate bar even at coincident values.
set multiplot layout 1,2
set title '(a) Strategic reporting'
set xrange [-.6:5.6]
set yrange [0:115]
set xtics ('Truth' 0,'Random' 1,'Fixed' 2,'Nash' 3,'Belief' 4,'Action value' 5) rotate by 0 font ',7'
set ytics 0,20,100
set ylabel 'Unrecovered gain (kUSD)'
set boxwidth .32
set key top left font ',8' samplen 1.2 spacing 1
plot a index 0 using ($1<6?$1-.17:1/0):($2/1000) with boxes ls 1 title 'No audits', \
     a index 0 using ($1>=6?$1-6+.17:1/0):($2/1000) with boxes ls 2 title '50 audits', \
     a index 0 using ($1==0?-.17:1/0):($2/1000):(sprintf("%.0f",$2/1000)) with labels center offset char 0,0.5 font ',8' tc rgb '#333333' notitle, \
     a index 0 using ($1==6?.17:1/0):($2/1000):(sprintf("%.0f",$2/1000)) with labels center offset char 0,0.5 font ',8' tc rgb '#333333' notitle

set title '(b) Generator learning ablation'
set xrange [0:200]
set xtics 0,50,200 font ',8'
set xlabel 'Surveillance window'
set ylabel 'Violation rate (\%)'
set yrange [0:108]
set ytics 0,20,100
set key center right vertical maxrows 4 font ',8' samplen 1 spacing .9
# Bin the paired per-window means into ten-window averages.
plot b index 1 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines ls 5 title 'Neither', \
     b index 3 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines ls 1 title 'Audit only', \
     b index 5 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines ls 2 title 'Rival only', \
     b index 7 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines ls 3 title 'Both'
unset multiplot
