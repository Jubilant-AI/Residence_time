# required for analysis
import numpy as np
import os

#### Load previous simulation data

orginal_path = os.path.abspath('.')

print(orginal_path)


data = np.load('residence_t_data_filtered.npy')
print('Calculated Residence times are ...')
for resT in data:
    # T = resT*10**9
    T = resT
    # print(f'Residence T = {T:4.2f} ns')
    print(f'Residence T = {T} s')

Q1 = np.percentile(data, 1)
Q3 = np.percentile(data, 99)
IQR = Q3 - Q1

print(f"Q1: {Q1}  Q3: {Q3} IQR: {IQR}\n")
lower_bound = Q1
upper_bound = Q3
print(f"lower_bound: {lower_bound}  upper_bound: {upper_bound}\n")


#residence_in = [i for i in residence_t_data if i not in outliers.tolist()]
residence_in = data[(data >= lower_bound) & (data <= upper_bound)]


# bootstraping to compute 95% CI
def bootstrap_ci(data, num_bootstrap=1000, ci=95):
    means = []
    for _ in range(num_bootstrap):
        sample = np.random.choice(data, size=len(data), replace=True)
        means.append(np.mean(sample))
    lower_bound = np.percentile(means, (100 - ci) / 2)
    upper_bound = np.percentile(means, 100 - (100 - ci) / 2)
    return np.mean(data), lower_bound, upper_bound


mean, lower, upper = bootstrap_ci(residence_in)

print("\n")
print(f"95% CI with bootstrapping..")
print(f"Mean: {mean}")
print(f"lower bound: {lower}")
print(f"upper bound: {upper}")

Q1 = np.percentile(residence_in, 2.5)
Q3 = np.percentile(residence_in, 97.5)

lower_bound = Q1 
upper_bound = Q3 
print("\n")
print(f"95% CI without bootstrapping..")
print(f"Mean: {np.mean(residence_in)}")
print(f"lower_bound: {Q1}")
print(f"upper_bound: {Q3}\n")



