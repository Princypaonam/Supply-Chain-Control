from datetime import timedelta
import calendar
import math

def calculate_temporal_distribution(start_date, duration_months, total_quantities):
    """
    Distributes total quantities over the project duration based on typical
    infrastructure phasing (S-curves) and aggregates into time buckets.
    """
    # 1. Calculate phases
    total_days = int(duration_months * 30.44) # Average days in a month
    end_date = start_date + timedelta(days=total_days)
    
    # Phase durations (Early, Mid, Late)
    early_days = total_days // 3
    mid_days = total_days // 3
    
    # Distribution logic per material across Early, Mid, Late phases
    dist_logic = {
        'steel_tons': [0.5, 0.4, 0.1],
        'cement_m3': [0.6, 0.3, 0.1],
        'conductors_km': [0.1, 0.6, 0.3],
        'transformers_count': [0.0, 0.2, 0.8]
    }
    
    # 2. Distribute daily
    daily_schedule = []
    current_date = start_date
    for day in range(total_days):
        if day < early_days:
            phase_idx = 0
            phase_len = early_days
        elif day < early_days + mid_days:
            phase_idx = 1
            phase_len = mid_days
        else:
            phase_idx = 2
            phase_len = total_days - (early_days + mid_days)
            
        daily_req = {}
        for mat, total in total_quantities.items():
            # Amount for this phase divided by days in this phase
            phase_amount = total * dist_logic[mat][phase_idx]
            daily_req[mat] = phase_amount / phase_len
            
        daily_req['date'] = current_date
        daily_schedule.append(daily_req)
        current_date += timedelta(days=1)
        
    # 3. Aggregate into Buckets
    buckets = {
        'weekly': {},
        'monthly': {},
        'quarterly': {},
        'yearly': {}
    }
    
    for day_data in daily_schedule:
        d = day_data['date']
        
        # Keys
        w_key = f"{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"
        m_key = f"{d.year}-{d.month:02d}"
        q_key = f"{d.year}-Q{(d.month-1)//3 + 1}"
        y_key = str(d.year)
        
        for key, bucket in [(w_key, buckets['weekly']), (m_key, buckets['monthly']), 
                            (q_key, buckets['quarterly']), (y_key, buckets['yearly'])]:
            if key not in bucket:
                bucket[key] = {m: 0 for m in total_quantities.keys()}
            
            for mat in total_quantities.keys():
                bucket[key][mat] += day_data[mat]
                
    # Format for JSON response
    def format_bucket(bucket_dict):
        formatted = []
        for period, data in sorted(bucket_dict.items()):
            row = {'period': period}
            for k, v in data.items():
                row[k] = round(v, 2)
            formatted.append(row)
        return formatted

    return {
        'weekly': format_bucket(buckets['weekly']),
        'monthly': format_bucket(buckets['monthly']),
        'quarterly': format_bucket(buckets['quarterly']),
        'yearly': format_bucket(buckets['yearly'])
    }
