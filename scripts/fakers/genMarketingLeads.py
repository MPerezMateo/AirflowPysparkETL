import pandas as pd
from faker import Faker
import random
import os

fake = Faker()

def generateMarketingLeads(companies = None, n=100):
    outputDir = "/opt/airflow/assets/outputs"
    os.makedirs(outputDir, exist_ok=True)
    outputPath = os.path.join(outputDir, "marketing_leads.csv")

    if companies:
        comps = [random.choice(companies) for _ in range(n)]
    else:
        comps = [fake.company() for _ in range(n)]   
    data = {
        'lead_id': [fake.uuid4() for _ in range(n)],
        'company_name': comps,
        'contact_email': [fake.email() for _ in range(n)],
        'lead_source': [fake.random_element(['LinkedIn', 'Google Ads', 'Cold Call']) for _ in range(n)],
        'country': [fake.country() for _ in range(n)],
        'status': 'New'
    }
    df = pd.DataFrame(data)
    df.to_csv(outputPath, index=False)
    print("Marketing Leads generated successfully!")