import pandas as pd
from pymongo import MongoClient
import json

def seed_db():
    client = MongoClient('mongodb://localhost:27017/')
    db = client['road_analysis_db']
    collection = db['road_data']
    
    # Clear existing data
    collection.delete_many({})
    
    df = pd.read_csv('road_data.csv')
    data_dict = df.to_dict('records')
    
    collection.insert_many(data_dict)
    print(f"Seeded {len(data_dict)} records into MongoDB.")

if __name__ == "__main__":
    seed_db()
