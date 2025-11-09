import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

countries = ['USA', 'Germany', 'China', 'Japan', 'UK', 'France', 'Italy', 'Canada', 'Brazil', 'India',
             'South Korea', 'Mexico', 'Spain', 'Netherlands', 'Australia']
industries = ['Electronics', 'Automotive', 'Pharmaceuticals', 'Food & Beverage', 'Textiles',
              'Chemicals', 'Machinery', 'Plastics', 'Metals', 'Energy']

def generate_correlated_scores(n=200):
    base_quality = np.random.beta(5, 2, n) * 100

    financial_score = np.clip(base_quality + np.random.normal(0, 10, n), 0, 100)
    delivery_performance = np.clip(base_quality + np.random.normal(0, 15, n), 0, 100)
    compliance_score = np.clip(base_quality + np.random.normal(0, 12, n), 0, 100)
    esg_score = np.clip(base_quality + np.random.normal(0, 18, n), 0, 100)
    market_reputation = np.clip(base_quality + np.random.normal(0, 14, n), 0, 100)

    return financial_score, delivery_performance, compliance_score, esg_score, market_reputation

def generate_supplier_data(n_samples=200):
    financial_score, delivery_performance, compliance_score, esg_score, market_reputation = generate_correlated_scores(n_samples)

    data = {
        'supplier_code': [f'SUP{str(i+1).zfill(5)}' for i in range(n_samples)],
        'supplier_name': [f'{np.random.choice(["Global", "International", "Premier", "United", "Advanced"])} '
                         f'{np.random.choice(industries)} '
                         f'{np.random.choice(["Corp", "Ltd", "Inc", "Group", "Solutions"])}'
                         for _ in range(n_samples)],
        'country': np.random.choice(countries, n_samples),
        'industry': np.random.choice(industries, n_samples),
        'financial_score': np.round(financial_score, 2),
        'delivery_performance': np.round(delivery_performance, 2),
        'compliance_score': np.round(compliance_score, 2),
        'esg_score': np.round(esg_score, 2),
        'market_reputation': np.round(market_reputation, 2),
        'status': np.random.choice(['active', 'active', 'active', 'active', 'inactive'], n_samples),
        'created_at': [(datetime.now() - timedelta(days=np.random.randint(1, 730))).isoformat()
                      for _ in range(n_samples)]
    }

    df = pd.DataFrame(data)

    df['supplier_name'] = df['supplier_name'] + ' ' + df['supplier_code']
    df['supplier_name'] = df.groupby('supplier_name').cumcount().apply(
        lambda x: df.iloc[x]['supplier_name'] if x == 0 else df.iloc[x]['supplier_name'] + f' #{x+1}'
    )

    return df

if __name__ == '__main__':
    df = generate_supplier_data(200)
    df.to_csv('data/supplier_sample.csv', index=False)
    print(f"Generated {len(df)} supplier records")
    print("\nSample data:")
    print(df.head())
    print("\nStatistics:")
    print(df[['financial_score', 'delivery_performance', 'compliance_score',
              'esg_score', 'market_reputation']].describe())
