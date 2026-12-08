set term lua tikz standalone color size 3.5in,4.0in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/44-historical-weight-robustness.dat"
set multiplot layout 2,1
set ylabel 'Grid evasion / oracle frontier'
set key top right opaque box font ',7' samplen 1
set grid ytics
unset xlabel
set format x ''
plot datafile using (($2==0.25) ? $1 : 1/0):5 with points pt 7 ps .7 lc rgb '#0072B2' title 'Grid maximum', \
     '' using (($2==0.25) ? $1 : 1/0):6 with points pt 5 ps .7 lc rgb '#D55E00' title 'Envelope bound'
set format x '%g'
set xlabel 'Reference noise SD (MW)'
set ylabel 'Mean missed-coordinate evasion (USD)'
set key top right opaque box font ',7' samplen 1
plot datafile using (($2==0.25) ? $1 : 1/0):7 with points pt 7 ps .7 lc rgb '#009E73' title 'Missed coordinate'
unset multiplot
