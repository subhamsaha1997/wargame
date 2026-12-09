set term lua tikz standalone color size 6.5in,2.8in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/61-canonical-mixed-masking.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set multiplot layout 1,2
set xlabel 'Withholding (MW)'
set ylabel 'Exact settlement gain'
set key top left
plot datafile using 1:3 with lines lw 1.5 title 'Gain'
set ylabel 'Rejection probability'
set yrange [0:1]
plot datafile using 1:6 with lines lw 1.5 title 'Joint directional', \
     '' using 1:7 with lines lw 1.5 title 'Omnibus', \
     .05 with lines dt 2 lc rgb '#777777' title 'False-alarm level'
unset multiplot
