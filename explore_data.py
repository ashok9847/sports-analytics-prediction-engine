import pandas as pd
import numpy as np
import os

print("Football Data:")
df_foot = pd.read_csv("football/epl_final.csv")
print(df_foot.head())

print("\nCricket Data:")
df_cric = pd.read_csv("cricket/twt.csv")
print(df_cric.head())

print("\nBasketball Data:")
df_bball = pd.read_csv("basketball/Player Totals.csv")
print(df_bball.head())

print("\nF1 Data:")
df_f1 = pd.read_csv("f1/results.csv")
print(df_f1.head())
