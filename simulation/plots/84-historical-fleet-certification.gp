set term lua tikz standalone color size 8in,3.1in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/84-historical-fleet-certification.dat"
set datafile commentschars "#"
set grid ytics
set multiplot layout 1,2 margins .09,.97,.16,.94 spacing .13,.10
set xlabel 'Audit coverage (percent)'
set xtics (5,10,20)
set xrange [3:22]
set ylabel 'Certified windows (percent)'
set yrange [0:100]
set key top left font ',7'
plot for [i=1:3] datafile index 0 every 6::(2*i-1) using ($9/12):($8*100) w lp pt (4+i) lc i title sprintf('%d USD',600*2**(i-1))
set ylabel 'Exposure (kUSD/episode)'
set yrange [0:*]
set key top right
plot datafile index 0 every 6::2 using ($9/12):($2/1000) w lp pt 7 lw 2 lc rgb '#E05A47' title 'D2', \
     datafile index 0 every 6::3 using ($9/12):($2/1000) w lp pt 5 lc rgb '#1F3855' title 'D3'
unset multiplot
