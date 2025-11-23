#!/bin/bash
set -e

# Load environment variables
source .env

echo "Setting up KYC dataset in BigQuery..."

# 1. Generate KYC data
echo "→ Generating KYC dummy data..."
python3 scripts/generate_kyc_data.py

# 2. Set GCP project
gcloud config set project $GCP_PROJECT_ID

# 3. Ensure GCS bucket exists (reuse from fraud detection)
echo "→ Verifying GCS bucket..."
gsutil ls gs://$GCS_BUCKET_NAME > /dev/null 2>&1 || {
    echo "  Creating GCS bucket..."
    gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://$GCS_BUCKET_NAME
}

# 4. Upload KYC CSVs to GCS
echo "→ Uploading KYC files to GCS..."
gsutil -m cp kyc_data/*.csv gs://$GCS_BUCKET_NAME/kyc_raw/

# 5. Create KYC BigQuery dataset
echo "→ Creating KYC BigQuery dataset..."
BQ_KYC_DATASET="${BQ_DATASET_ID}_kyc"
bq mk --dataset --location=$GCP_REGION $GCP_PROJECT_ID:$BQ_KYC_DATASET 2>/dev/null || echo "  Dataset $BQ_KYC_DATASET already exists"

# 6. Load each KYC CSV into BigQuery
echo "→ Loading KYC data into BigQuery tables..."
for csv in kyc_data/*.csv; do
    table=$(basename "$csv" .csv | tr '[:upper:]' '[:lower:]' | tr ' -' '_')
    echo "  Loading $table..."
    bq load --autodetect --source_format=CSV --skip_leading_rows=1 --replace \
        $BQ_KYC_DATASET.$table gs://$GCS_BUCKET_NAME/kyc_raw/$(basename "$csv")
done

# 7. Create consolidated KYC table
echo "→ Creating consolidated KYC table..."
bq query --use_legacy_sql=false "
CREATE OR REPLACE TABLE \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.kyc_profiles_all\` AS
SELECT
  -- Customer Identity
  kp.CustomerID,
  kp.FullName,
  kp.DateOfBirth,
  kp.Nationality,
  kp.IDType,
  kp.IDNumber,
  kp.IDExpiration,

  -- Occupation and Income
  kp.Occupation,
  kp.EmployerName,
  kp.SourceOfFunds,
  kp.EstimatedAnnualIncome,

  -- Risk Rating
  kp.RiskRating,
  kp.RiskFactors,
  kp.PEPFlag,
  kp.SanctionMatch,
  kp.AdverseMediaFlag,

  -- KYC Review Dates
  kp.LastKYCReview,
  kp.NextReviewDue,
  kp.ReviewerNotes,
  kp.OnboardingDate,
  kp.CustomerStatus,

  -- Latest Risk Assessment (using window function to get most recent)
  ra_latest.RiskScore AS LatestRiskScore,
  ra_latest.GeographicRisk,
  ra_latest.ProductRisk,
  ra_latest.BehaviorRisk,
  ra_latest.OverallRating AS LatestOverallRating,
  ra_latest.AssessmentDate AS LatestAssessmentDate,

  -- Document Summary
  doc_summary.TotalDocuments,
  doc_summary.VerifiedDocuments,
  doc_summary.PendingDocuments,
  doc_summary.RejectedDocuments,
  doc_summary.ExpiredDocuments,
  doc_summary.LastDocumentVerificationDate,

  -- Beneficial Ownership Summary
  ubo_summary.HasUBO,
  ubo_summary.TotalUBOs,
  ubo_summary.UBOWithPEP,
  ubo_summary.UBOWithSanction,

  -- Review History Summary
  rh_summary.TotalReviews,
  rh_summary.LastReviewDate,
  rh_summary.LastReviewType,
  rh_summary.LastReviewOutcome,
  rh_summary.EscalationCount,

  CURRENT_TIMESTAMP() as loaded_at

FROM \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.kyc_profiles\` kp

-- Latest Risk Assessment (most recent per customer)
LEFT JOIN (
  SELECT
    CustomerID,
    RiskScore,
    GeographicRisk,
    ProductRisk,
    BehaviorRisk,
    OverallRating,
    AssessmentDate,
    ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY AssessmentDate DESC) as rn
  FROM \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.risk_assessments\`
) ra_latest ON kp.CustomerID = ra_latest.CustomerID AND ra_latest.rn = 1

-- Document Summary
LEFT JOIN (
  SELECT
    CustomerID,
    COUNT(*) as TotalDocuments,
    SUM(CASE WHEN VerificationStatus = 'Verified' THEN 1 ELSE 0 END) as VerifiedDocuments,
    SUM(CASE WHEN VerificationStatus = 'Pending' THEN 1 ELSE 0 END) as PendingDocuments,
    SUM(CASE WHEN VerificationStatus = 'Rejected' THEN 1 ELSE 0 END) as RejectedDocuments,
    SUM(CASE WHEN VerificationStatus = 'Expired' THEN 1 ELSE 0 END) as ExpiredDocuments,
    MAX(VerificationDate) as LastDocumentVerificationDate
  FROM \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.kyc_documents\`
  GROUP BY CustomerID
) doc_summary ON kp.CustomerID = doc_summary.CustomerID

-- UBO Summary
LEFT JOIN (
  SELECT
    CustomerID,
    TRUE as HasUBO,
    COUNT(*) as TotalUBOs,
    SUM(CASE WHEN PEPFlag = 1 THEN 1 ELSE 0 END) as UBOWithPEP,
    SUM(CASE WHEN SanctionMatch IS NOT NULL THEN 1 ELSE 0 END) as UBOWithSanction
  FROM \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.beneficial_owners\`
  GROUP BY CustomerID
) ubo_summary ON kp.CustomerID = ubo_summary.CustomerID

-- Review History Summary
LEFT JOIN (
  SELECT
    CustomerID,
    COUNT(*) as TotalReviews,
    MAX(ReviewDate) as LastReviewDate,
    ARRAY_AGG(ReviewType ORDER BY ReviewDate DESC LIMIT 1)[OFFSET(0)] as LastReviewType,
    ARRAY_AGG(ReviewOutcome ORDER BY ReviewDate DESC LIMIT 1)[OFFSET(0)] as LastReviewOutcome,
    SUM(CASE WHEN ReviewOutcome = 'Escalated' THEN 1 ELSE 0 END) as EscalationCount
  FROM \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.review_history\`
  GROUP BY CustomerID
) rh_summary ON kp.CustomerID = rh_summary.CustomerID
"

echo "→ Creating KYC data quality view..."
bq query --use_legacy_sql=false "
CREATE OR REPLACE VIEW \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.kyc_data_quality\` AS
SELECT
  COUNT(*) as TotalCustomers,
  SUM(CASE WHEN RiskRating = 'Low' THEN 1 ELSE 0 END) as LowRiskCount,
  SUM(CASE WHEN RiskRating = 'Medium' THEN 1 ELSE 0 END) as MediumRiskCount,
  SUM(CASE WHEN RiskRating = 'High' THEN 1 ELSE 0 END) as HighRiskCount,
  SUM(CASE WHEN PEPFlag = 1 THEN 1 ELSE 0 END) as PEPCount,
  SUM(CASE WHEN AdverseMediaFlag = 1 THEN 1 ELSE 0 END) as AdverseMediaCount,
  SUM(CASE WHEN SanctionMatch IS NOT NULL THEN 1 ELSE 0 END) as SanctionMatchCount,
  SUM(CASE WHEN VerifiedDocuments > 0 THEN 1 ELSE 0 END) as CustomersWithVerifiedDocs,
  SUM(CASE WHEN HasUBO = TRUE THEN 1 ELSE 0 END) as CustomersWithUBO,
  AVG(LatestRiskScore) as AvgRiskScore,
  AVG(TotalReviews) as AvgReviewsPerCustomer
FROM \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.kyc_profiles_all\`
"

# 8. Display summary
echo ""
echo "✓ KYC setup complete!"
echo ""
echo "BigQuery Dataset: $BQ_KYC_DATASET"
echo "Tables created:"
echo "  - kyc_profiles (raw customer KYC data)"
echo "  - kyc_documents (document verification)"
echo "  - beneficial_owners (UBO data)"
echo "  - risk_assessments (historical risk scores)"
echo "  - review_history (KYC review audit trail)"
echo "  - kyc_profiles_all (consolidated table for agent queries)"
echo "  - kyc_data_quality (data quality metrics view)"
echo ""
echo "View your data:"
echo "  bq ls $BQ_KYC_DATASET"
echo "  bq query --use_legacy_sql=false 'SELECT * FROM \`$GCP_PROJECT_ID.$BQ_KYC_DATASET.kyc_data_quality\`'"
echo ""
