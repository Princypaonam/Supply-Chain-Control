import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error
import joblib
import os
from data_validation import clean_and_validate

def train_and_save_model():
    data_path = 'data/raw/mock_data.csv'
    if not os.path.exists(data_path):
        print(f"Data file not found at {data_path}. Please run generate_mock_data.py first.")
        return
        
    df = pd.read_csv(data_path)
    
    # Run data validation and cleanup
    df = clean_and_validate(df)
    
    targets = ['steel_tons', 'cement_m3', 'conductors_km', 'transformers_count']
    # We drop start_date for training, but keep duration_months
    X = df.drop(columns=targets + ['start_date'])
    y = df[targets]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    categorical_features = ['location', 'tower_type', 'substation_type']
    numeric_features = ['budget_cr', 'tax_rate', 'duration_months']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', 'passthrough', numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ])
        
    model = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    
    print("Training model for specific materials with timeline context...")
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    
    print("Model trained successfully. Evaluation metrics:")
    for i, target in enumerate(targets):
        mae = mean_absolute_error(y_test.iloc[:, i], y_pred[:, i])
        print(f" - {target} MAE: {mae:.2f}")
    
    os.makedirs('models', exist_ok=True)
    joblib.dump(model, 'models/material_forecasting_model.pkl')
    print("Model saved at 'models/material_forecasting_model.pkl'")

if __name__ == "__main__":
    train_and_save_model()
