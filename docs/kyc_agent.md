# KYC Agent (Know Your Customer Agent)

## Overview

The **KYC Agent** ("Analista KYC") is a specialized data retrieval agent focused on extracting customer compliance and identity verification information from BigQuery. It acts as the first data enrichment layer in AML/CFT (Anti-Money Laundering/Counter-Terrorism Financing) investigations by providing comprehensive customer risk profiles, compliance status, and document verification data.

## Location

- **Main Implementation**: [kyc_agent/agent.py](../kyc_agent/agent.py)
- **Description**: [kyc_agent/description.txt](../kyc_agent/description.txt)
- **Instructions**: [kyc_agent/instruction.txt](../kyc_agent/instruction.txt)

## Purpose and Capabilities

### Primary Responsibilities

1. **Identity Verification Data Retrieval**
   - Customer names, date of birth, nationality, occupation
   - ID types and numbers
   - Residence information

2. **Risk Assessment Data**
   - Risk ratings (Low/Medium/High)
   - Latest risk scores (0.0-10.0 scale)
   - Risk assessment history

3. **Compliance Screening**
   - Politically Exposed Persons (PEP) flags
   - Sanction match detection
   - Adverse media flags

4. **KYC Status Monitoring**
   - KYC approval status (Approved/Pending/Expired/Rejected)
   - Last review dates
   - Next review due dates
   - Overdue review detection

5. **Document Verification**
   - Total document counts
   - Document verification status (Verified/Pending/Rejected/Expired)
   - Expired document identification

6. **Beneficial Ownership Intelligence**
   - Ultimate Beneficial Owner (UBO) data
   - UBO risk indicators (PEP flags, sanction matches)
   - Ownership structure complexity

## Architecture

### Agent Configuration

```python
from google.adk.agents import Agent
from google.adk.tools.bigquery import BigQueryToolset, WriteMode
from utils.file_loader import load_file

# Initialize BigQuery toolset with read-only access
bigquery_toolset = BigQueryToolset(
    project_id=os.getenv('GCP_PROJECT_ID'),
    write_mode=WriteMode.BLOCKED,  # Prevents data modification
)

# Create KYC agent
root_agent = Agent(
    model='gemini-2.5-flash',
    name='kyc_agent',
    description=load_file('kyc_agent/description.txt'),
    instruction=load_file('kyc_agent/instruction.txt'),
    tools=[bigquery_toolset],
)
```

### Tools and Access

**BigQuery Toolset Configuration**:
- **Access Mode**: Read-only (`WriteMode.BLOCKED`)
- **Purpose**: Prevents accidental or malicious data modification
- **Authentication**: Google Application Default Credentials
- **Project**: Configured via `GCP_PROJECT_ID` environment variable

### Data Source

**Primary Table**: `kyc_profiles_all`

This is a consolidated, denormalized BigQuery table created by the [KYC setup script](../scripts/setup_kyc_data.sh) that joins data from:
- `kyc_profiles` - Base customer identity and risk data
- `risk_assessments` - Historical risk scoring (latest scores)
- `kyc_documents` - Document verification status (aggregated counts)
- `beneficial_owners` - UBO data (aggregated counts and flags)
- `review_history` - KYC review audit trail (aggregated)

## Data Schema

### Identity Fields

| Field | Type | Description |
|-------|------|-------------|
| `CustomerID` | INT64 | Unique customer identifier (1001-2000) |
| `FullName` | STRING | Customer full name |
| `DateOfBirth` | DATE | Date of birth |
| `Age` | INT64 | Current age |
| `Nationality` | STRING | Customer nationality |
| `ResidenceCountry` | STRING | Country of residence |
| `IDType` | STRING | Type of identification document |
| `IDNumber` | STRING | Identification number |
| `Occupation` | STRING | Customer occupation |

### Financial Profile

| Field | Type | Description |
|-------|------|-------------|
| `EstimatedAnnualIncome` | FLOAT64 | Estimated annual income |
| `SourceOfFunds` | STRING | Declared source of funds |
| `EmployerName` | STRING | Current employer |

### Risk Indicators

