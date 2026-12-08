set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/38-historical-screen-comparison.dat"
set xlabel 'Four-hour window index'
set ylabel 'Grid evasion value (USD)'
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using (6*($1-1)+$2/4+1):3 with lines lw 1.2 lc rgb '#0072B2' title 'Aligned: true $c$', \
     '' using (6*($1-1)+$2/4+1):4 with lines lw 1.2 lc rgb '#D55E00' title 'Aligned: lagged $\hat c$', \
     '' using (6*($1-1)+$2/4+1):5 with lines lw 1.2 lc rgb '#009E73' title 'Omnibus $\chi^2$'
