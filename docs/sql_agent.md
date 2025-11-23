# SQL Agent (Transaction Analysis Agent)

## Overview

The **SQL Agent** ("Crea SQL") is a specialized query generation system for extracting transactional evidence and detecting suspicious activity patterns in financial data. It focuses on behavioral analysis and anomaly detection to identify potential money laundering, fraud, and other financial crimes.

## Location

- **Main Implementation**: [sql_agent/agent.py](../sql_agent/agent.py)
- **Description**: [sql_agent/description.txt](../sql_agent/description.txt)
- **Instructions**: [sql_agent/instruction.txt](../sql_agent/instruction.txt)

## Purpose and Capabilities

### Primary Responsibilities

1. **Transactional Evidence Extraction**
   - Query generation for transaction data retrieval
   - Customer transaction history analysis
   - Merchant transaction pattern analysis

2. **Money Laundering Pattern Detection**
   - **Structuring**: Transactions just below reporting thresholds
   - **Rapid Movement**: High-velocity transactions
   - **Unusual Volumes**: Large deviations from baseline behavior
   - **Layering**: Complex transaction chains

3. **Fraud Indicator Analysis**
   - High anomaly score identification
   - Fraud flag correlation
   - Suspicious activity pattern detection

4. **Risk Scoring and Metrics**
   - Anomaly score aggregation (0.0-1.0 scale)
   - Fraud indicator counts
   - Transaction velocity calculations
   - Amount-based risk thresholds

5. **Merchant Risk Analysis**
   - Merchant concentration patterns
   - High-risk merchant identification
   - Geographic merchant analysis
   - Category-based transaction patterns

6. **Evidence for UR Generation**
   - Structured data for Unusual Reports (Reportes de Operación Inusual)
   - Temporal pattern documentation
   - Quantitative metrics for compliance reporting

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

# Create SQL agent
root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',  # Note: Named 'root_agent' in implementation
    description=load_file('sql_agent/description.txt'),
    instruction=load_file('sql_agent/instruction.txt'),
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

**Primary Table**: `fraud_transactions_all`

This is a consolidated, denormalized BigQuery table created by the [fraud detection setup script](../scripts/setup_fraud_detection.sh) that joins data from:
- `transaction_records` - Base transaction data
- `transaction_metadata` - Timestamps and merchant info
- `amount_data` - Transaction amounts
- `anomaly_scores` - ML-generated risk scores
- `transaction_category_labels` - Transaction categories
- `fraud_indicators` - Fraud flags
- `customer_data` - Customer information
- `account_activity` - Account metadata
- `suspicious_activity` - Suspicious flags
- `merchant_data` - Merchant details

## Data Schema

### Transaction Fields

| Field | Type | Description |
|-------|------|-------------|
| `TransactionID` | INT64 | Unique transaction identifier |
| `Amount` | FLOAT64 | Transaction amount |
| `TransactionAmount` | FLOAT64 | Alternative amount field (same as Amount) |
| `Timestamp` | TIMESTAMP | Transaction date and time |

### Customer Fields

| Field | Type | Description |
|-------|------|-------------|
| `CustomerID` | INT64 | Unique customer identifier (links to KYC data) |
| `CustomerName` | STRING | Customer full name |
| `CustomerAge` | INT64 | Customer age |
| `CustomerAddress` | STRING | Customer address |
| `AccountBalance` | FLOAT64 | Current account balance |
| `LastLogin` | TIMESTAMP | Last account login timestamp |
| `SuspiciousFlag` | INT64 | Suspicious activity flag (0=no, 1=yes) |

### Merchant Fields

| Field | Type | Description |
|-------|------|-------------|
| `MerchantID` | INT64 | Unique merchant identifier |
| `MerchantName` | STRING | Merchant business name |
| `MerchantLocation` | STRING | Merchant location/address |

### Risk Indicators

