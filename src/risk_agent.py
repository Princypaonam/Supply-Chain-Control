def analyze_risks_and_explain(inputs, totals, metrics):
    """
    Generates risk scores, explanations, and procurement suggestions.
    """
    risks = {
        'shortage_risk': 'Low',
        'delay_risk': 'Low',
        'budget_risk': 'Low',
        'overstock_risk': 'Low'
    }
    
    explanations = []
    suggestions = []
    
    budget_cr = inputs['budget_cr']
    duration_months = inputs['duration_months']
    tax_rate = inputs['tax_rate']
    tower = inputs['tower_type']
    substation = inputs['substation_type']
    
    # --- Explanations (XAI) ---
    if tower == 'Special':
        explanations.append("Steel and Conductor demands are elevated due to the highly customized 'Special' tower configuration.")
    elif tower == 'Tension':
        explanations.append("Higher steel requirements predicted for heavy-duty Tension towers.")
        
    if substation == 'GIS':
        explanations.append("Cement demand and Transformer counts are significantly higher to support Gas Insulated Substation (GIS) infrastructure.")
        
    if tax_rate > 0.18:
        explanations.append(f"A high tax rate of {tax_rate*100}% will severely impact landed procurement costs.")
        
    # --- Risk Prediction ---
    # Budget Risk
    if budget_cr < 50 and tower == 'Special':
        risks['budget_risk'] = 'High'
        explanations.append("High risk of Budget Overrun: The selected budget is likely insufficient for expensive 'Special' towers.")
    elif tax_rate >= 0.20:
        risks['budget_risk'] = 'Medium'
        
    # Shortage Risk
    if duration_months < 12 and totals['transformers_count'] > 5:
        risks['shortage_risk'] = 'High'
        explanations.append("High risk of Material Shortage: Procurement timeline is too aggressive for the required number of transformers.")
        
    # Delay Risk
    if inputs['location'] in ['North', 'East'] and duration_months > 24:
        risks['delay_risk'] = 'Medium'
        explanations.append(f"Medium risk of Delays: Historically, long-term projects in the {inputs['location']} face severe weather/logistical delays.")
        
    # --- Procurement Suggestions ---
    if metrics['transformers_count']['lead_time_days'] >= 60:
        suggestions.append("⚠️ Order Transformers immediately upon project kickoff due to severe 60+ day manufacturing lead times.")
        
    if metrics['cement_m3']['eoq'] > totals['cement_m3'] * 0.5:
        suggestions.append("💡 Delay bulk Cement purchases. Your EOQ is very large; split orders to avoid spoilage and high early holding costs.")
        risks['overstock_risk'] = 'Medium'
        
    if metrics['steel_tons']['safety_stock'] > 100:
        suggestions.append(f"📊 Maintain at least {metrics['steel_tons']['safety_stock']} tons of Steel as safety stock to prevent foundation delays.")

    # Default fallback explanation
    if not explanations:
        explanations.append("Demand forecast is within standard historical parameters for this budget and duration.")
        
    if not suggestions:
        suggestions.append("Procure materials according to standard EOQ schedules.")

    return {
        'risks': risks,
        'explanation': " ".join(explanations),
        'suggestions': suggestions
    }
