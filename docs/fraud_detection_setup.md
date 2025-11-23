# Fraud Detection and KYC Dataset Setup

This guide explains how to set up the fraud detection and KYC (Know Your Customer) datasets for the ADK multi-agent system.

## Overview

### Fraud Detection Setup

The fraud detection setup script ([scripts/setup_fraud_detection.sh](../scripts/setup_fraud_detection.sh)) automates the following tasks:
1. Downloads fraud detection dataset from Kaggle
2. Creates a Google Cloud Storage (GCS) bucket
3. Uploads CSV files to GCS
4. Creates a BigQuery dataset
5. Loads individual CSV files into BigQuery tables
6. Creates a consolidated table joining all data sources

### KYC Data Setup

The KYC setup script ([scripts/setup_kyc_data.sh](../scripts/setup_kyc_data.sh)) automates:
1. Generates synthetic KYC data linked to existing customer profiles
2. Uploads KYC CSV files to GCS
3. Creates a BigQuery KYC dataset
4. Loads KYC tables into BigQuery
5. Creates a consolidated KYC table with aggregated compliance data
6. Creates data quality views

## Prerequisites

Before running the setup scripts, ensure you have:

- **Google Cloud SDK (`gcloud` CLI)** installed and authenticated
- **BigQuery CLI (`bq`)** installed (included with Google Cloud SDK)
- **Kaggle CLI** installed (`pip install kaggle`) - required for fraud detection data
- **Python 3** with required packages (`pandas`, `numpy`) - required for KYC data generation
- A **Google Cloud Project** with billing enabled
- **BigQuery API** and **Cloud Storage API** enabled for your project

## Required Credentials

### 1. Kaggle API Credentials

The script downloads the fraud detection dataset from Kaggle, which requires API authentication.

**How to get Kaggle credentials:**

