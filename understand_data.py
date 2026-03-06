#%%
import pandas as pd

dfTS = pd.read_csv("ExampleData/Example_metadata.csv", delimiter=";")
dfTS.head()
# %%
dfTS.head()
# %%
df_DLC = pd.read_csv("ExampleData/CSVinput_newfiles/USSOFT1_1DeepCut_resnet50_Blockcourse1May9shuffle1_1030000.csv", delimiter=";")
df_DLC.isna().sum()
# %%
df_DLC.head()
# %%
df_DLC.dropna()
# %%
