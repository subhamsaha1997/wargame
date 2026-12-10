set term lua tikz standalone color size 8in,5.4in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = 'results/learning-followup/94-fleet-targeted-learning.dat'
set datafile commentschars '#'
set grid ytics lc rgb '#dddddd'
set style fill solid .75 border -1
set boxwidth .19
set xrange [-.5:5.5]
set xtics ('Uniform' 0,'Binary' 1,'Adaptive' 2,'Uniform' 3,'Binary' 4,'Adaptive' 5) rotate by -35 font ',8'
set key font ',8' samplen 1
color(i)=i==0?'#777777':i==1?'#0072B2':i==2?'#009E73':'#CC79A7'
name(i)=i==0?'Tracking':i==1?'Empirical':i==2?'Private Bayesian':'Public-wind Bayesian'
set arrow 1 from 2.5,graph 0 to 2.5,graph 1 nohead dt 2 lc rgb '#777777'
set label 1 '125 MW' at 1,graph .97 center front font ',8'
set label 2 '175 MW' at 4,graph .97 center front font ',8'
set multiplot layout 2,2
set ylabel 'Mean CRPS (MW)'
set yrange [0:50]
set key top left
plot for [i=0:3] datafile index i using (($2==125?0:3)+$3+(i-1.5)*.2):5 with boxes lc rgb color(i) title name(i)
unset key
set ylabel 'Violation rate (\%)'
set yrange [0:30]
plot for [i=0:3] datafile index i using (($2==125?0:3)+$3+(i-1.5)*.2):($6*100) with boxes lc rgb color(i) notitle
set ylabel 'Net settlement (USD/window)'
set yrange [0:6500]
plot for [i=0:3] datafile index i using (($2==125?0:3)+$3+(i-1.5)*.2):10 with boxes lc rgb color(i) notitle
set ylabel 'Unrecovered gain (USD/window)'
set yrange [0:310]
plot for [i=0:3] datafile index i using (($2==125?0:3)+$3+(i-1.5)*.2):9 with boxes lc rgb color(i) notitle
unset multiplot