1. Log in to [Kaggle](https://www.kaggle.com/)
2. Go to your account settings: https://www.kaggle.com/settings/account
3. Scroll down to the **API** section
4. Click **Create New API Token**
5. This will download a `kaggle.json` file containing your credentials

**Where to store Kaggle credentials:**

Place the `kaggle.json` file in your home directory:

```bash
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

### 2. Google Cloud Credentials

The script uses Google Cloud services (GCS and BigQuery).

**How to authenticate:**

```bash
# Initialize gcloud and authenticate
gcloud auth login

# Set up application default credentials for API access
gcloud auth application-default login

# Set your project
gcloud config set project YOUR_PROJECT_ID
```

**Required IAM permissions:**

Your Google Cloud user or service account needs:
- `storage.buckets.create` - To create GCS buckets
- `storage.objects.create` - To upload files to GCS
- `bigquery.datasets.create` - To create BigQuery datasets
- `bigquery.tables.create` - To create BigQuery tables
- `bigquery.jobs.create` - To run BigQuery load and query jobs

## Configuration

Create a `.env` file in the project root with the following variables:

```bash
# GCP Configuration
GCP_PROJECT_ID=your-gcp-project-id
GCP_REGION=us-central1

# GCS Configuration
GCS_BUCKET_NAME=fraud-detection-data-your-project-id

# BigQuery Configuration
BQ_DATASET_ID=fraud_detection
BQ_CONSOLIDATED_TABLE=fraud_transactions_all

# Kaggle Configuration (optional if using ~/.kaggle/kaggle.json)
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_api_key
```

You can use [.env.example](../.env.example) as a template:

```bash
cp .env.example .env
# Edit .env with your values
```

## Running the Setup Scripts

Once credentials and configuration are in place:

### Setup Fraud Detection Data

```bash
# Make the script executable
chmod +x scripts/setup_fraud_detection.sh

# Run the fraud detection setup
./scripts/setup_fraud_detection.sh
```

### Setup KYC Data

**Important**: The KYC setup requires the fraud detection customer data to exist locally first, as it links KYC profiles to existing CustomerIDs.

```bash
# Make the script executable
chmod +x scripts/setup_kyc_data.sh

# Run the KYC setup
./scripts/setup_kyc_data.sh
```

The KYC setup script automatically:
1. Runs [scripts/generate_kyc_data.py](../scripts/generate_kyc_data.py) to generate synthetic KYC data
2. Uploads the generated CSV files to GCS
3. Creates BigQuery tables and views

### Setup Both Datasets

```bash
# Run fraud detection setup first
./scripts/setup_fraud_detection.sh

# Then run KYC setup
./scripts/setup_kyc_data.sh
```

## What the Scripts Do

### Fraud Detection Script

#### Step 1: Download Dataset from Kaggle
Downloads the fraud detection dataset from [Kaggle](https://www.kaggle.com/datasets/goyaladi/fraud-detection-dataset) and extracts it to the `fraud_detection_data/` directory.

#### Step 2: Create GCS Bucket
Creates a Google Cloud Storage bucket to store the raw CSV files. If the bucket already exists, it continues without error.

#### Step 3: Upload to GCS
Uploads all CSV files from the local `fraud_detection_data/` directory to the `raw/` folder in the GCS bucket.

#### Step 4: Create BigQuery Dataset
Creates a BigQuery dataset to hold all fraud detection tables.

#### Step 5: Load Tables
For each CSV file:
- Converts the filename to a valid BigQuery table name (lowercase, underscores)
- Loads the CSV into BigQuery with automatic schema detection
- Skips the header row and replaces existing data if the table already exists

The following tables are created:
- `transaction_records`
- `transaction_metadata`
- `amount_data`
- `anomaly_scores`
- `transaction_category_labels`
- `fraud_indicators`
- `customer_data`
- `account_activity`
- `suspicious_activity`
- `merchant_data`

#### Step 6: Create Consolidated Table
Joins all individual tables into a single consolidated table (`fraud_transactions_all`) that combines:
- Transaction details (ID, amount, customer)
- Metadata (timestamp, merchant)
- Fraud indicators and anomaly scores
- Customer information (name, age, address, account balance)
- Merchant information (name, location)
- Suspicious activity flags

### KYC Data Script

#### Step 1: Generate KYC Data
Runs the Python script [scripts/generate_kyc_data.py](../scripts/generate_kyc_data.py) to create synthetic KYC data that is properly linked to existing customer profiles (CustomerID 1001-2000).

The generated data includes:
- **kyc_profiles.csv** (1,000 records): Customer identity, nationality, ID documents, occupation, income, risk ratings, PEP flags, sanction screening results
- **kyc_documents.csv** (~3,500 records): Document verification history (2-5 documents per customer)
- **beneficial_owners.csv** (~390 records): Ultimate Beneficial Owner (UBO) data for ~15% of customers
- **risk_assessments.csv** (~2,500 records): Historical risk scoring with geographic, product, and behavior risk components
- **review_history.csv** (~2,000 records): KYC review audit trail with review types and outcomes

#### Step 2: Verify GCS Bucket
Reuses the GCS bucket created for fraud detection data. Creates it if it doesn't exist.

#### Step 3: Upload KYC Files to GCS
Uploads all generated KYC CSV files to the `kyc_raw/` folder in the GCS bucket.

#### Step 4: Create KYC BigQuery Dataset
Creates a BigQuery dataset named `{BQ_DATASET_ID}_kyc` (e.g., `fraud_detection_kyc`).

#### Step 5: Load KYC Tables
Loads each CSV file into separate BigQuery tables with automatic schema detection:
- `kyc_profiles`
- `kyc_documents`
- `beneficial_owners`
- `risk_assessments`
- `review_history`

#### Step 6: Create Consolidated KYC Table
Creates a comprehensive `kyc_profiles_all` table that joins:
- Customer identity and risk profile (from `kyc_profiles`)
- Latest risk assessment scores (using window functions to get most recent)
- Document summary (total, verified, pending, rejected, expired counts)
- Beneficial ownership summary (UBO counts, PEP/sanction flags)
- Review history summary (total reviews, last review details, escalation counts)

#### Step 7: Create Data Quality View
Creates a `kyc_data_quality` view with summary statistics:
- Total customers by risk rating
- PEP and adverse media counts
- Sanction match counts
- Document verification metrics
- UBO coverage
- Average risk scores and review counts

## KYC Data Details

### Data Linkage
All KYC data is properly linked to the fraud detection customer data:
- **CustomerID Range**: 1001-2000 (matching customer IDs from fraud detection dataset)
- **Correlation**: Risk ratings correlate with account balances and transaction patterns
- **Integration**: Designed to join seamlessly with transaction data via CustomerID

### Data Statistics
- **Total Customers**: 1,000
  - Low Risk: ~83%
  - Medium Risk: ~15%
  - High Risk: ~2%

- **Compliance Flags**:
  - PEP (Politically Exposed Persons): ~3% of customers
  - Adverse Media Flags: ~1% of customers
  - Sanction Matches: ~2% of customers and UBOs

- **Documents**: ~3,500 total
  - 90% Verified
  - 5% Pending
  - 3% Rejected
  - 2% Expired

- **Beneficial Ownership**: ~390 UBO records for ~15% of customers
- **Risk Assessments**: ~2,500 historical assessments (1-4 per customer)
- **Review History**: ~2,000 review records (1-3 per customer)

### Privacy & Compliance
This is **synthetic test data** for development purposes only:
- All names, IDs, and addresses are randomly generated
- No real customer data or PII is included
- Safe for development, testing, and demonstration
- Should NOT be used in production without proper data governance

## Verification

After the scripts complete successfully, verify your setup:

### Fraud Detection Data

```bash
# List BigQuery tables
bq ls fraud_detection

# View sample data from consolidated table
bq query --use_legacy_sql=false \
  "SELECT * FROM \`YOUR_PROJECT_ID.fraud_detection.fraud_transactions_all\` LIMIT 10"

# Check GCS bucket contents
gsutil ls gs://fraud-detection-data-YOUR_PROJECT_ID/raw/
```

### KYC Data

```bash
# List KYC BigQuery tables
bq ls fraud_detection_kyc

# View data quality metrics
bq query --use_legacy_sql=false \
  "SELECT * FROM \`YOUR_PROJECT_ID.fraud_detection_kyc.kyc_data_quality\`"

# View sample consolidated KYC data
bq query --use_legacy_sql=false \
  "SELECT CustomerID, FullName, RiskRating, PEPFlag, LatestRiskScore, TotalDocuments, VerifiedDocuments
   FROM \`YOUR_PROJECT_ID.fraud_detection_kyc.kyc_profiles_all\` LIMIT 10"

# Check GCS bucket KYC contents
gsutil ls gs://fraud-detection-data-YOUR_PROJECT_ID/kyc_raw/
```

### Join Fraud and KYC Data

```bash
# Example query joining fraud transactions with KYC profiles
bq query --use_legacy_sql=false \
  "SELECT
     ft.TransactionID,
     ft.CustomerID,
     kyc.FullName,
     kyc.RiskRating,
     kyc.PEPFlag,
     ft.TransactionAmount,
     ft.IsFraud
   FROM \`YOUR_PROJECT_ID.fraud_detection.fraud_transactions_all\` ft
   LEFT JOIN \`YOUR_PROJECT_ID.fraud_detection_kyc.kyc_profiles_all\` kyc
     ON ft.CustomerID = kyc.CustomerID
   LIMIT 10"
```

## Troubleshooting

### Kaggle Authentication Errors
- Ensure `~/.kaggle/kaggle.json` exists and has correct permissions (600)
- Verify your Kaggle API token is valid

### GCP Permission Errors
- Check that your account has the required IAM roles
- Ensure BigQuery and Cloud Storage APIs are enabled: `gcloud services enable bigquery.googleapis.com storage.googleapis.com`

### Dataset Download Fails
- Verify you have internet connectivity
- Check that the Kaggle dataset URL is still valid
- Ensure you've accepted the dataset's terms on Kaggle's website

### BigQuery Load Errors
- Check CSV file formatting and encoding
- Verify your BigQuery quota hasn't been exceeded
- Review BigQuery job errors: `bq ls -j --max_results=10`

### KYC Data Generation Errors
- Ensure Python 3 is installed with pandas and numpy: `pip install pandas numpy`
- Verify fraud detection customer data exists at `fraud_detection_data/Data/Customer Profiles/customer_data.csv`
- Check that `fraud_detection_data/Data/Customer Profiles/account_activity.csv` exists

### KYC Consolidated Table Errors
- Ensure all base KYC tables loaded successfully before creating consolidated table
- Check for schema mismatches in JOIN operations
- Review BigQuery query errors for specific table or column issues

## Cleanup

To remove all created resources:

### Remove Fraud Detection Data

```bash
# Delete BigQuery dataset and all tables
bq rm -r -f -d fraud_detection

# Remove local data
rm -rf fraud_detection_data/
```

### Remove KYC Data

```bash
# Delete BigQuery KYC dataset and all tables
bq rm -r -f -d fraud_detection_kyc

# Remove local KYC data
rm -rf kyc_data/
```

### Remove GCS Bucket

```bash
# Delete GCS bucket and all contents
gsutil rm -r gs://fraud-detection-data-YOUR_PROJECT_ID
```

## Usage in ADK Multi-Agent System

### Fraud Detection Agent
Queries the `fraud_transactions_all` table to:
- Analyze transaction patterns
- Identify anomalies and fraud indicators
- Investigate suspicious activity
- Generate fraud reports

### KYC Agent (Analista KYC)
Queries the `kyc_profiles_all` table to:
- Retrieve customer profiles by CustomerID
- Check risk ratings and compliance flags (PEP, sanctions, adverse media)
- Verify document status and expiration dates
- Identify beneficial ownership structures
- Review historical risk assessments
- Check KYC review history and escalations

### Combined Analysis
The multi-agent system can join fraud transaction data with KYC profiles to:
- Correlate high-risk customers with suspicious transactions
- Enhance fraud detection with customer risk profiles
- Support AML (Anti-Money Laundering) investigations
- Generate comprehensive compliance reports

Example combined query:
```sql
SELECT
  ft.TransactionID,
  ft.CustomerID,
  kyc.FullName,
  kyc.RiskRating,
  kyc.PEPFlag,
  kyc.LatestRiskScore,
  ft.TransactionAmount,
  ft.AnomalyScore,
  ft.IsFraud,
  kyc.TotalDocuments,
  kyc.VerifiedDocuments,
  kyc.HasUBO
FROM `project.fraud_detection.fraud_transactions_all` ft
LEFT JOIN `project.fraud_detection_kyc.kyc_profiles_all` kyc
  ON ft.CustomerID = kyc.CustomerID
WHERE ft.IsFraud = 1 OR kyc.RiskRating = 'High'
ORDER BY ft.TransactionAmount DESC
LIMIT 100
```

## Next Steps

1. ✅ Set up credentials (Kaggle, GCP)
2. ✅ Configure `.env` file
3. ✅ Run fraud detection setup: `./scripts/setup_fraud_detection.sh`
4. ✅ Run KYC setup: `./scripts/setup_kyc_data.sh`
5. ⏭️ Verify data in BigQuery
6. ⏭️ Configure ADK agents to query the datasets
7. ⏭️ Test multi-agent workflow with fraud and KYC analysis

---

**Last Updated**: October 2024
**Purpose**: Support ADK multi-agent fraud detection and AML investigation workflow