| Field | Type | Description |
|-------|------|-------------|
| `RiskRating` | STRING | Risk classification: Low/Medium/High |
| `LatestRiskScore` | FLOAT64 | Most recent risk score (0.0-10.0, higher = riskier) |
| `PEPFlag` | BOOL | Politically Exposed Person indicator |
| `SanctionMatch` | BOOL | Sanctions list match indicator |
| `AdverseMediaFlag` | BOOL | Adverse media coverage indicator |

### Compliance Status

| Field | Type | Description |
|-------|------|-------------|
| `KYCStatus` | STRING | Approval status: Approved/Pending/Expired/Rejected |
| `LastKYCReviewDate` | DATE | Most recent KYC review date |
| `NextReviewDue` | DATE | Next scheduled review date |
| `OnboardingDate` | DATE | Customer onboarding date |

### Document Verification

| Field | Type | Description |
|-------|------|-------------|
| `TotalDocuments` | INT64 | Total documents on file |
| `VerifiedDocuments` | INT64 | Successfully verified documents |
| `PendingDocuments` | INT64 | Documents awaiting verification |
| `ExpiredDocuments` | INT64 | Expired documents |
| `RejectedDocuments` | INT64 | Rejected documents |

### Beneficial Ownership (Aggregated)

| Field | Type | Description |
|-------|------|-------------|
| `HasUBO` | BOOL | Has beneficial owner records |
| `TotalUBOs` | INT64 | Total beneficial owners |
| `UBOsWithPEP` | INT64 | UBOs with PEP flags |
| `UBOsWithSanctions` | INT64 | UBOs with sanction matches |

## Query Generation Patterns

The KYC Agent generates targeted SQL queries based on investigation requirements:

### 1. High-Risk Customer Profiles

**Use Case**: Identify customers with elevated risk indicators

```sql
SELECT
    CustomerID,
    FullName,
    RiskRating,
    LatestRiskScore,
    PEPFlag,
    SanctionMatch,
    AdverseMediaFlag,
    KYCStatus
FROM `kyc_profiles_all`
WHERE RiskRating = 'High'
   OR PEPFlag = TRUE
   OR SanctionMatch = TRUE
ORDER BY LatestRiskScore DESC
LIMIT 50
```

### 2. Expired/Overdue KYC Reviews

**Use Case**: Find customers requiring KYC review updates

```sql
SELECT
    CustomerID,
    FullName,
    KYCStatus,
    LastKYCReviewDate,
    NextReviewDue,
    ExpiredDocuments,
    CASE
        WHEN NextReviewDue < CURRENT_DATE() THEN 'OVERDUE'
        ELSE 'EXPIRED_DOCS'
    END AS Issue
FROM `kyc_profiles_all`
WHERE NextReviewDue < CURRENT_DATE()
   OR ExpiredDocuments > 0
ORDER BY NextReviewDue ASC
```

### 3. PEP with UBO Concerns

**Use Case**: Identify PEP customers with beneficial ownership risk indicators

```sql
SELECT
    CustomerID,
    FullName,
    PEPFlag,
    TotalUBOs,
    UBOsWithPEP,
    UBOsWithSanctions,
    RiskRating,
    LatestRiskScore
FROM `kyc_profiles_all`
WHERE PEPFlag = TRUE
  AND HasUBO = TRUE
  AND (UBOsWithPEP > 0 OR UBOsWithSanctions > 0)
ORDER BY LatestRiskScore DESC
```

### 4. Geographic Risk Analysis

**Use Case**: Aggregate risk by country/region

```sql
SELECT
    ResidenceCountry,
    COUNT(DISTINCT CustomerID) AS TotalCustomers,
    SUM(CASE WHEN RiskRating = 'High' THEN 1 ELSE 0 END) AS HighRiskCount,
    SUM(CASE WHEN PEPFlag = TRUE THEN 1 ELSE 0 END) AS PEPCount,
    SUM(CASE WHEN SanctionMatch = TRUE THEN 1 ELSE 0 END) AS SanctionCount,
    AVG(LatestRiskScore) AS AvgRiskScore
FROM `kyc_profiles_all`
GROUP BY ResidenceCountry
HAVING HighRiskCount > 0 OR PEPCount > 0 OR SanctionCount > 0
ORDER BY HighRiskCount DESC, AvgRiskScore DESC
```