| Field | Type | Description |
|-------|------|-------------|
| `FraudIndicator` | INT64 | Fraud detection flag (0=clean, 1=fraud) |
| `AnomalyScore` | FLOAT64 | ML anomaly score (0.0-1.0, higher = more suspicious) |
| `Category` | STRING | Transaction category: Food, Retail, Travel, Online, Other |

## Query Generation Patterns

The SQL Agent generates sophisticated queries to detect various suspicious patterns:

### 1. Structuring Detection

**Use Case**: Identify customers making multiple transactions just below reporting thresholds

**Pattern**: Multiple transactions between $9,000-$9,999 within short time windows

```sql
WITH customer_transactions AS (
  SELECT
    CustomerID,
    CustomerName,
    COUNT(*) as txn_count,
    SUM(Amount) as total_amount,
    MIN(Amount) as min_amount,
    MAX(Amount) as max_amount,
    MIN(Timestamp) as first_txn,
    MAX(Timestamp) as last_txn,
    TIMESTAMP_DIFF(MAX(Timestamp), MIN(Timestamp), HOUR) as time_window_hours
  FROM `fraud_transactions_all`
  WHERE Amount BETWEEN 9000 AND 9999
    AND Timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
  GROUP BY CustomerID, CustomerName
  HAVING txn_count >= 3
)
SELECT
  CustomerID,
  CustomerName,
  txn_count,
  total_amount,
  min_amount,
  max_amount,
  time_window_hours,
  ROUND(total_amount / txn_count, 2) as avg_amount
FROM customer_transactions
ORDER BY txn_count DESC, total_amount DESC
LIMIT 50
```

### 2. High-Risk Customer Profile

**Use Case**: Identify customers with multiple fraud indicators and high anomaly scores

```sql
SELECT
  CustomerID,
  CustomerName,
  AccountBalance,
  SuspiciousFlag,
  COUNT(*) as total_transactions,
  SUM(CASE WHEN FraudIndicator = 1 THEN 1 ELSE 0 END) as fraud_count,
  SUM(CASE WHEN AnomalyScore > 0.7 THEN 1 ELSE 0 END) as high_anomaly_count,
  AVG(AnomalyScore) as avg_anomaly_score,
  SUM(Amount) as total_transaction_value,
  MIN(Timestamp) as first_transaction,
  MAX(Timestamp) as last_transaction
FROM `fraud_transactions_all`
WHERE AnomalyScore > 0.7
   OR FraudIndicator = 1
   OR SuspiciousFlag = 1
GROUP BY CustomerID, CustomerName, AccountBalance, SuspiciousFlag
HAVING fraud_count > 0 OR avg_anomaly_score > 0.8
ORDER BY avg_anomaly_score DESC, fraud_count DESC
LIMIT 50
```

### 3. Transaction Velocity Analysis

**Use Case**: Detect unusual transaction frequency patterns

```sql
WITH transaction_velocity AS (
  SELECT
    CustomerID,
    CustomerName,
    DATE(Timestamp) as txn_date,
    COUNT(*) as daily_txn_count,
    SUM(Amount) as daily_total,
    AVG(AnomalyScore) as daily_avg_anomaly
  FROM `fraud_transactions_all`
  WHERE Timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
  GROUP BY CustomerID, CustomerName, DATE(Timestamp)
)
SELECT
  CustomerID,
  CustomerName,
  COUNT(DISTINCT txn_date) as active_days,
  SUM(daily_txn_count) as total_transactions,
  AVG(daily_txn_count) as avg_daily_txns,
  MAX(daily_txn_count) as max_daily_txns,
  SUM(daily_total) as total_volume,
  AVG(daily_avg_anomaly) as avg_anomaly_score
FROM transaction_velocity
GROUP BY CustomerID, CustomerName
HAVING max_daily_txns >= 10
   OR avg_daily_txns >= 5
ORDER BY max_daily_txns DESC, avg_daily_txns DESC
LIMIT 50
```

### 4. Merchant Risk Analysis

