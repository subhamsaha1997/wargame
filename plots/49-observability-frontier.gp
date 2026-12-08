set term lua tikz standalone color size 8.2in,2.8in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/49-observability-frontier.dat"
set datafile commentschars "#"
set grid ytics
set key font ',7' samplen 1 opaque
set multiplot layout 1,3
set xlabel 'Linear gain'
set ylabel 'Rejection probability'
set yrange [0:1.05]
set key bottom right
plot datafile index 1 using 1:2 with lines lw 1.5 title 'Aligned', \
     '' index 1 using 1:5 with lines lw 1.5 title 'Omnibus', \
     '' index 1 every 5 using 1:3:(1.96*$4) with yerrorbars pt 7 ps .35 notitle, \
     '' index 1 every 5 using 1:6:(1.96*$7) with yerrorbars pt 5 ps .35 notitle, \
     .8 with lines dt 2 lc rgb '#777777' title 'Target'
set autoscale y
set xlabel 'Reference SD multiplier'
set ylabel 'Evasion value'
set key top left
plot datafile index 0 using ($2==20?$1:1/0):3 with lines dt 2 lc rgb '#000000' title 'Aligned formula', \
     '' index 0 using ($2==20?$1:1/0):4 with linespoints pt 7 title 'Aligned, cap 20', \
     '' index 0 using ($2==20?$1:1/0):5 with linespoints pt 5 title 'Omnibus, cap 20', \
     '' index 0 using ($2==2?$1:1/0):4 with linespoints dt 2 pt 7 title 'Aligned, cap 2', \
     '' index 0 using ($2==2?$1:1/0):5 with linespoints dt 2 pt 5 title 'Omnibus, cap 2'
set xlabel 'Deviation 1'
set ylabel 'Deviation 2'
set xrange [-.2:3]
set yrange [-2.5:.8]
set xzeroaxis
set yzeroaxis
set key bottom left
plot datafile index 2 using ($1==0?0:1/0):(0):2:3 with vectors head filled lw 1.5 title 'Unrestricted ray', \
     '' index 2 using ($1==1?0:1/0):(0):2:3 with vectors head filled lw 1.5 title 'Cone direction', \
     '' index 2 using ($1==2?$2:1/0):3 with points pt 6 ps 1 title 'Cone-screen LP'
unset multiplot
