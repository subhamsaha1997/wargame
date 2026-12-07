set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/19-shared-control.dat"
set xlabel 'Wind share of deficiency charge'
set ylabel 'Selected amount (MW)'
set xrange [-0.05:1.05]
set yrange [0:5.5]
set xtics 0,.5,1
set key bottom left opaque box font ',7' samplen 1
set grid ytics
# One slice: wind margin 3, charge 6; compare zero compensation to t=3.
plot datafile using (($1==3 && $2==6 && $4==0) ? $3-0.04 : 1/0):5 with points pt 7 ps .8 lc rgb '#0072B2' title 'Award, no transfer', \
     '' using (($1==3 && $2==6 && $4==0) ? $3 : 1/0):6 with points pt 5 ps .8 lc rgb '#D55E00' title 'Shortage, no transfer', \
     '' using (($1==3 && $2==6 && $4==3) ? $3+0.04 : 1/0):6 with points pt 9 ps .8 lc rgb '#009E73' title 'Shortage, transfer=3'
