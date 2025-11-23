#!/usr/bin/env python3
"""
Generate realistic KYC (Know Your Customer) data linked to existing fraud detection customer data.
This script creates comprehensive KYC profiles including identity, risk assessments, documents,
beneficial ownership, and compliance screening data.
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

# Set random seed for reproducibility
np.random.seed(42)

# Define output directory
OUTPUT_DIR = 'kyc_data'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load existing customer data to ensure proper linkage
FRAUD_DATA_DIR = 'fraud_detection_data/Data/Customer Profiles'
customer_data = pd.read_csv(os.path.join(FRAUD_DATA_DIR, 'customer_data.csv'))
customer_ids = customer_data['CustomerID'].values

print(f"Generating KYC data for {len(customer_ids)} customers (IDs: {customer_ids.min()}-{customer_ids.max()})...")

# ============================================================================
# 1. KYC PROFILES - Main customer identity and risk data
# ============================================================================
print("→ Generating KYC profiles...")

nationalities = ['MX', 'US', 'CA', 'BR', 'AR', 'CO', 'CL', 'PE', 'ES', 'GB']
id_types = ['Passport', 'National ID', 'Driver License', 'Tax ID']
occupations = [
    'Software Engineer', 'Teacher', 'Doctor', 'Business Owner', 'Accountant',
    'Lawyer', 'Real Estate Agent', 'Consultant', 'Manager', 'Sales Representative',
    'Engineer', 'Nurse', 'Architect', 'Analyst', 'Designer', 'Government Official',
    'Retired', 'Student', 'Unemployed', 'Self-Employed'
]
source_of_funds = ['Salary', 'Business Income', 'Investment Returns', 'Inheritance', 'Savings', 'Pension', 'Rental Income']
risk_ratings = ['Low', 'Medium', 'High']

# Base date for generating dates
base_date = datetime(2020, 1, 1)
current_date = datetime(2024, 10, 18)

kyc_profiles = []
for customer_id in customer_ids:
    # Get existing customer info
    customer_info = customer_data[customer_data['CustomerID'] == customer_id].iloc[0]

    # Generate birthdate based on age (from existing data)
    age = customer_info['Age']
    birth_year = current_date.year - age
    date_of_birth = datetime(birth_year, np.random.randint(1, 13), np.random.randint(1, 28))

    # ID document
    id_type = np.random.choice(id_types)
    id_number = f"{id_type[:3].upper()}{np.random.randint(100000, 999999)}"
    id_expiration = current_date + timedelta(days=np.random.randint(365, 3650))

    # Occupation and income (correlated with account balance)
    account_balance_info = pd.read_csv(os.path.join(FRAUD_DATA_DIR, 'account_activity.csv'))
    account_balance = account_balance_info[account_balance_info['CustomerID'] == customer_id]['AccountBalance'].values[0]

    # Higher balance correlates with higher income
    if account_balance > 7500:
        occupation = np.random.choice(occupations[:10])  # Professional occupations
        estimated_income = np.random.randint(60000, 200000)
        base_risk = 'Low'
    elif account_balance > 4000:
        occupation = np.random.choice(occupations[5:15])
        estimated_income = np.random.randint(30000, 80000)
        base_risk = 'Low'
    else:
        occupation = np.random.choice(occupations)
        estimated_income = np.random.randint(15000, 50000)
        base_risk = np.random.choice(['Low', 'Medium'], p=[0.8, 0.2])

    # Risk factors
    risk_factors_list = []

    # PEP (Politically Exposed Person) - 3% chance
    pep_flag = 1 if np.random.random() < 0.03 else 0
    if pep_flag:
        risk_factors_list.append('PEP')
        base_risk = 'High'

    # Sanction screening - 1% chance of adverse media
    sanction_match = None
    adverse_media_flag = 0
    if np.random.random() < 0.01:
        sanction_match = f"Adverse Media - {np.random.choice(['Tax Issues', 'Legal Disputes', 'Fraud Allegations'])}"
        adverse_media_flag = 1
        risk_factors_list.append('Adverse Media')
        if base_risk == 'Low':
            base_risk = 'Medium'

    # Geographic risk (high-risk countries)
    nationality = np.random.choice(nationalities, p=[0.4, 0.2, 0.1, 0.08, 0.07, 0.05, 0.04, 0.03, 0.02, 0.01])
    if nationality in ['BR', 'AR']:  # Simulated higher-risk jurisdictions
        risk_factors_list.append('Geographic Risk')
        if base_risk == 'Low':
            base_risk = np.random.choice(['Low', 'Medium'], p=[0.7, 0.3])

    # Occupation risk
    if occupation in ['Government Official', 'Real Estate Agent', 'Business Owner']:
        risk_factors_list.append('Occupation Risk')

    # Final risk rating with some randomness
    if base_risk == 'Low' and np.random.random() < 0.05:
        base_risk = 'Medium'

    risk_rating = base_risk
    risk_factors_json = json.dumps(risk_factors_list) if risk_factors_list else '[]'

    # KYC review dates
    last_kyc_review = base_date + timedelta(days=np.random.randint(0, 1400))
    if risk_rating == 'High':
        next_review_due = last_kyc_review + timedelta(days=365)  # Annual for high risk
    elif risk_rating == 'Medium':
        next_review_due = last_kyc_review + timedelta(days=730)  # Biannual
    else:
        next_review_due = last_kyc_review + timedelta(days=1095)  # Every 3 years

    # Review notes
    review_notes = f"Last reviewed {last_kyc_review.strftime('%Y-%m-%d')}. Risk rating: {risk_rating}. "
    if pep_flag:
        review_notes += "Customer identified as PEP. Enhanced due diligence applied. "
    if adverse_media_flag:
        review_notes += "Adverse media screening completed. "
    review_notes += "All documentation verified."

    kyc_profiles.append({
        'CustomerID': customer_id,
        'FullName': customer_info['Name'],
        'DateOfBirth': date_of_birth.strftime('%Y-%m-%d'),
        'Nationality': nationality,
        'IDType': id_type,
        'IDNumber': id_number,
        'IDExpiration': id_expiration.strftime('%Y-%m-%d'),
        'Occupation': occupation,
        'EmployerName': f"{occupation.split()[0]} Corp" if occupation not in ['Retired', 'Student', 'Unemployed', 'Self-Employed'] else None,
        'SourceOfFunds': np.random.choice(source_of_funds),
        'EstimatedAnnualIncome': estimated_income,
        'RiskRating': risk_rating,
        'RiskFactors': risk_factors_json,
        'PEPFlag': pep_flag,
        'SanctionMatch': sanction_match,
        'AdverseMediaFlag': adverse_media_flag,
        'LastKYCReview': last_kyc_review.strftime('%Y-%m-%d'),
        'NextReviewDue': next_review_due.strftime('%Y-%m-%d'),
        'ReviewerNotes': review_notes,
        'OnboardingDate': (base_date + timedelta(days=np.random.randint(0, 1000))).strftime('%Y-%m-%d'),
        'CustomerStatus': np.random.choice(['Active', 'Inactive', 'Suspended'], p=[0.85, 0.13, 0.02])
    })

kyc_profiles_df = pd.DataFrame(kyc_profiles)
kyc_profiles_df.to_csv(os.path.join(OUTPUT_DIR, 'kyc_profiles.csv'), index=False)
print(f"  ✓ Created kyc_profiles.csv with {len(kyc_profiles_df)} records")

# ============================================================================
# 2. KYC DOCUMENTS - Document verification history
# ============================================================================
print("→ Generating KYC documents...")

document_types = ['Proof of Identity', 'Proof of Address', 'Bank Statement', 'Tax Return', 'Employment Letter', 'Company Registration']
verification_statuses = ['Verified', 'Pending', 'Rejected', 'Expired']

kyc_documents = []
doc_id = 1

for customer_id in customer_ids:
    # Each customer has 2-5 documents
    num_docs = np.random.randint(2, 6)

    for _ in range(num_docs):
        doc_type = np.random.choice(document_types)

        # Issue date in the past
        issue_date = base_date + timedelta(days=np.random.randint(0, 1500))

        # Expiration date (1-5 years after issue)
        expiration_date = issue_date + timedelta(days=np.random.randint(365, 1825))

        # Verification status (90% verified)
        status = np.random.choice(verification_statuses, p=[0.90, 0.05, 0.03, 0.02])

        # Verified documents have verification details
        if status == 'Verified':
            verified_by = f"Analyst_{np.random.randint(1, 20)}"
            verification_date = issue_date + timedelta(days=np.random.randint(1, 30))
        else:
            verified_by = None
            verification_date = None

        kyc_documents.append({
            'DocumentID': doc_id,
            'CustomerID': customer_id,
            'DocumentType': doc_type,
            'IssueDate': issue_date.strftime('%Y-%m-%d'),
            'ExpirationDate': expiration_date.strftime('%Y-%m-%d'),
            'VerificationStatus': status,
            'VerifiedBy': verified_by,
            'VerificationDate': verification_date.strftime('%Y-%m-%d') if verification_date else None,
            'DocumentSource': np.random.choice(['Upload', 'Email', 'In-Person', 'Mail'])
        })
        doc_id += 1

kyc_documents_df = pd.DataFrame(kyc_documents)
kyc_documents_df.to_csv(os.path.join(OUTPUT_DIR, 'kyc_documents.csv'), index=False)
print(f"  ✓ Created kyc_documents.csv with {len(kyc_documents_df)} records")

# ============================================================================
# 3. BENEFICIAL OWNERS - UBO (Ultimate Beneficial Owner) data
# ============================================================================
print("→ Generating beneficial ownership data...")

beneficial_owners = []
ubo_id = 1

# Only business owners and some high-net-worth customers have UBO records (15% of customers)
ubo_customers = np.random.choice(customer_ids, size=int(len(customer_ids) * 0.15), replace=False)

for customer_id in ubo_customers:
    # Each entity has 1-4 beneficial owners
    num_ubos = np.random.randint(1, 5)

    for i in range(num_ubos):
        ownership_pct = np.random.uniform(10, 100) if num_ubos == 1 else np.random.uniform(10, 60)

        beneficial_owners.append({
            'UBOID': ubo_id,
            'CustomerID': customer_id,
            'OwnerName': f"Beneficial Owner {ubo_id}",
            'OwnershipPercentage': round(ownership_pct, 2),
            'Country': np.random.choice(nationalities),
            'PEPFlag': 1 if np.random.random() < 0.05 else 0,  # 5% PEP rate
            'SanctionMatch': None if np.random.random() > 0.02 else "Watchlist Alert",
            'RelationshipType': np.random.choice(['Shareholder', 'Director', 'Ultimate Beneficial Owner', 'Trustee'])
        })
        ubo_id += 1

beneficial_owners_df = pd.DataFrame(beneficial_owners)
beneficial_owners_df.to_csv(os.path.join(OUTPUT_DIR, 'beneficial_owners.csv'), index=False)
print(f"  ✓ Created beneficial_owners.csv with {len(beneficial_owners_df)} records")

# ============================================================================
# 4. RISK ASSESSMENTS - Historical risk scoring
# ============================================================================
print("→ Generating risk assessment history...")

risk_assessments = []
assessment_id = 1

for customer_id in customer_ids:
    customer_kyc = kyc_profiles_df[kyc_profiles_df['CustomerID'] == customer_id].iloc[0]

    # Generate 1-4 historical assessments per customer
    num_assessments = np.random.randint(1, 5)

    for i in range(num_assessments):
        # Assessment dates spread over time
        assessment_date = base_date + timedelta(days=np.random.randint(i * 300, (i + 1) * 400))

        # Risk score (0-100)
        if customer_kyc['RiskRating'] == 'High':
            risk_score = np.random.randint(70, 100)
        elif customer_kyc['RiskRating'] == 'Medium':
            risk_score = np.random.randint(40, 75)
        else:
            risk_score = np.random.randint(0, 45)

        # Component scores
        geographic_risk = np.random.randint(0, 35)
        product_risk = np.random.randint(0, 30)
        behavior_risk = np.random.randint(0, 35)

        # Overall rating derived from score
        if risk_score >= 70:
            overall_rating = 'High'
        elif risk_score >= 40:
            overall_rating = 'Medium'
        else:
            overall_rating = 'Low'

        risk_assessments.append({
            'AssessmentID': assessment_id,
            'CustomerID': customer_id,
            'AssessmentDate': assessment_date.strftime('%Y-%m-%d'),
            'RiskScore': risk_score,
            'GeographicRisk': geographic_risk,
            'ProductRisk': product_risk,
            'BehaviorRisk': behavior_risk,
            'OverallRating': overall_rating,
            'AssessedBy': f"RiskAnalyst_{np.random.randint(1, 15)}",
            'Notes': f"Automated risk assessment. Score: {risk_score}. Rating: {overall_rating}."
        })
        assessment_id += 1

risk_assessments_df = pd.DataFrame(risk_assessments)
risk_assessments_df.to_csv(os.path.join(OUTPUT_DIR, 'risk_assessments.csv'), index=False)
print(f"  ✓ Created risk_assessments.csv with {len(risk_assessments_df)} records")

# ============================================================================
# 5. REVIEW HISTORY - KYC update audit trail
# ============================================================================
print("→ Generating KYC review history...")

review_history = []
review_id = 1

for customer_id in customer_ids:
    customer_kyc = kyc_profiles_df[kyc_profiles_df['CustomerID'] == customer_id].iloc[0]

    # Generate 1-3 historical reviews
    num_reviews = np.random.randint(1, 4)

    for i in range(num_reviews):
        review_date = base_date + timedelta(days=np.random.randint(i * 400, (i + 1) * 500))

        review_types = ['Periodic Review', 'Enhanced Due Diligence', 'Transaction Triggered Review', 'Customer Request']
        review_type = np.random.choice(review_types, p=[0.70, 0.15, 0.10, 0.05])

        review_outcome = np.random.choice(['Approved', 'Approved with Conditions', 'Escalated', 'Account Restricted'],
                                         p=[0.85, 0.10, 0.04, 0.01])

        review_history.append({
            'ReviewID': review_id,
            'CustomerID': customer_id,
            'ReviewDate': review_date.strftime('%Y-%m-%d'),
            'ReviewType': review_type,
            'ReviewedBy': f"ComplianceOfficer_{np.random.randint(1, 25)}",
            'ReviewOutcome': review_outcome,
            'ActionTaken': 'KYC documentation updated' if review_outcome == 'Approved' else review_outcome,
            'Notes': f"{review_type} completed on {review_date.strftime('%Y-%m-%d')}. Outcome: {review_outcome}."
        })
        review_id += 1

review_history_df = pd.DataFrame(review_history)
review_history_df.to_csv(os.path.join(OUTPUT_DIR, 'review_history.csv'), index=False)
print(f"  ✓ Created review_history.csv with {len(review_history_df)} records")

# ============================================================================
# SUMMARY STATISTICS
# ============================================================================
print("\n" + "="*80)
print("KYC DATA GENERATION COMPLETE")
print("="*80)
print(f"\nTotal Customers: {len(customer_ids)}")
print(f"  - Low Risk:    {len(kyc_profiles_df[kyc_profiles_df['RiskRating'] == 'Low']):4d} ({len(kyc_profiles_df[kyc_profiles_df['RiskRating'] == 'Low'])/len(kyc_profiles_df)*100:.1f}%)")
print(f"  - Medium Risk: {len(kyc_profiles_df[kyc_profiles_df['RiskRating'] == 'Medium']):4d} ({len(kyc_profiles_df[kyc_profiles_df['RiskRating'] == 'Medium'])/len(kyc_profiles_df)*100:.1f}%)")
print(f"  - High Risk:   {len(kyc_profiles_df[kyc_profiles_df['RiskRating'] == 'High']):4d} ({len(kyc_profiles_df[kyc_profiles_df['RiskRating'] == 'High'])/len(kyc_profiles_df)*100:.1f}%)")
print(f"\nPEP Customers: {kyc_profiles_df['PEPFlag'].sum()}")
print(f"Adverse Media Flags: {kyc_profiles_df['AdverseMediaFlag'].sum()}")
print(f"\nDocuments: {len(kyc_documents_df)}")
print(f"Beneficial Owners: {len(beneficial_owners_df)}")
print(f"Risk Assessments: {len(risk_assessments_df)}")
print(f"Review History Records: {len(review_history_df)}")
print(f"\nFiles saved to: {OUTPUT_DIR}/")
print("  - kyc_profiles.csv")
print("  - kyc_documents.csv")
print("  - beneficial_owners.csv")
print("  - risk_assessments.csv")
print("  - review_history.csv")
print("="*80)
