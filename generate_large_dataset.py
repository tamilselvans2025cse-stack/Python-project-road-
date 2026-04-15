import pandas as pd
import numpy as np
import os

def generate_large_road_dataset(output_file='road_construction_data_500KB.csv', target_size_kb=500):
    """
    Generate a large realistic road construction dataset approximately 500KB.
    """
    
    # Define parameters
    states = [
        'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
        'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand',
        'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur',
        'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab',
        'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura',
        'Uttar Pradesh', 'Uttarakhand', 'West Bengal', 'Delhi', 'Jammu & Kashmir'
    ]
    
    conditions = ['Excellent', 'Good', 'Fair', 'Poor', 'Very Poor']
    
    # Estimate rows needed for ~500KB
    # Typical row size: ~100 bytes, so we need ~5000 rows for 500KB
    num_rows = 5000
    
    print(f"Generating {num_rows} rows of road construction data...")
    
    data = {
        'state': np.random.choice(states, num_rows),
        'year': np.random.randint(2018, 2024, num_rows),
        'accident_count': np.random.randint(5, 200, num_rows),
        'condition': np.random.choice(conditions, num_rows),
        'maintenance_frequency': np.random.randint(0, 6, num_rows),
        'severity_index': np.round(np.random.uniform(1, 10, num_rows), 2),
        'road_length_km': np.round(np.random.uniform(10, 500, num_rows), 2),
        'construction_cost_lakhs': np.round(np.random.uniform(50, 5000, num_rows), 2),
        'construction_status': np.random.choice(['In Progress', 'Completed', 'Planned', 'Delayed'], num_rows),
        'contractor_name': [f'Contractor_{i % 100}' for i in range(num_rows)],
        'completion_percentage': np.random.randint(0, 101, num_rows),
        'weather_impact': np.random.choice(['None', 'Light', 'Moderate', 'Severe'], num_rows),
        'traffic_diversion_required': np.random.choice(['Yes', 'No'], num_rows),
        'environmental_clearance': np.random.choice(['Approved', 'Pending', 'Not Required'], num_rows),
        'budget_status': np.random.choice(['Within Budget', 'Over Budget', 'Under Budget'], num_rows),
        'estimated_completion_months': np.random.randint(1, 36, num_rows),
        'labour_count': np.random.randint(20, 500, num_rows),
        'equipment_used': np.random.choice(['Standard', 'Heavy Machinery', 'Advanced'], num_rows),
    }
    
    df = pd.DataFrame(data)
    
    # Save to CSV
    df.to_csv(output_file, index=False)
    
    # Check file size
    file_size_bytes = os.path.getsize(output_file)
    file_size_kb = file_size_bytes / 1024
    file_size_mb = file_size_kb / 1024
    
    print(f"\n✓ CSV file created successfully!")
    print(f"  File: {output_file}")
    print(f"  Rows: {len(df)}")
    print(f"  Columns: {len(df.columns)}")
    print(f"  Size: {file_size_kb:.2f} KB ({file_size_mb:.3f} MB)")
    print(f"\nColumns in CSV:")
    for col in df.columns:
        print(f"  - {col}")
    
    return df, file_size_kb

if __name__ == '__main__':
    df, size_kb = generate_large_road_dataset()
    print(f"\n\nFirst few rows:")
    print(df.head(10))
