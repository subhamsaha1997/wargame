set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/22-exact-gain.dat"
set xlabel 'Report increase (MW)'
set ylabel 'Reporting gain (synthetic units)'
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using (($1==15) ? $2 : 1/0):3 with lines lw 1.5 lc rgb '#0072B2' title 'Exact, line 15 MW', \
     '' using (($1==15) ? $2 : 1/0):4 with lines dt 2 lw 1.5 lc rgb '#0072B2' title 'Local, line 15 MW', \
     '' using (($1==20) ? $2 : 1/0):3 with lines lw 1.5 lc rgb '#D55E00' title 'Exact, line 20 MW', \
     '' using (($1==20) ? $2 : 1/0):4 with lines dt 2 lw 1.5 lc rgb '#D55E00' title 'Local, line 20 MW'