### 5. Document Anomaly Detection

**Use Case**: Find customers with document verification issues

```sql
SELECT
    CustomerID,
    FullName,
    TotalDocuments,
    VerifiedDocuments,
    RejectedDocuments,
    ExpiredDocuments,
    KYCStatus
FROM `kyc_profiles_all`
WHERE RejectedDocuments >= 2
   OR (ExpiredDocuments > 0 AND KYCStatus != 'Approved')
ORDER BY RejectedDocuments DESC, ExpiredDocuments DESC
```

## Usage Examples

### Example 1: Customer-Specific KYC Lookup

**Request**: "Retrieve KYC profile for Customer 1009"

**Generated Query**:
```sql
SELECT *
FROM `kyc_profiles_all`
WHERE CustomerID = 1009
```

**Expected Response**:
- Complete customer profile with all KYC fields
- Risk rating and latest risk score
- PEP, sanction, and adverse media flags
- Document verification summary
- Beneficial ownership information

### Example 2: High-Risk Customer Investigation

**Request**: "Find all high-risk customers with PEP flags or sanction matches"

**Generated Query**:
```sql
SELECT
    CustomerID,
    FullName,
    Nationality,
    RiskRating,
    LatestRiskScore,
    PEPFlag,
    SanctionMatch,
    KYCStatus,
    LastKYCReviewDate
FROM `kyc_profiles_all`
WHERE RiskRating = 'High'
  AND (PEPFlag = TRUE OR SanctionMatch = TRUE)
ORDER BY LatestRiskScore DESC
```

### Example 3: Compliance Monitoring

**Request**: "Show customers with expired KYC and high risk ratings"

**Generated Query**:
```sql
SELECT
    CustomerID,
    FullName,
    RiskRating,
    KYCStatus,
    LastKYCReviewDate,
    NextReviewDue,
    ExpiredDocuments
FROM `kyc_profiles_all`
WHERE KYCStatus = 'Expired'
  AND RiskRating IN ('High', 'Medium')
ORDER BY LastKYCReviewDate ASC
```

## Best Practices and Constraints

### Data Privacy

- **Query Only Necessary Data**: Select only fields required for investigation
- **Purpose Limitation**: Use data exclusively for AML/CFT compliance purposes
- **Minimize Exposure**: Limit result sets with appropriate `WHERE` clauses

### Query Performance

- **Use WHERE Clauses**: Filter data to reduce scanning
- **Leverage Indexes**: Filter on indexed fields (CustomerID, RiskRating, PEPFlag)
- **Limit Results**: Use `LIMIT` for large result sets
- **Avoid SELECT ***: Specify columns explicitly when possible

### Data Quality

- **NULL Handling**: Use `COALESCE()` or `IS NOT NULL` for nullable fields
- **Date Comparisons**: Use `CURRENT_DATE()` for relative date filtering
- **Type Consistency**: Ensure correct data types in WHERE clauses

### Read-Only Enforcement

The KYC Agent is configured with `WriteMode.BLOCKED`, preventing:
- `INSERT` operations
- `UPDATE` statements
- `DELETE` commands
- `DROP` or `TRUNCATE` operations
- Data Definition Language (DDL) modifications

Any attempt to execute write operations will be blocked by the BigQuery toolset.

## Integration with Multi-Agent System

### Communication Flow

```
AML Analyst Agent
        ↓
   [Request KYC Data]
        ↓
    KYC Agent
        ↓
   [Execute BigQuery Query]
        ↓
   [Return KYC Profile]
        ↓
AML Analyst Agent
```

### Request Examples from AML Analyst

**Request 1**: "Retrieve KYC profile for Customer 1009"
- KYC Agent queries `kyc_profiles_all` for CustomerID = 1009
- Returns complete profile with all risk indicators

**Request 2**: "Find high-risk customers with PEP flags"
- KYC Agent generates filtered query for RiskRating='High' AND PEPFlag=TRUE
- Returns list of matching customers with key fields

**Request 3**: "Show customers from high-risk countries with adverse media flags"
- KYC Agent generates geographic + risk filter query
- Returns customers matching criteria with country grouping

### Response Format

The KYC Agent returns structured data containing:

