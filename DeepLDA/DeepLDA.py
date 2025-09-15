##-- For better understanding of training: https://mlcolvar.readthedocs.io/en/latest/notebooks/tutorials/cvs_DeepLDA.html --##
import os
import torch
import lightning
import numpy as np
import matplotlib.pyplot as plt
from mlcolvar.utils.io import create_dataset_from_files
from mlcolvar.data import DictModule
from mlcolvar.cvs import DeepLDA
from lightning.pytorch.callbacks.early_stopping import EarlyStopping
from mlcolvar.utils.trainer import MetricsCallback
import sys

filenames = [ "comp.dat",
              "sep.dat" ]


n_states = len(filenames)

# load dataset
dataset, df = create_dataset_from_files(filenames,
                                        filter_args={'regex':'d' }, # select distances between heavy atoms
                                        create_labels=True,
                                        return_dataframe=True,
                                        )

datamodule = DictModule(dataset,lengths=[0.8,0.2])
print(dataset["data"])
descriptors_names = df.filter(regex='d').columns.values

fig,axs = plt.subplots(4,10,figsize=(20,10),sharey=True)

for ax,desc in zip(axs.flatten(),descriptors_names):
    df.pivot(columns='labels')[desc].plot.hist(bins=50,alpha=0.5,ax=ax,legend=False)
    ax.set_title(desc)

plt.tight_layout()
plt.savefig("Features_hist.png")

# ### Train DeepLDA
# Define CV

n_input           = dataset['data'].shape[-1]
nodes             = [n_input,int(sys.argv[1]),int(sys.argv[1]),2]
# MODEL
model = DeepLDA(nodes, n_states=n_states)



model


# Define trainer and fit
# define callbacks
metrics = MetricsCallback()
early_stopping = EarlyStopping(monitor="valid_loss", min_delta=0.1, patience=50)

# define trainer
trainer = lightning.Trainer(callbacks=[metrics, early_stopping],
                     max_epochs=None, logger=None, enable_checkpointing=False)

# fit
trainer.fit( model, datamodule )


from mlcolvar.utils.plot import plot_metrics

ax = plot_metrics(metrics.metrics,
                  keys=[x for x in  metrics.metrics.keys() if 'eigval' in x and 'epoch' in x],#['train_loss_epoch','valid_loss'],
                  yscale='linear')
plt.savefig("learning_curves.png")


# #### Analysis of the CV
# evaluate cv on training set and append to dataframe
X = dataset[:]['data']
model.eval()
with torch.no_grad():
    s = model(torch.Tensor(X)).numpy()

n_components = n_states-1

for i in range(n_components):
    df[f'CV{i}'] = s[:,i]


fig,axs = plt.subplots(1,n_components,figsize=(5*n_components,4))
if n_components == 1:
    axs = [axs]

for i,ax in enumerate(axs):
    ax.hist(s[:,i],bins=100)
    ax.set_xlabel(f'CV {i}')
    ax.set_ylabel('Histogram')
plt.savefig("lda_separation.png")

# Export model
fake_input = dataset["data"][0].unsqueeze(0)

model_name_withTRACE = "withTRACE"
mod = torch.jit.trace(model, fake_input)
mod.save(model_name_withTRACE+".pt")
print("@@ model exported as:",model_name_withTRACE+".pt")
