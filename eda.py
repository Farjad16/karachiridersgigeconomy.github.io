import pandas as pd

df = pd.read_excel('e:/SurveyNo2/Quantitative Data.xlsx')

with open('e:/SurveyNo2/eda_summary.txt', 'w', encoding='utf-8') as f:
    f.write("=== DATA SHAPE ===\n")
    f.write(f"{df.shape}\n\n")
    f.write("=== COLUMNS ===\n")
    for i, col in enumerate(df.columns):
        f.write(f"{i}: {col}\n")
    
    f.write("\n=== MISSING VALUES ===\n")
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    for col, val in missing.items():
        f.write(f"{col}: {val} missing\n")
        
    f.write("\n=== DESCRIPTIVE STATS ===\n")
    f.write(df.describe(include='all').to_string())
