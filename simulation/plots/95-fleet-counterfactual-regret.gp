set term lua tikz standalone color size 8in,5.1in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = 'results/learning-followup/95-fleet-counterfactual-regret.dat'
set datafile commentschars '#'
set grid ytics lc rgb '#dddddd'
set xlabel 'Mean CRPS (MW)'
set ylabel 'Greedy stage regret (USD/owner)'
set xrange [0:40]
set yrange [0:20]
set key font ',8'
name(i)=i==0?'Tracking':i==1?'Empirical':'Private Bayesian'
color(i)=i==0?'#777777':i==1?'#0072B2':'#009E73'
set multiplot layout 2,2
# Same scales across panels; original plug-in objective only.
do for [j=0:3] {
    set title sprintf('%d MW, %s',j<2?125:175,j%2==0?'Binary omnibus':'Adaptive weighted')
    if (j>0) unset key
    plot for [i=0:2] datafile index (3*j+i) every ::0::0 using 6:8 with points pt (5+2*i) ps 1.4 lc rgb color(i) title name(i)
}
unset multiplot
