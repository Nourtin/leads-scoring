from data_processing import load_and_clean_data

df = load_and_clean_data()
print(sorted(set(df['profession'].unique())))
print([repr(x) for x in sorted(set(df['profession'].unique()))])
