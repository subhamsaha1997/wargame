set term lua tikz standalone color size 8.2in,7.2in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/63-five-farm-application.dat"
set datafile commentschars "#"
set datafile missing "NaN"
stats datafile index 3 using (abs($3)) nooutput
Cmax = STATS_max
if (Cmax <= 0) Cmax = 1
set key font ',8' samplen 1 opaque
set grid ytics
set multiplot layout 3,2 rowsfirst

# A. Price and focal counterfactual loading, selected illustrative day.
set title '(a) Operating conditions: WIND2'
set xrange [1:24]
set xtics (1,6,12,18,24)
set xlabel 'Hour'
set ylabel 'Price (USD/MWh)'
set yrange [*:*]
set y2label 'Claims (MW)'
set y2tics
set y2range [0:*]
set key top left
plot datafile index 2 using 1:2 with linespoints pt 7 ps .35 lw 1.3 lc rgb '#386cb0' title 'Price', \
     '' index 2 using 1:3 axes x1y2 with lines lw 1.5 lc rgb '#e08214' title 'Total claims', \
     '' index 2 using 1:4 axes x1y2 with lines dt 2 lc rgb '#555555' title 'Export limit'
unset y2tics
unset y2label
set y2range [*:*]

# B. Signed local incentives in the same 24-hour example.
set title '(b) Direction of profitable misreporting'
set xrange [.5:24.5]
set yrange [.5:5.5]
set ytics ('WIND1' 1,'WIND2' 2,'WIND3' 3,'WIND4' 4,'WIND5' 5)
set ylabel ''
set xlabel 'Hour'
set palette defined (-1 '#4575b4', 0 '#ffffff', 1 '#d73027')
set cbrange [-Cmax:Cmax]
set cblabel 'Signed weight (USD/MWh)' font ',8'
set colorbox
unset grid
unset key
plot datafile index 3 using 1:2:3 with image
unset colorbox
unset cblabel
set grid ytics
set ytics autofreq

# C. Same nominal false-alarm budget, with unscreened gain for context.
set title '(c) Economic value of screening'
set autoscale x
set yrange [0:*]
set xlabel 'Wind farm'
set ylabel 'Mean exact evasion (USD/window)'
set style data histograms
set style histogram clustered gap 1
set style fill solid .75 border -1
set boxwidth .85
set xtics nomirror
set key top left
plot datafile index 4 using 2:xtic(sprintf('WIND%d',int($1))) lc rgb '#386cb0' title 'Aligned union', \
     '' index 4 using 4 lc rgb '#1b9e77' title 'Omnibus', \
     '' index 4 using 9 lc rgb '#aaaaaa' title 'No screen'
set style data points
set xtics autofreq

# D. True and proxy weights at the two evaluated noise levels.
set title '(d) Cost of imperfect gain weights'
set xlabel 'Reference error SD (MW)'
set ylabel 'Mean exact evasion (USD/window)'
set xrange [.5:5.5]
set xtics (1,5)
set yrange [0:*]
set key top left
plot datafile index 5 using 1:2 with linespoints pt 7 ps .7 lw 1.5 lc rgb '#386cb0' title 'True weights', \
     '' index 5 using 1:3 with linespoints pt 5 ps .7 lw 1.5 lc rgb '#e08214' title 'Previous-hour proxy'

# E. Only count suppression when both tails exist; show absent tails separately.
set title '(e) Availability of opposite-tail masking'
set xdata time
set timefmt '%Y-%m-%d'
set format x '%d'
set xrange ['2025-04-10':'2025-05-01']
set xtics 4*86400
set xlabel 'Date (April 2025)'
set ylabel 'Attainable score shift (SD)'
set yrange [-.6:*]
set key top right
plot datafile index 6 using 1:($5>0?$2:1/0):3:4 with yerrorbars pt 7 ps .7 lc rgb '#386cb0' title 'Both tails present', \
     '' index 6 using 1:($6>0?0:1/0) with points pt 2 ps .8 lc rgb '#777777' title 'No withholding tail', \
     '' index 6 using 1:($7>0?0:1/0) with points pt 4 ps .8 lc rgb '#e08214' title 'No overstatement gain', \
     3 with lines dt 2 lc rgb '#aaaaaa' notitle
unset xdata
set format x '%g'

# F. Monetary consequences, not overlapping normalized fine bounds.
set title '(f) Monetary enforcement burden'
set autoscale x
set yrange [0:*]
set xtics autofreq
set xlabel 'Wind farm'
set ylabel 'Mean fixed fine (USD/window)'
set style data histograms
set style histogram clustered gap 1
set style fill solid .75 border -1
set boxwidth .65
unset key
plot datafile index 4 using 8:xtic(sprintf('WIND%d',int($1))) lc rgb '#386cb0' notitle
unset multiplot
