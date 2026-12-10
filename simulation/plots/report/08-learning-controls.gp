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
b=root."/88-fleet-learning-factorial.dat"
a=root."/90-fleet-enforcement-risk.dat"
set multiplot layout 1,2
set title '(a) Owner learning ablation'
set xrange [0:200]
set xtics 0,50,200 font ',8'
set xlabel 'Surveillance window'
set ylabel 'Violation rate (\%)'
set yrange [0:108]
set ytics 0,20,100
set key center right vertical maxrows 4 font ',8' samplen 1 spacing .9
plot b index 1 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines ls 5 title 'Frozen estimates', \
     b index 3 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines ls 1 title 'Enforcement only', \
     b index 5 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines ls 2 title 'Rival tracking only', \
     b index 7 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines ls 3 title 'Joint owner learning'
set title '(b) Uniform enforcement risk'
set key center right vertical maxrows 4 font ',8' samplen 1 spacing .9
plot a index 0 using ($2-4.5):($3*100) with lines ls 5 title 'Known risk', \
     a index 1 using ($2-4.5):($3*100) with lines ls 1 title 'Exponential', \
     a index 3 using ($2-4.5):($3*100) with lines ls 3 title 'Beta--Bernoulli', \
     a index 4 using ($2-4.5):($3*100) with lines ls 4 title 'Pooled'
unset multiplot
