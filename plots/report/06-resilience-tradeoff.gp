# Course-report plot. Run through make report-figures from the project root.
set term lua tikz standalone color size 7.0in,2.65in clip
root = system("printf '%s' \"${REPORT_DATA_DIR-}\"")
if (strlen(root)==0) root = "results"
set datafile commentschars "#"
set grid ytics lc rgb '#dddddd'
set border 3
set tics nomirror out font ',8'
set key font ',8' samplen 1 spacing .9 opaque
set style fill solid .80 border -1
set style line 1 lc rgb '#0072B2' lw 1.7 pt 7
set style line 2 lc rgb '#E69F00' lw 1.7 pt 5
set style line 3 lc rgb '#009E73' lw 1.7 pt 9
set style line 4 lc rgb '#CC79A7' lw 1.7 pt 11
set style line 5 lc rgb '#666666' lw 1.7 pt 13
a=root."/74-fleet-resilience.dat"
b=root."/78-fleet-tradeoff.dat"
# Join nominal and stationary arms by the common (budget, defense) index.
array xx[18]
array yy[18]
do for [j=0:17] {
    stats b index 0 using ($1==4*j?$6:1/0) nooutput
    xx[j+1]=STATS_mean
    stats b index 0 using ($1==4*j+1?$2/1000:1/0) nooutput
    yy[j+1]=STATS_mean
}
set print $trade
do for [j=0:5] {
    do for [k=0:2] {
        p=1+j+6*k
        print sprintf("%d %.12g %.12g",j,xx[p],yy[p])
    }
}
unset print
set multiplot layout 1,2
set title '(a) Contested conditions'
set xrange [-.5:4.5]
set xtics ('Stationary' 0,'Shift' 1,'Noise' 2,'Rare' 3,'Alt. agent' 4) rotate by -35 font ',7'
set ylabel 'Unrecovered gain (kUSD)'
set yrange [0:48]
set boxwidth .18
set key top right
plot for [j=0:3] a index 0 using ($1>=4 && int($1)%4==j?int($1/4)-1+(j-1.5)*.19:1/0):($2/1000) with boxes ls (j+1) title sprintf("D%d",j)
set title '(b) Nominal cost vs. contested loss'
set xlabel 'Mean nominal audits'
set xrange [15:105]
set xtics (25,50,75,100) rotate by 0
set ylabel 'Unrecovered gain (kUSD)'
set yrange [0:70]
set key top right
plot $trade using ($1==0?$2:1/0):3 with linespoints ls 5 title 'D0', $trade using ($1==2?$2:1/0):3 with linespoints ls 1 title 'D2', $trade using ($1==4?$2:1/0):3 with linespoints ls 2 title 'Opt. omni', $trade using ($1==5?$2:1/0):3 with linespoints ls 3 title 'Opt. weighted'
unset multiplot
