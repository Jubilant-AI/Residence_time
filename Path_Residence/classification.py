import numpy as np
import matplotlib.pyplot as plt
import kmedoids

import glob
import os
import sys

# Use glob to find all matching files
files = glob.glob('paths/*')




distmatrix = np.loadtxt('dtw_ndim_distance_matrix.dat')

Nmedoids = int(sys.argv[1])

print(Nmedoids)
c = kmedoids.fasterpam(distmatrix, medoids=Nmedoids)
labels = c.labels

med_idx = c.medoids

np.savetxt('cluster_labels.txt',labels,'%d')


with open('cluster_assign.txt', 'w') as file:
    for i,j in zip(files,c.labels):
        file.write(f"{i}, {j}\n")
        k = i.split('/')[1]
        l = i.split('_')[-1]
        print(k)
        os.system('mkdir -p cluster_%d'%j)
        os.system(f'cp ../iMeta_{l}/iMeta_{l}_merge.xtc cluster_{j}')
        os.system(f"cp ../iMeta_{l}/{k} cluster_{j} ")




cluster_list = [[] for i in range(Nmedoids)]

for i in range(len(labels)):
        index = i+1
        cluster_list[labels[i]].append(index)


for i in range(Nmedoids):
    print(int(med_idx[i]+1),': ',cluster_list[i])
        
