set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/28-scarcity.dat"
set xlabel 'Shared-line capacity (MW)'
set ylabel 'Additional profit (synthetic units)'
set key top right opaque box font ',7' samplen 1
set grid ytics
# Data rows for prices are interleaved, so use points to avoid broken lines.
plot datafile using (($2==0) ? $1 : 1/0):5 with points pt 7 ps .7 lc rgb '#555555' title 'Price 0', \
     '' using (($2==1) ? $1 : 1/0):5 with points pt 5 ps .7 lc rgb '#0072B2' title 'Price 1', \
     '' using (($2==3) ? $1 : 1/0):5 with points pt 9 ps .7 lc rgb '#D55E00' title 'Price 3'
