set term lua tikz standalone color size 8in,3.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/78-fleet-tradeoff.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set xlabel 'Nominal audits (mean per episode)'
set ylabel 'Contested unrecovered gain (USD)'
set key top right
array xx[18]
array yy[18]
do for [j=0:17] {
  stats datafile index 0 using (($1==4*j)?$6:1/0) nooutput
  xx[j+1]=STATS_mean
  stats datafile index 0 using (($1==4*j+1)?$2:1/0) nooutput
  yy[j+1]=STATS_mean
}
set print $TRADE
do for [j=0:5] {
  do for [b=0:2] {
    k=1+j+6*b
    print sprintf("%d %g %g",j,xx[k],yy[k])
  }
}
unset print
plot for [j=0:5] $TRADE using (($1==j)?$2:1/0):3 with linespoints lw 1.5 title (j==0?"Binary omnibus":j==1?"Fixed weighted":j==2?"Adaptive weighted":j==3?"Protected weighted":j==4?"Optional omnibus":"Optional weighted")
