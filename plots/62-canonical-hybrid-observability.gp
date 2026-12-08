set term lua tikz standalone color size 8.2in,2.8in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/62-canonical-hybrid-observability.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set multiplot layout 1,3
set xlabel 'Hour'
set xrange [1:24]
set xtics 6
set ylabel 'Claim deviation (MW)'
set key top right
plot datafile index 0 using 1:2 with linespoints lw 1.3 pt 7 title 'Generator', \
     '' index 0 using 1:(-$2) with linespoints lw 1.3 pt 5 title 'Battery', \
     0 with lines dt 2 title 'Aggregate'
set ylabel 'Energy (MWh)'
set yrange [0:35]
plot datafile index 0 using 1:6 with lines lw 1.5 title 'Nominal SOC', \
     '' index 0 using 1:7 with lines lw 1.5 dt 2 title 'Claimed SOC'
set autoscale xy
set xtics auto
set xlabel 'Generator-meter SD (MW)'
set ylabel 'Gain scale and evasion value'
set key top left
plot datafile index 1 using 1:2 with lines lw 1.5 title 'Gain uncertainty', \
     '' index 1 using 1:3 with lines dt 2 lw 1.5 title 'Aligned upper bound', \
     '' index 1 using 1:4 with points pt 5 title 'Bounded LP', \
     '' index 1 using ($5==1?$1:1/0):4 with points pt 7 title 'Certified minimax', \
     '' index 1 using 1:7 with lines dt 3 lc rgb '#777777' title 'Aggregate-null gain'
unset multiplot
