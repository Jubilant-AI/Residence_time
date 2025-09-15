'''
For more details, follow original repo: https://github.com/tiwarylab/SPIB_kinetics/tree/main
'''

import numpy as np
import matplotlib.pyplot as plt
import time
# import importlib.util
from sklearn.cluster import KMeans
from itertools import groupby
import sys
import os
import glob

from scipy.optimize import curve_fit
from scipy.special import factorial
from scipy.stats import poisson
from scipy.stats import expon
from scipy import stats

#### Load previous simulation data

orginal_path = os.path.abspath('.')

print(orginal_path)

data_list_2=[]
data_list_str_2=[]

# Use glob to find all matching files
files = glob.glob('COLVAR*')


print('...Loading...')
for i,j in enumerate(files):
  
    print(f'Simulation {i} Trajectory: {j}')

    locals()['inMetaD{0}'.format(i)] = np.loadtxt(f'{j}')
    data_list_2.append(locals()['inMetaD{0}'.format(i)])
    data_list_str_2.append('inMetaD{0}'.format(i))

# Residence time ---

residence_t_data = []

# Loop over the data points in 'data_list'
for i in range(len(data_list_2)):
    simulation_data = data_list_2[i]
    # Extract the time and bias columns from the simulation data
    time = simulation_data[:,0]
    bias = simulation_data[:,-2]
    # Calculate the time step (dt)
    dt = (time[-1]-time[-2])*1e-12
    k_B = 8.314462
    T = 300
    kbT = k_B*T/1000

    # Calculate the acceleration factor
    acceleration = np.exp(bias/kbT)
    residence_t = acceleration*dt
    residence_t = np.sum(residence_t)
    # Add the calculated residence time to the list of residence time data
    residence_t_data.append(residence_t)

print('Calculated Residence times are ...')
for resT in residence_t_data:
    # T = resT*10**9
    T = resT
    # print(f'Residence T = {T:4.2f} ns')
    print(f'Residence T = {T} s')

np.save('residence_t_data_filtered.npy',residence_t_data)

data = np.load('residence_t_data_filtered.npy')
#Q1 = np.percentile(data, 38)
Q1 = np.percentile(data, 1)
Q3 = np.percentile(data, 99)
IQR = Q3 - Q1

print(f"Q1: {Q1}  Q3: {Q3} IQR: {IQR}\n")
lower_bound = Q1 
upper_bound = Q3 
print(f"lower_bound: {lower_bound}  upper_bound: {upper_bound}\n")

outliers = data[(data < lower_bound) | (data > upper_bound)]
print("Outliers:", outliers)


#residence_in = [i for i in residence_t_data if i not in outliers.tolist()]
residence_in = data[(data >= lower_bound) & (data <= upper_bound)]

print("")
print(residence_in)
#print(residence_t_data)

#@title ### Curve fit util functions
def fit_function(k, lamb):
    return expon.cdf(k, scale=lamb)  # scale parameter is the 1/lambda (rate parameter)

def calculate_fitted_tau(residence_t_data, num_sample=6):
    # Randomly choose values from previously generated data that give p-value>0.05

    p_val = 0.0  # Initialize p_val to ensure the while loop starts

    while p_val <= 0.05:
        # Including extra data
        # data = include_extra_data(residence_t_data, residence_t_data_extra, num_sample)
        data = residence_t_data

        if len(data) < 4:
            raise ValueError("The total number of data set is too small. Include more samples")

        # Preparing data for fitting
        x_min, x_max = np.min(data), np.max(data)
        log_bin = np.logspace(np.log10(x_min), np.log10(x_max), 100)
        count, bins_count = np.histogram(data, bins=log_bin)
        bin_centers = 0.5 * (bins_count[1:] + bins_count[:-1])

        pdf = count / sum(count)
        cdf = np.cumsum(pdf)

        # Fitting the curve
        # parameters, cov_matrix = curve_fit(fit_function, bin_centers, cdf) #  curve_fit tries to guess default values, but this can sometimes cause issues.
        parameters, cov_matrix = curve_fit(fit_function, bin_centers, cdf, p0=[np.mean(data)])

        # Performing KS test
        ks_test = stats.kstest(data,expon.cdf,(0, parameters))
        p_val = ks_test[1]  # Update p_val based on the latest KS test


    return p_val, parameters[0], bin_centers, cdf


num_sample = len(residence_in)

print("")
print(f"sample size: {num_sample}")

#p_val, parameters, bin_centers, cdf = calculate_fitted_tau(residence_t_data,  num_sample)
p_val, parameters, bin_centers, cdf = calculate_fitted_tau(residence_in,  num_sample)
#print(f'Residence time = {parameters*10**9:2.2f} ns')
print(f'Residence time = {parameters:8.6f} s')
#print(f'Residence time = {parameters} s')
print(f'p-value = {p_val:.4f}')

plt.figure(figsize=(5,4))
plt.plot(bin_centers, cdf,'--',label='Simulation cdf',color="dimgray")
plt.xlabel(r'Residence time (s)',fontsize=14)
plt.ylabel('Probability density',fontsize=14)


fit_results = fit_function(bin_centers, parameters)
plt.plot(bin_centers,fit_results,label='Simulation curve fit',color="red")


plt.xscale('log')
plt.legend(fontsize = 12)
residenceT = parameters*10**9
residenceS = residenceT*10**-9
#plt.title(r'Residence T = %6.4f s'%residenceS,fontsize = 14);
plt.title(f'Residence T = {parameters:8.6f} s; p-value = {p_val:.4f}',fontsize = 14);
plt.savefig('Residence.png', dpi=600)




