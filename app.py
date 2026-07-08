import streamlit as st
import pandas as pd
import joblib
import os

# Set page configuration
st.set_page_config(page_title="POWERGRID Material Forecasting", layout="wide", page_icon="⚡")

@st.cache_resource
def load_model():
    model_path = 'models/material_forecasting_model.pkl'
    if os.path.exists(model_path):
        return joblib.load(model_path)
    else:
        return None

def main():
    st.title("⚡ Supply Chain Demand Forecasting")
    st.markdown("Predict the **Overall Material Index** for infrastructure projects based on key project parameters.")
    
    model = load_model()
    
    if model is None:
        st.warning("⚠️ Model not found! Please ensure you have generated data and trained the model.")
        return
        
    # Create layout with two columns
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Project Details")
        budget_cr = st.number_input("Project Budget (in Crores)", min_value=1.0, max_value=2000.0, value=100.0, step=10.0)
        location = st.selectbox("Geographic Location", ['North', 'South', 'East', 'West', 'Central'])
        tax_rate = st.slider("Tax Rate (%)", min_value=0.0, max_value=50.0, value=18.0, step=1.0) / 100.0
        
    with col2:
        st.subheader("Technical Specifications")
        tower_type = st.selectbox("Tower Type", ['Suspension', 'Tension', 'Transposition', 'Special'])
        substation_type = st.selectbox("Sub-station Type", ['AIS', 'GIS', 'Hybrid'])
        
    st.markdown("---")
    
    if st.button("Forecast Material Demand", type="primary"):
        # Prepare input data
        input_data = pd.DataFrame({
            'budget_cr': [budget_cr],
            'location': [location],
            'tower_type': [tower_type],
            'substation_type': [substation_type],
            'tax_rate': [tax_rate]
        })
        
        # Make prediction
        prediction = model.predict(input_data)[0]
        
        # Display result
        st.success("Forecast Generated Successfully!")
        st.metric(label="Predicted Overall Material Index", value=f"{prediction:,.2f}")
        
        st.info("💡 The Overall Material Index is a composite metric indicating the volume and scale of materials required for this project configuration.")

if __name__ == "__main__":
    main()
