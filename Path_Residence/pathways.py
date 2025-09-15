from dtaidistance import dtw_ndim
#import kmedoids
import numpy as np
import matplotlib.pyplot as plt
import sys
import glob

# Use glob to find all matching files
files = glob.glob('paths/*')
#files = files[:36]

paths = []

cc = 0
for trajfile in files:
    print(trajfile)
    l = np.loadtxt(trajfile)
    cc += 1
    #print(cc,l.shape,trajfile)
    try :
        paths.append(l[::100,:])
        print(cc,l.shape,trajfile)
    except :
        pass

#distmatrix = dtw_ndim.distance_matrix_fast(s=paths,ndim=47)
distmatrix = dtw_ndim.distance_matrix_fast(s=paths,ndim=int(sys.argv[1]))

np.savetxt('dtw_ndim_distance_matrix.dat',distmatrix,fmt='%0.4f')
