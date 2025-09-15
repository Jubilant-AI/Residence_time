sed -e '1d' $1 > temp.dat
file="temp.dat"

awk '{
    val = $NF;
    sum += val;
    sumsq += val^2;

    vale = $(NF-1);
    sume += vale;
    sumsqe += vale^2;
    n++;
}
END {
    mean = sum / n;
    stddev = sqrt(sumsq / n - mean^2);
    o = stddev / 2;
    print "Standard Deviation for coor:", stddev;
    print "Standard Deviation/2:", o;

    mean = sume / n;
    stddev = sqrt(sumsqe / n - mean^2);
    o = stddev / 2;
    print "Standard Deviation for LDA:", stddev;
    print "Standard Deviation/2:", o;
}' $file


