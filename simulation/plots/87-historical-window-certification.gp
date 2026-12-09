set term lua tikz standalone color size 8in,3.4in clip
file = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(file)==0) file = 'results/87-historical-window-certification.dat'
set datafile commentschars '#'
set multiplot layout 1,2
set xlabel 'Window length (hours)'
set xtics (2,4,6,8,12,24)
set grid ytics
set key top left font ',8'
set ylabel 'D3 certified windows (percent)'
set yrange [0:100]
plot file index 0 using ($4==5 && $5==.2 && $7==0?$2:1/0):(100*$12) with linespoints title 'Fixed fine', file index 0 using ($4==5 && $5==.2 && ($7==1 || $2==2)?$2:1/0):(100*$12) with linespoints title 'Scaled fine'
set ylabel 'Exposure (kUSD per episode)'
set yrange [0:*]
plot for [i=4:5] file index 0 using ($4==i && $5==.2 && $7==0?$2:1/0):($8/1000) with linespoints title sprintf('D%d fixed',i-2), for [i=4:5] file index 0 using ($4==i && $5==.2 && ($7==1 || $2==2)?$2:1/0):($8/1000) with linespoints title sprintf('D%d scaled',i-2)
unset multiplot
