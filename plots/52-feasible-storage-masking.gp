set term lua tikz standalone color size 8.2in,2.8in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/52-feasible-storage-masking.dat"
set datafile commentschars "#"
set grid ytics
set key font ',7' samplen 1 opaque
set multiplot layout 1,3
set xlabel 'Hour'
set ylabel 'Claim deviation (MW)'
set xtics 1
set xzeroaxis
set key top right
plot datafile index 0 using ($1+1):9 with linespoints pt 7 title 'Generator', \
     '' index 0 using ($1+1):(-$9) with linespoints pt 5 title 'Storage', \
     '' index 0 using ($1+1):($4+$5-$6) with lines dt 2 title 'Aggregate'
set ylabel 'SOC (MWh)'
set xrange [0:4]
set yrange [0:25]
$initial << EOD
0 22
EOD
plot datafile index 0 using ($1+1):7 with linespoints pt 7 title 'Nominal', \
     '' index 0 using ($1+1):8 with linespoints pt 5 title 'Claim', \
     $initial using 1:2 with points pt 7 notitle
set autoscale x
set xtics auto
set xlabel 'Observation SD (own units)'
set ylabel 'Rejection probability'
set yrange [0:1.05]
set key bottom left
labels='Aggregate Terminal-SOC Full-SOC Components'
plot for [k=0:3] datafile index 1 using ($1==k?$2:1/0):4 with linespoints pt (k+4) lc (k+1) title word(labels,k+1), \
     for [k=0:3] datafile index 1 using ($1==k?$2:1/0):5:(1.96*$6) with yerrorbars pt 2 lc (k+1) notitle
unset multiplot
