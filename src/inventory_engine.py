import math

def calculate_inventory_metrics(total_quantities, duration_months):
    """
    Calculates standard supply chain inventory metrics.
    """
    # Assumptions
    working_days_per_month = 20
    total_working_days = duration_months * working_days_per_month
    
    # Lead times (in days)
    lead_times = {
        'steel_tons': 14,
        'cement_m3': 7,
        'conductors_km': 21,
        'transformers_count': 60
    }
    
    # Ordering cost (Fixed cost per order in INR)
    ordering_costs = {
        'steel_tons': 5000,
        'cement_m3': 2000,
        'conductors_km': 10000,
        'transformers_count': 50000
    }
    
    # Holding cost per unit per year (INR)
    holding_costs = {
        'steel_tons': 6000,    # 10% of 60k
        'cement_m3': 400,      # 10% of 4k
        'conductors_km': 15000, # 10% of 150k
        'transformers_count': 250000 # 10% of 2.5m
    }
    
    metrics = {}
    
    for mat, total in total_quantities.items():
        if total <= 0:
            metrics[mat] = {'eoq': 0, 'rop': 0, 'safety_stock': 0, 'avg_daily_demand': 0}
            continue
            
        avg_daily_demand = total / total_working_days
        # Mock variance (max daily demand is 1.5x average)
        max_daily_demand = avg_daily_demand * 1.5
        max_lead_time = lead_times[mat] * 1.2 # 20% delay variance
        
        # Safety Stock = (Max Daily * Max Lead Time) - (Avg Daily * Normal Lead Time)
        safety_stock = (max_daily_demand * max_lead_time) - (avg_daily_demand * lead_times[mat])
        safety_stock = max(0, safety_stock)
        
        # ROP = (Avg Daily * Lead Time) + Safety Stock
        rop = (avg_daily_demand * lead_times[mat]) + safety_stock
        
        # EOQ = sqrt((2 * Total * Ordering Cost) / Holding Cost)
        # Scale holding cost to project duration if duration < 1 year
        duration_years = duration_months / 12.0
        adjusted_holding_cost = holding_costs[mat] * duration_years
        if adjusted_holding_cost > 0:
            eoq = math.sqrt((2 * total * ordering_costs[mat]) / adjusted_holding_cost)
        else:
            eoq = total
            
        metrics[mat] = {
            'avg_daily_demand': round(avg_daily_demand, 2),
            'safety_stock': round(safety_stock, 2),
            'rop': round(rop, 2),
            'eoq': round(eoq, 2),
            'lead_time_days': lead_times[mat]
        }
        
    return metrics
