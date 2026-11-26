import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')
import sheryanalysis as sh

df = pd.read_csv('heart.csv')
print(df)

# EDA

print(df.shape)
print(df.info())
print(df.duplicated().sum())
df = df.drop_duplicates()
print(df.duplicated().sum())
print(df.isnull().sum())
def plotting(var,num):
    plt.subplot(2,2,num)
    sns.histplot(df[var],kde=True)
plotting('age',1)
plotting('restecg',2)
plotting('chol',3)
plotting('trestbps',4)
plt.tight_layout()
sh.analyze(df)