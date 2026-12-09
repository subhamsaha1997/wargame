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
# Read matched nominal audit counts and stationary losses in one pass.
# No dependency on STATS_* variables or plot ranges during preprocessing.
trade_text = system("LC_ALL=C awk '/^# block 1/ {exit} $1 ~ /^[0-9]+$/ && NF >= 21 && $1<72 {j=int($1/4); if ($1%4==0) x[j]=$6; if ($1%4==1) y[j]=$2/1000} END {for (j=0;j<18;j++) if (!(j in x) || !(j in y)) exit 1; for (j=0;j<18;j++) printf \"%.17g %.17g \", x[j], y[j]}' \"${REPORT_DATA_DIR:-results}/78-fleet-tradeoff.dat\"")
if (GPVAL_SYSTEM_ERRNO != 0 || words(trade_text)!=36) {
    exit error "Cannot read matched nominal and contested arms from optional-auditing comparison; check REPORT_DATA_DIR."
}
set print $trade
do for [j=0:5] {
    do for [k=0:2] {
        p=1+j+6*k
        print sprintf("%d %.12g %.12g",j,real(word(trade_text,2*p-1)),real(word(trade_text,2*p)))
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
plot for [j=0:3] a index 0 using ($1>=4 && int($1)%4==j?int($1/4)-1+(j-1.5)*.19:1/0):($2/1000) with boxes ls (j+1) title (j==0?"Binary omnibus":j==1?"Fixed weighted":j==2?"Adaptive weighted":"Protected weighted")
set title '(b) Nominal cost vs. contested loss'
set xlabel 'Mean nominal audits'
set xrange [15:105]
set xtics (25,50,75,100) rotate by 0
set ylabel 'Unrecovered gain (kUSD)'
set yrange [0:70]
set key top right
plot $trade every ::0::2 using 2:3 with linespoints ls 5 title 'Binary omnibus', $trade every ::6::8 using 2:3 with linespoints ls 1 title 'Adaptive weighted', $trade every ::12::14 using 2:3 with linespoints ls 2 title 'Optional omnibus', $trade every ::15::17 using 2:3 with linespoints ls 3 title 'Optional weighted'
unset multiplot
