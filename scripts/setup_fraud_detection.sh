#!/bin/bash
set -e

# Load environment variables
source .env

echo "Setting up fraud detection dataset..."

# 1. Download from Kaggle
echo "→ Downloading dataset from Kaggle..."
mkdir -p fraud_detection_data
kaggle datasets download -d goyaladi/fraud-detection-dataset -p fraud_detection_data --unzip

# 2. Set GCP project
gcloud config set project $GCP_PROJECT_ID

# 3. Create GCS bucket
echo "→ Creating GCS bucket..."
gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://$GCS_BUCKET_NAME 2>/dev/null || echo "Bucket exists"

# 4. Upload CSVs to GCS
echo "→ Uploading files to GCS..."
find fraud_detection_data -name "*.csv" -type f -exec gsutil cp {} gs://$GCS_BUCKET_NAME/raw/ \;

# 5. Create BigQuery dataset
echo "→ Creating BigQuery dataset..."
bq mk --dataset --location=$GCP_REGION $GCP_PROJECT_ID:$BQ_DATASET_ID 2>/dev/null || echo "Dataset exists"

# 6. Load each CSV into BigQuery
echo "→ Loading data into BigQuery..."
find fraud_detection_data -name "*.csv" -type f | while read csv; do
    table=$(basename "$csv" .csv | tr '[:upper:]' '[:lower:]' | tr ' -' '_')
    echo "  Loading $table..."
    bq load --autodetect --source_format=CSV --skip_leading_rows=1 --replace \
        $BQ_DATASET_ID.$table gs://$GCS_BUCKET_NAME/raw/$(basename "$csv")
done

# 7. Create consolidated table
echo "→ Creating consolidated table..."
bq query --use_legacy_sql=false "
CREATE OR REPLACE TABLE \`$GCP_PROJECT_ID.$BQ_DATASET_ID.$BQ_CONSOLIDATED_TABLE\` AS
SELECT
  tr.TransactionID,
  tr.Amount,
  tr.CustomerID,
  tm.Timestamp,
  tm.MerchantID,
  ad.TransactionAmount,
  ans.AnomalyScore,
  tcl.Category,
  fi.FraudIndicator,
  cd.Name AS CustomerName,
  cd.Age AS CustomerAge,
  cd.Address AS CustomerAddress,
  aa.AccountBalance,
  aa.LastLogin,
  sa.SuspiciousFlag,
  md.MerchantName,
  md.Location AS MerchantLocation,
  CURRENT_TIMESTAMP() as loaded_at
FROM \`$GCP_PROJECT_ID.$BQ_DATASET_ID.transaction_records\` tr
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.transaction_metadata\` tm
  ON tr.TransactionID = tm.TransactionID
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.amount_data\` ad
  ON tr.TransactionID = ad.TransactionID
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.anomaly_scores\` ans
  ON tr.TransactionID = ans.TransactionID
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.transaction_category_labels\` tcl
  ON tr.TransactionID = tcl.TransactionID
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.fraud_indicators\` fi
  ON tr.TransactionID = fi.TransactionID
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.customer_data\` cd
  ON tr.CustomerID = cd.CustomerID
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.account_activity\` aa
  ON tr.CustomerID = aa.CustomerID
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.suspicious_activity\` sa
  ON tr.CustomerID = sa.CustomerID
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_DATASET_ID.merchant_data\` md
  ON tm.MerchantID = md.MerchantID
"

echo "✓ Fraud detection data setup complete!"
echo ""
echo "→ Now setting up KYC data..."
echo ""

# 8. Setup KYC data
bash scripts/setup_kyc_data.sh

# 9. Create unified view combining transactions and KYC
echo "→ Creating unified transaction-KYC view..."
BQ_KYC_DATASET="${BQ_DATASET_ID}_kyc"
bq query --use_legacy_sql=false "
CREATE OR REPLACE VIEW \`$GCP_PROJECT_ID.$BQ_DATASET_ID.transactions_with_kyc\` AS
SELECT
  -- Transaction data
  t.*,

  -- KYC enrichment
  kyc.FullName AS KYC_FullName,
  kyc.DateOfBirth,
  kyc.Nationality,
  kyc.Occupation,
  kyc.EstimatedAnnualIncome,
  kyc.RiskRating AS KYC_RiskRating,
  kyc.RiskFactors,
  kyc.PEPFlag,
  kyc.SanctionMatch,
  kyc.AdverseMediaFlag,
  kyc.LastKYCReview,
  kyc.NextReviewDue,
  kyc.CustomerStatus,
  kyc.LatestRiskScore,
  kyc.LatestOverallRating,
  kyc.TotalDocuments,
  kyc.VerifiedDocuments,
  kyc.HasUBO,
  kyc.TotalUBOs,
  kyc.UBOWithPEP,
  kyc.LastReviewDate,
  kyc.LastReviewOutcome,
  kyc.EscalationCount

FROM \`$GCP_PROJECT_ID.$BQ_DATASET_ID.$BQ_CONSOLIDATED_TABLE\` t
LEFT JOIN \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.kyc_profiles_all\` kyc
  ON t.CustomerID = kyc.CustomerID
"

echo ""
echo "="*80
echo "✓ COMPLETE SETUP FINISHED!"
echo "="*80
echo ""
echo "Fraud Detection Dataset: $BQ_DATASET_ID"
echo "  - $BQ_CONSOLIDATED_TABLE (transaction data)"
echo ""
echo "KYC Dataset: $BQ_KYC_DATASET"
echo "  - kyc_profiles_all (customer KYC data)"
echo ""
echo "Unified View: $BQ_DATASET_ID.transactions_with_kyc"
echo "  - Combines transaction + KYC data for comprehensive analysis"
echo ""
echo "View your data:"
echo "  bq ls $BQ_DATASET_ID"
echo "  bq ls $BQ_KYC_DATASET"
echo ""
echo "Test queries:"
echo "  # High-risk customers with suspicious transactions"
echo "  bq query --use_legacy_sql=false 'SELECT CustomerID, CustomerName, KYC_RiskRating, PEPFlag, COUNT(*) as txn_count FROM \`$GCP_PROJECT_ID.$BQ_DATASET_ID.transactions_with_kyc\` WHERE KYC_RiskRating = \"High\" OR PEPFlag = 1 GROUP BY 1,2,3,4 LIMIT 10'"
echo ""
echo "  # View KYC data quality"
echo "  bq query --use_legacy_sql=false 'SELECT * FROM \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.kyc_data_quality\`'"
echo ""
