import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_data(num_rows=10000):
    np.random.seed(42)
    random.seed(42)
    
    # Configuration
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2023, 12, 31)
    date_range = (end_date - start_date).days
    
    sources = ['Instagram', 'Facebook', 'LinkedIn', 'Twitter', 'YouTube', 'TikTok', 'Direct', 'Organic Search']
    mediums = ['Social', 'Social', 'Social', 'Social', 'Social', 'Social', 'None', 'Organic']
    countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'India', 'Australia', 'Brazil']
    devices = ['Mobile', 'Desktop', 'Tablet']
    pages = ['/home', '/product-listing', '/pricing', '/blog/article-1', '/about', '/contact', '/checkout']
    
    data = []
    
    # Assign weights for realism
    source_weights = [0.25, 0.20, 0.15, 0.10, 0.08, 0.12, 0.05, 0.05]
    device_weights = [0.65, 0.30, 0.05]
    
    unique_users = [f'user_{i}' for i in range(1, 2000)]
    
    for i in range(num_rows):
        date = start_date + timedelta(days=random.randint(0, date_range))
        user_id = random.choice(unique_users)
        session_id = f'sess_{i}'
        idx = random.choices(range(len(sources)), weights=source_weights)[0]
        source = sources[idx]
        medium = mediums[idx]
        country = random.choice(countries)
        device = random.choices(devices, weights=device_weights)[0]
        page = random.choice(pages)
        
        # Realism: Mobile users have shorter durations generally
        base_duration = 30 if device == 'Mobile' else 120
        session_duration = abs(int(np.random.normal(base_duration, 50)))
        
        # Conversions logic: LinkedIn/Search might have higher conv rates
        conv_prob = 0.02
        if source in ['LinkedIn', 'Organic Search']:
            conv_prob = 0.05
        elif source == 'TikTok':
            conv_prob = 0.01
            
        conversions = 1 if random.random() < conv_prob else 0
        new_user = random.choice([True, False])
        
        data.append([date, user_id, session_id, source, f'{source}/{medium}', country, device, page, session_duration, conversions, new_user])
        
    df = pd.DataFrame(data, columns=[
        'date', 'user_id', 'session_id', 'traffic_source', 'source_medium', 
        'country', 'device_category', 'page', 'session_duration', 'conversions', 'new_user'
    ])
    
    df.to_csv('social_media_data.csv', index=False)
    print(f"Generated {num_rows} rows of data to social_media_data.csv")
    return df

if __name__ == "__main__":
    generate_data()
