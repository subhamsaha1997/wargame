set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/16-compliance-opportunity.dat"
set xlabel 'Energy price (per MWh)'
set ylabel 'Additional profit (synthetic units)'
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using (($1==7) ? $2 : 1/0):5 with linespoints pt 7 ps .45 lw 1.3 lc rgb '#0072B2' title 'Line: 7 MW', \
     '' using (($1==10) ? $2 : 1/0):5 with linespoints pt 5 ps .45 lw 1.3 lc rgb '#D55E00' title 'Line: 10 MW', \
     '' using (($1==15) ? $2 : 1/0):5 with linespoints pt 9 ps .45 lw 1.3 lc rgb '#009E73' title 'Line: 15 MW'