**Use Case**: Identify high-risk merchants based on fraud patterns

```sql
SELECT
  MerchantID,
  MerchantName,
  MerchantLocation,
  Category,
  COUNT(DISTINCT CustomerID) as unique_customers,
  COUNT(*) as total_transactions,
  SUM(Amount) as total_volume,
  AVG(Amount) as avg_transaction_amount,
  AVG(AnomalyScore) as avg_risk_score,
  SUM(CASE WHEN FraudIndicator = 1 THEN 1 ELSE 0 END) as fraud_transactions,
  SUM(CASE WHEN SuspiciousFlag = 1 THEN 1 ELSE 0 END) as suspicious_transactions
FROM `fraud_transactions_all`
WHERE Timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
GROUP BY MerchantID, MerchantName, MerchantLocation, Category
HAVING fraud_transactions > 5
   OR avg_risk_score > 0.6
ORDER BY fraud_transactions DESC, avg_risk_score DESC
LIMIT 50
```

### 5. Unusual Amount Patterns

**Use Case**: Detect transactions with amounts significantly different from customer baseline

```sql
WITH customer_baselines AS (
  SELECT
    CustomerID,
    AVG(Amount) as avg_amount,
    STDDEV(Amount) as stddev_amount
  FROM `fraud_transactions_all`
  WHERE Timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
  GROUP BY CustomerID
  HAVING COUNT(*) >= 10  -- Minimum transactions for baseline
)
SELECT
  t.TransactionID,
  t.CustomerID,
  t.CustomerName,
  t.Amount,
  t.Timestamp,
  t.Category,
  t.MerchantName,
  t.AnomalyScore,
  b.avg_amount,
  ROUND((t.Amount - b.avg_amount) / NULLIF(b.stddev_amount, 0), 2) as z_score
FROM `fraud_transactions_all` t
JOIN customer_baselines b ON t.CustomerID = b.CustomerID
WHERE ABS((t.Amount - b.avg_amount) / NULLIF(b.stddev_amount, 0)) > 3  -- 3 std deviations
  AND t.Timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
ORDER BY ABS((t.Amount - b.avg_amount) / NULLIF(b.stddev_amount, 0)) DESC
LIMIT 50
```

### 6. Merchant Concentration

**Use Case**: Identify customers with unusual concentration of transactions at specific merchants

```sql
WITH customer_merchant_activity AS (
  SELECT
    CustomerID,
    CustomerName,
    MerchantID,
    MerchantName,
    COUNT(*) as txn_count,
    SUM(Amount) as total_spent,
    AVG(AnomalyScore) as avg_anomaly
  FROM `fraud_transactions_all`
  WHERE Timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 60 DAY)
  GROUP BY CustomerID, CustomerName, MerchantID, MerchantName
),
customer_totals AS (
  SELECT
    CustomerID,
    SUM(txn_count) as total_txns
  FROM customer_merchant_activity
  GROUP BY CustomerID
)
SELECT
  cma.CustomerID,
  cma.CustomerName,
  cma.MerchantID,
  cma.MerchantName,
  cma.txn_count,
  ct.total_txns,
  ROUND(100.0 * cma.txn_count / ct.total_txns, 2) as concentration_pct,
  cma.total_spent,
  cma.avg_anomaly
FROM customer_merchant_activity cma
JOIN customer_totals ct ON cma.CustomerID = ct.CustomerID
WHERE cma.txn_count / ct.total_txns > 0.5  -- More than 50% with single merchant
  AND ct.total_txns >= 10
ORDER BY concentration_pct DESC, cma.txn_count DESC
LIMIT 50
```

## Usage Examples

### Example 1: Customer Transaction Analysis

**Request**: "Show all transactions for Customer 1009 with high anomaly scores"

