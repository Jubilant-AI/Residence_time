import numpy as np
import os
l = np.loadtxt('cluster_labels.txt')

classes = np.unique(l)

for j in classes:
    c=0
    print('cluster %d:'%j)
    for i in range(len(l)):
        if l[i] == j:
            c += 1
            print(i+1,end=', ')
    print(' ')
    if c > 7: 
        os.chdir(f"cluster_{int(j)}")
        os.system("python3 ../residence_time.py")
        os.chdir("../")
