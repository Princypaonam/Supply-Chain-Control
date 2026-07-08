import pandas as pd
import numpy as np

def clean_and_validate(df):
    """
    Cleans training data by filling missing values, removing outliers,
    and dropping duplicates.
    """
    # 1. Drop obvious exact duplicates
    df = df.drop_duplicates()
    
    # 2. Handle missing numericals with median
    if df['budget_cr'].isnull().any():
        df['budget_cr'] = df['budget_cr'].fillna(df['budget_cr'].median())
    
    if df['tax_rate'].isnull().any():
        df['tax_rate'] = df['tax_rate'].fillna(df['tax_rate'].median())

    # 3. Handle outliers using IQR on the targets
    targets = ['steel_tons', 'cement_m3', 'conductors_km', 'transformers_count']
    for col in targets:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        upper_bound = Q3 + 1.5 * IQR
        lower_bound = max(0, Q1 - 1.5 * IQR) # Can't have negative materials
        
        # Cap outliers
        df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)
        
    return df