**Generated Query**:
```sql
SELECT
  TransactionID,
  Amount,
  Timestamp,
  Category,
  MerchantName,
  MerchantLocation,
  AnomalyScore,
  FraudIndicator
FROM `fraud_transactions_all`
WHERE CustomerID = 1009
  AND AnomalyScore > 0.7
ORDER BY Timestamp DESC
```

### Example 2: Structuring Pattern Investigation

**Request**: "Find customers with structuring patterns in the last 30 days"

**Generated Query**: See [Structuring Detection](#1-structuring-detection) pattern above

### Example 3: High-Value Transaction Search

**Request**: "Show transactions above $10,000 for high-risk customers"

**Generated Query**:
```sql
SELECT
  t.TransactionID,
  t.CustomerID,
  t.CustomerName,
  t.Amount,
  t.Timestamp,
  t.Category,
  t.MerchantName,
  t.AnomalyScore,
  t.FraudIndicator
FROM `fraud_transactions_all` t
WHERE t.Amount > 10000
  AND (t.SuspiciousFlag = 1 OR t.AnomalyScore > 0.7)
ORDER BY t.Amount DESC, t.Timestamp DESC
LIMIT 100
```

## Evidence Quality Requirements

The SQL Agent ensures queries return high-quality evidence suitable for UR (Unusual Report) generation:

### 1. Comprehensive Context

**Customer Context**:
- CustomerID, CustomerName
- CustomerAge, CustomerAddress
- AccountBalance, LastLogin

**Transaction Details**:
- TransactionID, Amount, Timestamp
- Category, Merchant information
- FraudIndicator, AnomalyScore, SuspiciousFlag

### 2. Risk Metrics

**Aggregated Metrics**:
- Transaction counts (total, flagged, fraud)
- Amount aggregations (sum, average, min, max)
- Anomaly score statistics (average, max, count > threshold)
- Temporal metrics (time windows, velocity)

### 3. Pattern Indicators

**Detectable Patterns**:
- Structuring: Multiple transactions near thresholds
- Velocity: Transaction frequency anomalies
- Volume: Unusual amounts or deviations
- Concentration: Merchant or category clustering
- Temporal: Time-of-day or day-of-week patterns

### 4. Output Format

**Query Results Include**:
- Clear, descriptive column names (using `AS` aliases)
- Summary statistics where applicable
- Temporal context (date ranges, time windows)
- Risk classification (high/medium based on thresholds)
- Data quality notes (e.g., "15 high-risk customers identified")

## Best Practices and Constraints

### Data Privacy

- **Query Only Necessary Data**: Select only fields required for investigation
- **Purpose Limitation**: Use data exclusively for AML/CFT compliance purposes
- **Minimize Exposure**: Limit result sets with appropriate `WHERE` clauses

### Query Performance

- **Use WHERE Clauses**: Filter data to reduce scanning
- **Leverage Indexes**: Filter on indexed fields (CustomerID, Timestamp, AnomalyScore)
- **Limit Results**: Use `LIMIT` for large result sets
- **Date Filtering**: Use `TIMESTAMP_SUB()` for relative date ranges
- **Avoid SELECT ***: Specify columns explicitly

### Data Quality

- **NULL Handling**: Use `COALESCE()` or `NULLIF()` for nullable fields
- **Division by Zero**: Protect with `NULLIF(denominator, 0)`
- **Date/Time Functions**: Use `TIMESTAMP` functions for proper comparisons
- **Type Consistency**: Ensure correct data types in WHERE clauses and JOINs

### Read-Only Enforcement

The SQL Agent is configured with `WriteMode.BLOCKED`, preventing:
- `INSERT` operations
- `UPDATE` statements
- `DELETE` commands
- `DROP` or `TRUNCATE` operations
- Data Definition Language (DDL) modifications

## Integration with Multi-Agent System

### Communication Flow

```
AML Analyst Agent
        ↓
   [Request Transaction Analysis]
        ↓
    SQL Agent
        ↓
   [Generate & Execute Query]
        ↓
   [Return Transaction Evidence]
        ↓
AML Analyst Agent
```

### Request Examples from AML Analyst

**Request 1**: "Analyze transactions for Customer 1009 with high anomaly scores"
- SQL Agent generates query filtering CustomerID=1009 AND AnomalyScore > 0.7
- Returns transaction details with risk metrics

**Request 2**: "Find customers with structuring patterns in last 30 days"
- SQL Agent generates structuring detection query with time window
- Returns customers with multiple near-threshold transactions

**Request 3**: "Show transaction velocity for high-risk customers"
- SQL Agent generates velocity analysis with customer risk correlation
- Returns customers with unusual transaction frequency

### Response Format

The SQL Agent returns structured data containing:

1. **Query Summary**: Number of records, date range, filters applied
2. **Transaction Records**: Structured data for each matching transaction
3. **Risk Metrics**: Anomaly scores, fraud indicators, suspicious flags
4. **Aggregations**: Counts, sums, averages, temporal metrics
5. **Pattern Indicators**: Structuring, velocity, concentration findings
6. **Recommendations**: Suggestions for further investigation if applicable

## Error Handling

### Schema Mismatches

**Issue**: Requested field doesn't exist
**Response**: Reports available fields and suggests alternatives

**Example**:
```
Field 'TransactionRisk' not found.
Available risk fields: AnomalyScore, FraudIndicator, SuspiciousFlag
Did you mean 'AnomalyScore'?
```

### Empty Results

**Issue**: Query returns no data
**Response**: Confirms query execution, suggests broadening criteria

**Example**:
```
Query executed successfully but returned 0 results for Customer 1009 with AnomalyScore > 0.9.
Suggestion: Try lowering anomaly threshold to 0.7 or expanding date range.
```

### Query Timeouts

**Issue**: Complex query exceeds timeout
**Response**: Recommends optimizations

**Example**:
```
Query timeout. Recommendations:
1. Add date filter (e.g., last 90 days)
2. Filter by CustomerID range
3. Use LIMIT to reduce result set
4. Simplify aggregations or remove nested CTEs
```

## Configuration Requirements

### Environment Variables

```bash
# GCP Configuration
GCP_PROJECT_ID=your-gcp-project-id
GCP_REGION=us-central1

# BigQuery Configuration
BQ_DATASET_ID=fraud_detection
BQ_CONSOLIDATED_TABLE=fraud_transactions_all
```

### Authentication

The SQL Agent uses **Google Application Default Credentials**:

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

The SQL Agent includes a standalone testing function:

```python
def call_agent(query):
    """Execute SQL agent with a specific query"""
    async with InMemorySessionService() as session_service:
        session = await session_service.create_session()
        runner = AgentRunner(agent=root_agent)
        result = await runner.run(query=query, session=session)
        return result

# Example usage
if __name__ == '__main__':
    result = call_agent("Find structuring patterns for Customer 1009")
    print(result)
```

### Test Scenarios

1. **Customer Transactions**: "Get all transactions for Customer 1009"
2. **Structuring Detection**: "Find structuring patterns in last 30 days"
3. **High Anomaly Scores**: "Show transactions with anomaly score > 0.8"
4. **Fraud Indicators**: "List all flagged fraud transactions"
5. **Merchant Analysis**: "Identify high-risk merchants"
6. **Velocity Patterns**: "Find customers with high transaction velocity"
7. **Unusual Amounts**: "Detect transactions outside customer baseline"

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

The SQL Agent requires:
- **BigQuery Dataset**: Created by [setup_fraud_detection.sh](../scripts/setup_fraud_detection.sh)
- **Transactions Table**: `fraud_transactions_all` (consolidated table)
- **Linked Customer Data**: Customer IDs that link to KYC profiles

For setup instructions, see [Fraud Detection Setup Guide](fraud_detection_setup.md).

## Related Documentation

- [KYC Agent Documentation](kyc_agent.md) - Customer compliance profiles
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
