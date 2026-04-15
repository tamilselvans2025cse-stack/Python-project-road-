import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

def generate_data():
    states = ['Maharashtra', 'Tamil Nadu', 'Uttar Pradesh', 'Karnataka', 'Gujarat', 'Rajasthan', 'Madhya Pradesh', 'West Bengal', 'Andhra Pradesh', 'Kerala']
    road_types = ['National Highway', 'State Highway', 'District Road', 'Rural Road']
    conditions = ['Excellent', 'Good', 'Fair', 'Poor', 'Very Poor']
    
    data = []
    start_date = datetime(2018, 1, 1)
    
    for _ in range(2000):
        state = random.choice(states)
        road_type = random.choice(road_types)
        condition = random.choice(conditions)
        
        # Logic: Poor conditions lead to higher accident probability
        base_accidents = {'Excellent': 1, 'Good': 2, 'Fair': 5, 'Poor': 10, 'Very Poor': 15}
        accident_count = base_accidents[condition] + random.randint(0, 5)
        
        # Maintenance frequency (times per year)
        maintenance_freq = {'Excellent': 4, 'Good': 3, 'Fair': 2, 'Poor': 1, 'Very Poor': 0}[condition]
        
        date = start_date + timedelta(days=random.randint(0, 365*5))
        
        data.append({
            'state': state,
            'road_type': road_type,
            'condition': condition,
            'accident_count': accident_count,
            'maintenance_frequency': maintenance_freq,
            'date': date.strftime('%Y-%m-%d'),
            'year': date.year,
            'severity_index': round(random.uniform(1.0, 10.0), 2)
        })
        
    df = pd.DataFrame(data)
    df.to_csv('road_data.csv', index=False)
    print("Synthetic data generated: road_data.csv")

if __name__ == "__main__":
    generate_data()
