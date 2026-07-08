import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_data(num_samples=1000):
    np.random.seed(42)
    
    locations = ['North', 'South', 'East', 'West', 'Central']
    tower_types = ['Suspension', 'Tension', 'Transposition', 'Special']
    substation_types = ['AIS', 'GIS', 'Hybrid']
    
    # Generate random start dates within a 2-year range
    start_dates = [datetime(2023, 1, 1) + timedelta(days=int(np.random.uniform(0, 730))) for _ in range(num_samples)]
    # Duration between 6 and 36 months
    durations = np.random.randint(6, 37, num_samples)
    
    data = {
        'budget_cr': np.random.uniform(10, 500, num_samples),
        'location': np.random.choice(locations, num_samples),
        'tower_type': np.random.choice(tower_types, num_samples),
        'substation_type': np.random.choice(substation_types, num_samples),
        'tax_rate': np.random.uniform(0.05, 0.25, num_samples),
        'start_date': start_dates,
        'duration_months': durations
    }
    
    df = pd.DataFrame(data)
    
    location_multiplier = {'North': 1.1, 'South': 1.0, 'East': 1.05, 'West': 0.95, 'Central': 1.0}
    tower_steel = {'Suspension': 50, 'Tension': 80, 'Transposition': 70, 'Special': 120}
    tower_conductor = {'Suspension': 10, 'Tension': 15, 'Transposition': 12, 'Special': 20}
    sub_cement = {'AIS': 500, 'GIS': 800, 'Hybrid': 600}
    sub_transformer = {'AIS': 2, 'GIS': 4, 'Hybrid': 3}
    
    loc_mult = df['location'].map(location_multiplier)
    
    scale = df['budget_cr'] / 10.0
    
    df['steel_tons'] = scale * df['tower_type'].map(tower_steel) * loc_mult
    df['steel_tons'] += np.random.normal(0, df['steel_tons'].std() * 0.1, num_samples)
    
    df['cement_m3'] = scale * df['substation_type'].map(sub_cement) * loc_mult
    df['cement_m3'] += np.random.normal(0, df['cement_m3'].std() * 0.1, num_samples)
    
    df['conductors_km'] = scale * df['tower_type'].map(tower_conductor) * loc_mult
    df['conductors_km'] += np.random.normal(0, df['conductors_km'].std() * 0.1, num_samples)
    
    df['transformers_count'] = np.round(scale * df['substation_type'].map(sub_transformer) * loc_mult * 0.1)
    df['transformers_count'] = df['transformers_count'].clip(lower=1)
    
    # Introduce some intentional missing values/anomalies for data validation testing
    # 2% missing budget
    missing_idx = np.random.choice(num_samples, int(num_samples * 0.02), replace=False)
    df.loc[missing_idx, 'budget_cr'] = np.nan
    
    # Save to data/raw
    os.makedirs('data/raw', exist_ok=True)
    df.to_csv('data/raw/mock_data.csv', index=False)
    print("Mock data generated at 'data/raw/mock_data.csv'")

if __name__ == "__main__":
    generate_data()
