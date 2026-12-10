set term lua tikz standalone color size 8in,5.9in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = 'results/learning-followup/93-fleet-information.dat'
set datafile commentschars '#'
set grid ytics lc rgb '#dddddd'
set key font ',8' samplen 1
set style line 1 lc rgb '#777777' lw 1.5 pt 7
set style line 2 lc rgb '#0072B2' lw 1.5 pt 5
set style line 3 lc rgb '#E69F00' lw 1.5 pt 9 dt 2
set style line 4 lc rgb '#56B4E9' lw 1.5 pt 4 dt 3
set style line 5 lc rgb '#009E73' lw 1.5 pt 11
set style line 6 lc rgb '#CC79A7' lw 1.5 pt 13
name(i)=i==0?'Rival tracking':i==1?'Empirical prediction':i==2?'Frozen structured prior':i==3?'Unconditioned Bayesian':i==4?'Private Bayesian':'Public-wind Bayesian'
# Each predictor block contains five capacities in increasing order.
# The final row is the matched 200 MW case.
set print $pit
do for [i=0:5] {
    do for [b=0:9] {
        stats datafile index i every ::4::4 using (column(8+b)) nooutput
        print (0.05+0.1*b), (100*STATS_mean)
    }
    print ""
    print ""
}
set print
set multiplot layout 2,2
set xlabel 'Censored observations (\%)'
set ylabel 'Mean CRPS (MW)'
set xrange [0:100]
set yrange [0:42]
set key top left
plot for [i=0:5] datafile index i using ($3*100):4 with linespoints ls (i+1) title name(i)
set ylabel '90\% interval width (MW)'
set yrange [0:190]
unset key
plot for [i=0:5] datafile index i using ($3*100):7 with linespoints ls (i+1) notitle
set ylabel '90\% interval coverage (\%)'
set yrange [0:105]
plot 90 lc rgb '#333333' dt 2 notitle, for [i=0:5] datafile index i using ($3*100):($6*100) with linespoints ls (i+1) notitle
set xlabel 'Randomized PIT (200 MW)'
set ylabel 'Bin frequency (\%)'
set xrange [0:1]
set yrange [0:50]
plot 10 lc rgb '#333333' dt 2 notitle, for [i=0:5] $pit index i using 1:2 with linespoints ls (i+1) notitle
unset multiplot
