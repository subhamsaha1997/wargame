set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/47-historical-cone-geometry.dat"
set xlabel 'Four-hour window index'
set ylabel 'Linear-gain evasion frontier (USD)'
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using (($3==1 && $10==1) ? 6*($1-1)+$2/4+1 : 1/0):8 with points pt 7 ps .35 lc rgb '#D55E00' title 'Unrestricted reference', \
     '' using (($3==1 && $10==1) ? 6*($1-1)+$2/4+1 : 1/0):9 with points pt 5 ps .35 lc rgb '#0072B2' title 'Cone constrained'
