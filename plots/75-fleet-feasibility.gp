set term lua tikz standalone color size 8in,3.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/75-fleet-feasibility.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set multiplot layout 1,2
set xlabel 'Audit budget'
set xtics (50,100,150)
set ylabel 'Certified fraction of windows'
set yrange [0:1.05]
set key bottom right
plot for [f=0:2] datafile index 0 using ((int($1/6)==f && int($1)%2==1)?50+50*(int($1/2)%3):1/0):12 with linespoints lw 2 title sprintf('Fine %d',600*2**f)
set ylabel 'Unrecovered gain (USD)'
set autoscale y
set key top right
plot for [f=0:2] datafile index 0 using ((int($1/6)==f && int($1)%2==1)?50+50*(int($1/2)%3):1/0):2 with linespoints lw 2 title sprintf('Fine %d',600*2**f)
unset multiplot
