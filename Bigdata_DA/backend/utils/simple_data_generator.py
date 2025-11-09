import csv
import random
from datetime import datetime, timedelta

random.seed(42)

countries = ['USA', 'Germany', 'China', 'Japan', 'UK', 'France', 'Italy', 'Canada', 'Brazil', 'India',
             'South Korea', 'Mexico', 'Spain', 'Netherlands', 'Australia']
industries = ['Electronics', 'Automotive', 'Pharmaceuticals', 'Food & Beverage', 'Textiles',
              'Chemicals', 'Machinery', 'Plastics', 'Metals', 'Energy']
prefixes = ['Global', 'International', 'Premier', 'United', 'Advanced', 'Superior', 'Precision', 'Quality']
suffixes = ['Corp', 'Ltd', 'Inc', 'Group', 'Solutions', 'Industries', 'Manufacturing']

def generate_correlated_score(base, variance):
    score = base + random.gauss(0, variance)
    return max(0, min(100, round(score, 2)))

def generate_supplier(index):
    base_quality = random.betavariate(5, 2) * 100

    return {
        'supplier_code': f'SUP{str(index+1).zfill(5)}',
        'supplier_name': f'{random.choice(prefixes)} {random.choice(industries)} {random.choice(suffixes)} {index+1}',
        'country': random.choice(countries),
        'industry': random.choice(industries),
        'financial_score': generate_correlated_score(base_quality, 10),
        'delivery_performance': generate_correlated_score(base_quality, 15),
        'compliance_score': generate_correlated_score(base_quality, 12),
        'esg_score': generate_correlated_score(base_quality, 18),
        'market_reputation': generate_correlated_score(base_quality, 14),
        'status': random.choice(['active'] * 9 + ['inactive']),
        'created_at': (datetime.now() - timedelta(days=random.randint(1, 730))).isoformat()
    }

suppliers = [generate_supplier(i) for i in range(200)]

with open('data/supplier_sample.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=suppliers[0].keys())
    writer.writeheader()
    writer.writerows(suppliers)

print(f"Generated {len(suppliers)} supplier records in data/supplier_sample.csv")
