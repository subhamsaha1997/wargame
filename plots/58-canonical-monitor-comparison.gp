set term lua tikz standalone color size 8.2in,2.8in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/58-canonical-monitor-comparison.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set multiplot layout 1,3
set xlabel 'Normalized gain'
set ylabel 'Rejection probability'
set yrange [0:1.05]
set key bottom right
plot datafile index 0 using 1:2 with lines lw 1.5 lc 1 title 'Aligned', \
     '' index 0 using 1:3 with lines lw 1.5 lc 2 title 'Bonferroni tail', \
     '' index 0 using 1:4 with lines lw 1.5 lc 3 title 'Omnibus', \
     '' index 0 every 5 using 1:5 with points pt 7 ps .5 lc 1 notitle, \
     '' index 0 every 5 using 1:6 with points pt 5 ps .5 lc 2 notitle, \
     '' index 0 every 5 using 1:7 with points pt 9 ps .5 lc 3 notitle, \
     .8 with lines dt 2 lc rgb '#777777' title 'Target'
set autoscale y
set logscale x
set xlabel 'Monitoring dimension'
set ylabel 'Omnibus / aligned frontier'
set key top left
plot datafile index 1 using 1:5 with linespoints pt 7 lw 1.5 title 'Exact', \
     '' index 1 using 1:6 with lines dt 2 lw 1.3 title 'Asymptotic'
unset logscale x
set xlabel 'Reference SD (MW)'
set ylabel 'Evasion value'
plot datafile index 2 using 1:2 with lines lw 1.5 lc 1 title 'Aligned', \
     '' index 2 using 1:3 with lines lw 1.5 lc 2 title 'Bonferroni tail', \
     '' index 2 using 1:4 with lines lw 1.5 lc 3 title 'Omnibus'
unset multiplot