1. **Query Summary**: Number of records found, date range, filters applied
2. **Customer Records**: Structured data for each matching customer
3. **Risk Indicators**: Highlighted PEP flags, sanction matches, adverse media
4. **Compliance Status**: KYC status, review dates, document verification
5. **Recommendations**: Suggestions for further investigation if applicable

## Error Handling

### Schema Mismatches

**Issue**: Requested field doesn't exist
**Response**: Reports available fields and suggests alternatives

**Example**:
```
Field 'CustomerRiskLevel' not found.
Available risk fields: RiskRating, LatestRiskScore, PEPFlag, SanctionMatch
Did you mean 'RiskRating'?
```

### Empty Results

**Issue**: Query returns no data
**Response**: Confirms query execution, suggests broadening criteria

**Example**:
```
Query executed successfully but returned 0 results.
Suggestion: Try broadening date range or relaxing risk rating filter.
```

### Query Timeouts

**Issue**: Complex query exceeds timeout
**Response**: Recommends adding filters or limiting scope

**Example**:
```
Query timeout. Recommendations:
1. Add WHERE clause to filter by CustomerID range
2. Limit results with TOP 1000
3. Filter by specific date range (e.g., last 90 days)
```

## Configuration Requirements

### Environment Variables

```bash
# GCP Configuration
GCP_PROJECT_ID=your-gcp-project-id
GCP_REGION=us-central1

# BigQuery Configuration
BQ_DATASET_ID=fraud_detection_kyc
BQ_KYC_TABLE=kyc_profiles_all
```

### Authentication

The KYC Agent uses **Google Application Default Credentials**:

```bash
# Set up authentication
gcloud auth application-default login

# Verify project configuration
gcloud config set project YOUR_PROJECT_ID
```

### Required Permissions

The service account or user must have:
- `bigquery.jobs.create` - Execute queries
- `bigquery.tables.get` - Access table metadata
- `bigquery.tables.getData` - Read table data

## Testing

### Standalone Testing

The KYC Agent includes a standalone testing function:

```python
def call_agent(query):
    """Execute KYC agent with a specific query"""
    async with InMemorySessionService() as session_service:
        session = await session_service.create_session()
        runner = AgentRunner(agent=root_agent)
        result = await runner.run(query=query, session=session)
        return result

# Example usage
if __name__ == '__main__':
    result = call_agent("Find high-risk customers with PEP flags")
    print(result)
```

### Test Scenarios

1. **Customer Lookup**: "Get KYC profile for Customer 1009"
2. **Risk Filtering**: "Find customers with High risk rating"
3. **PEP Screening**: "Show all PEP customers"
4. **Sanction Matching**: "Find customers with sanction matches"
5. **Document Verification**: "List customers with expired documents"
6. **Geographic Analysis**: "Show customer risk by country"

## Dependencies

### Python Packages

```python
from google.adk.agents import Agent
from google.adk.tools.bigquery import BigQueryToolset, WriteMode
from google.adk.sessions import InMemorySessionService
from google.adk.runners import AgentRunner
from dotenv import load_dotenv
```

### Data Dependencies

The KYC Agent requires:
- **BigQuery Dataset**: Created by [setup_kyc_data.sh](../scripts/setup_kyc_data.sh)
- **KYC Profiles Table**: `kyc_profiles_all` (consolidated table)
- **Linked Customer Data**: Customer IDs must match fraud detection dataset

For setup instructions, see [Fraud Detection Setup Guide](fraud_detection_setup.md).

## Related Documentation

- [SQL Agent Documentation](sql_agent.md) - Transaction pattern analysis
- [AML Analyst Agent Documentation](aml_analyst_agent.md) - Risk orchestration
- [Report Agent Documentation](report_agent.md) - Compliance reporting
- [Fraud Detection Setup Guide](fraud_detection_setup.md) - Data setup
- [README.md](../README.md) - Project overview

## Support

For issues or questions:
1. Check [Fraud Detection Setup Guide](fraud_detection_setup.md) for data setup issues
2. Verify BigQuery permissions and authentication
3. Review agent logs for query errors
4. Test queries directly in BigQuery Console to isolate issues

---

**Last Updated**: October 2025
**Agent Version**: 1.0
**Model**: Gemini 2.5 Flash
