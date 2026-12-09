set term lua tikz standalone color size 4.5in,3.1in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/83-historical-fleet-ranking.dat"
set datafile commentschars "#"
set grid ytics
set xlabel 'Audit coverage (percent)'
set ylabel 'Exposure (kUSD/episode)'
set xtics (5,10,20)
set xrange [3:22]
set yrange [0:*]
set key top right font ',7'
plot datafile index 0 every 5::0 using ($9/12):($2/1000) w lp pt 4 dt 2 lc rgb '#9FA4AA' title 'Uniform', \
     datafile index 0 every 5::1 using ($9/12):($2/1000) w lp pt 5 lc rgb '#6E7780' title 'D0', \
     datafile index 0 every 5::2 using ($9/12):($2/1000) w lp pt 9 lc rgb '#1F3855' title 'Continuous omni', \
     datafile index 0 every 5::3 using ($9/12):($2/1000) w lp pt 11 lc rgb '#7F8C9B' title 'D1', \
     datafile index 0 every 5::4 using ($9/12):($2/1000) w lp pt 7 lw 2 lc rgb '#E05A47' title 'D2'
