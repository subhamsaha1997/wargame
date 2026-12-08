set term lua tikz standalone color size 7.2in,6.3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/55-operational-storage-masking.dat"
set datafile commentschars "#"
stats datafile index 0 using 1 nooutput
H = STATS_max
step = H <= 24 ? 4 : (H <= 168 ? 24 : 168)
set multiplot layout 3,2 rowsfirst
set grid ytics
set key font ',7' samplen 1 opaque
set xrange [0:H]
set xtics step
set xlabel 'Hour'
set ylabel 'Power (MW)'
set key top right
plot datafile index 0 using 1:2 with lines lw 1.3 lc rgb '#0072B2' title 'Wind availability', \
     '' index 0 using 1:5 with lines lw 1.3 lc rgb '#D55E00' title 'Export headroom'
set ylabel 'Synthetic price (USD/MWh)'
unset key
plot datafile index 0 using 1:4 with lines lw 1.3 lc rgb '#0072B2'
set ylabel 'Report deviation (MW)'
set key top right
plot datafile index 0 using 1:12 with lines lw 1.3 lc rgb '#0072B2' title 'Generator', \
     '' index 0 using 1:(-$12) with lines lw 1.3 lc rgb '#D55E00' title 'Storage', \
     '' index 0 using 1:($9+$10-$11) with lines dt 2 lc rgb '#555555' title 'Aggregate'
set ylabel 'SOC (MWh)'
set yrange [0:30]
set key top right
plot datafile index 0 using 1:13 with lines lw 1.3 lc rgb '#0072B2' title 'Nominal', \
     '' index 0 using 1:14 with lines lw 1.3 dt 2 lc rgb '#D55E00' title 'Claimed', \
     12 with lines dt 3 lc rgb '#777777' title 'Daily target'
set autoscale y
set ylabel 'Cumulative gain (modeled USD)'
unset key
plot datafile index 0 using 1:16 with lines lw 1.3 lc rgb '#0072B2'
set xlabel 'Observation model'
set ylabel 'Mean window rejection probability'
set xrange [-.5:3.5]
set yrange [0:1]
set xtics ("Aggregate" 0, "End SOC" 1, "Full SOC" 2, "Components" 3) font ',7'
set key top left
plot datafile index 3 using ($1-.10):2:(1.96*$3) with yerrorbars pt 7 lc rgb '#0072B2' title 'Analytical', \
     '' index 3 using ($1+.10):4:(1.96*$5) with yerrorbars pt 5 lc rgb '#D55E00' title 'Monte Carlo', \
     '' index 3 using 1:6:(1.96*$7) with yerrorbars pt 6 lc rgb '#555555' title 'Honest MC', \
     .05 with lines dt 2 lc rgb '#777777' notitle
unset multiplot
