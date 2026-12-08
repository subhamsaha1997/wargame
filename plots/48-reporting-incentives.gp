set term lua tikz standalone color size 6.5in,4.4in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/48-reporting-incentives.dat"
set datafile commentschars "#"
set grid ytics
set key font ',7' samplen 1 opaque
set multiplot layout 2,2
set xlabel 'Report deviation (MW)'
set ylabel 'Gain (modeled USD)'
set xzeroaxis
do for [k=0:3] {
    set title sprintf("%s, %s margin", k>=2 ? "Congested" : "Uncongested", k%2==1 ? "positive" : "negative")
    if (k==0) { set key top left } else { unset key }
    plot datafile index 1 using ($1==k?$3:1/0):4 with lines lw 1.5 title 'Exact', \
         '' index 1 using ($1==k?$3:1/0):5 with lines dt 2 lw 1.5 title 'Signed local', \
         '' index 1 using ($1==k?$3:1/0):6 with lines dt 3 lw 1.5 title 'Truncated directional'
}
unset multiplot
