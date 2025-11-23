# Report Agent (Analista Redactor)

## Overview

The **Report Agent** ("Analista Redactor") is a specialized compliance reporting system that transforms risk assessment findings into formal, regulatory-compliant AML/CFT reports. It serves as the final output layer in the investigation workflow, generating professional documentation for Mexican regulatory authorities (CNBV/UIF) in accordance with Mexican anti-money laundering regulations.

## Location

- **Main Implementation**: [report_agent/agent.py](../report_agent/report_agent.py)
- **Description**: [report_agent/description.txt](../report_agent/description.txt)
- **Instructions**: [report_agent/instruction.txt](../report_agent/instruction.txt)

## Purpose and Capabilities

### Primary Responsibilities

1. **Suspicious Activity Report (SAR) Generation**
   - Create formal Reportes de Operación Inusual (UR) for HIGH/CRITICAL risk cases
   - Document potential money laundering, terrorism financing, fraud, or sanctions violations
   - Follow CNBV/UIF regulatory templates and requirements

2. **No-Risk Report Generation**
   - Generate clearance reports for LOW-risk investigations
   - Document thorough investigation with no significant findings
   - Provide audit trail for due diligence performed

3. **Regulatory Compliance**
   - Ensure reports meet Mexican regulatory standards
   - Include all mandatory sections and disclaimers
   - Maintain bilingual format (Spanish/English) as required
   - Provide proper evidence documentation

4. **Evidence Transformation**
   - Convert raw technical data into professional narratives
   - Integrate findings from multiple sources (negative news, KYC, transactions)
   - Create clear, actionable compliance documentation

5. **Audit Trail Creation**
   - Document investigation process and findings
   - Maintain evidence chain for regulatory review
   - Support internal and external audits

## Architecture

### Agent Configuration

```python
from google.adk.agents import Agent
from google.adk.tools import AgentTool
from utils.file_loader import load_file

# Import AML Analyst agent
from aml_analyst_agent.agent import root_agent as aml_analyst_agent

# Wrap AML Analyst as tool
aml_analyst_tool = AgentTool(agent=aml_analyst_agent)

# Create Report Agent
root_agent = Agent(
    model='gemini-2.5-flash',
    name='report_agent',
    description=load_file('report_agent/description.txt'),
    instruction=load_file('report_agent/instruction.txt'),
    tools=[
        aml_analyst_tool,  # AML Analyst agent for risk assessment data
    ],
)
```

### Communication Flow

```
User Request
     ↓
Report Agent
     ↓
[Request Risk Assessment]
     ↓
AML Analyst Agent
     ↓
[Orchestrate Investigation]
     ├─ Negative News Agent
     ├─ KYC Agent
     └─ SQL Agent
     ↓
[Return Comprehensive Assessment]
     ↓
Report Agent
     ↓
[Determine Report Type]
     ├─ HIGH/CRITICAL → SAR (Template 1)
     └─ LOW → No-Risk Report (Template 2)
     ↓
[Populate Template with Evidence]
     ↓
Formal Compliance Report
```

## Tools and Capabilities

### AML Analyst Agent Tool

**Purpose**: Request comprehensive risk assessments that integrate negative news, KYC profiles, and transaction analysis

**Request Types**:

**Customer-Specific Investigation**:
```python
"Investigate Customer 1009 for AML risks"
```

**Pattern-Based Investigation**:
```python
"Find high-risk customers with recent suspicious transactions"
```

**Expected Output**:
- Overall risk level (CRITICAL/HIGH/MEDIUM/LOW)
- Negative news findings with severity and categories
- KYC compliance profile with risk indicators
- Transaction analysis with patterns and metrics
- Integrated assessment with recommendations

**For detailed documentation**, see [AML Analyst Agent Documentation](aml_analyst_agent.md)

## Report Templates

### Template 1: Suspicious Activity Report (SAR)

**Used When**: HIGH or CRITICAL risk with evidence of potential money laundering, terrorism financing, fraud, or sanctions violations

#### Report Structure

**SECTION I: Reporting Institution Information**

```
Institution: [Institution Name]
Registration Number: [Number]
Compliance Department: [Department Name]
Compliance Officer: [Name]
Detection Date: [Date]
```

**SECTION II: Subject/Customer Information**

```
Customer ID: [ID]
Full Name: [Name]
Date of Birth: [DOB]
Nationality: [Country]
Residence Country: [Country]
Occupation: [Occupation]
ID Type: [Type]
ID Number: [Number]
Relationship with Institution: [Customer/Account Holder]
Relationship Start Date: [Onboarding Date]
```

**SECTION III: Risk Classification**

```
Risk Level: [CRÍTICO / ALTO / MEDIO]

Identified Risk Categories (check all that apply):
☐ Lavado de Dinero / Money Laundering
☐ Financiamiento al Terrorismo / Terrorism Financing
☐ Fraude / Fraud
☐ Corrupción / Corruption
☐ Evasión de Sanciones / Sanctions Evasion
☐ Otro / Other: [Specify]
```

**SECTION IV: Compliance Profile (KYC)**

```
KYC Risk Rating: [High/Medium/Low]
Latest Risk Score: [0.0-10.0]

Red Flags Identified:
☐ Politically Exposed Person (PEP)
☐ Sanctions List Match
☐ Adverse Media Coverage
☐ [Other flags as applicable]

KYC Status: [Approved/Pending/Expired/Rejected]
Last KYC Review Date: [Date]
Next Review Due: [Date]

Document Verification Status:
- Total Documents: [N]
- Verified: [N]
- Pending: [N]
- Rejected: [N]
- Expired: [N]

Beneficial Ownership:
- Has UBOs: [Yes/No]
- Total UBOs: [N]
- UBOs with PEP Flags: [N]
- UBOs with Sanction Matches: [N]

KYC Observations:
[Detailed notes on compliance status, concerns, or anomalies]
```

**SECTION V: Adverse Media Findings**

```
Negative News Search Results:
- Number of Articles Identified: [N]
- Overall Severity: [HIGH/MEDIUM/LOW]

Key Articles:

1. Title: [Article Title]
   Source: [Publication], Date: [YYYY-MM-DD]
   Severity: [HIGH/MEDIUM/LOW]
   Category: [Money Laundering/Fraud/Sanctions/Corruption/Other]

   Summary:
   [Brief summary with direct quotes from article]

   Relevance:
   [Explanation of how this article relates to customer and investigation]

2. [Additional articles as applicable]

Adverse Media Assessment:
[Overall evaluation of negative news findings and implications for risk]
```

**SECTION VI: Transactional Analysis**

```
Analysis Period: [Start Date] to [End Date]

Transaction Overview:
- Total Transactions Reviewed: [N]
- Flagged Transactions: [N]
- Transactions with Fraud Indicators: [N]

Risk Metrics:
- Total Transaction Volume: $[Amount]
- Average Anomaly Score: [0.0-1.0]
- Highest Anomaly Score: [0.0-1.0]

Suspicious Patterns Detected:

1. Structuring (if applicable):
   - Number of Transactions: [N]
   - Amount Range: $[Min] - $[Max]
   - Time Window: [Hours/Days]
   - Total Amount: $[Sum]
   - Pattern Description: [Details]

2. Unusual Velocity (if applicable):
   - Transaction Frequency: [N] transactions in [Time Period]
   - Deviation from Baseline: [X]% increase
   - Pattern Description: [Details]

3. Atypical Amounts (if applicable):
   - Unusual Transactions: [N]
   - Statistical Deviation: [Z-score or standard deviations]
   - Pattern Description: [Details]

4. Merchant Concentration (if applicable):
   - Primary Merchant: [Name]
   - Concentration: [X]% of transactions
   - Pattern Description: [Details]

Transaction Detail Table:

| TxnID | Date | Amount | Category | Merchant | Anomaly Score | Fraud Flag |
|-------|------|--------|----------|----------|---------------|------------|
| [ID]  | [Date] | $[Amt] | [Cat] | [Merchant] | [Score] | [Yes/No] |
[Additional rows as needed]

Transactional Assessment:
[Overall evaluation of transaction patterns and risk indicators]
```

**SECTION VII: Description of Suspicious Activity**

```
Comprehensive Narrative:

[This section provides a detailed, integrated narrative that connects findings
from all sources. It should include:]

1. Customer Profile and Relationship:
   - Customer background and relationship with institution
   - Account opening details and stated purpose
   - Historical behavior and risk profile changes

2. Adverse Media Findings and Implications:
   - Summary of negative news articles with direct quotes
   - Severity assessment and categorization
   - Connection to current investigation
   - Temporal correlation with transaction patterns

3. Transactional Patterns and Anomalies:
   - Detailed description of suspicious patterns
   - Comparison to customer baseline behavior
   - Specific transactions of concern with details
   - Merchant relationships and unusual concentrations
   - Velocity and timing anomalies

4. Connection Between Sources:
   - How negative news correlates with KYC flags
   - Link between adverse media dates and transaction spikes
   - Consistency/inconsistency across data sources
   - Supporting or contradicting evidence

5. Specific Red Flags and Regulatory Concerns:
   - AML/CFT typology indicators (FATF/GAFI)
   - Threshold breaches (reporting requirements)
   - Sanctions violations (if applicable)
   - Document anomalies or verification failures
   - Geographic risk factors

6. Temporal Analysis:
   - Timeline of events showing progression
   - Escalation or de-escalation of risk indicators
   - Recent developments requiring immediate attention

[Example narrative length: 3-5 paragraphs minimum, comprehensive but concise]
```

**SECTION VIII: Integrated Risk Assessment**

```
Overall Risk Level: [CRÍTICO / ALTO / MEDIO]

Key Risk Indicators:
1. [Indicator with supporting evidence and data source]
2. [Indicator with supporting evidence and data source]
3. [Indicator with supporting evidence and data source]

Red Flags Summary:
☑ [Flag 1]: [Evidence]
☑ [Flag 2]: [Evidence]
☑ [Flag 3]: [Evidence]

Typology Analysis:
Money Laundering Typology: [FATF/GAFI typology if applicable]
Description: [How observed patterns match known typologies]
Regulatory Reference: [Relevant regulations or guidance]

Risk Justification:
[Explanation of why this risk level was assigned, citing specific thresholds,
regulatory requirements, and evidence]
```

**SECTION IX: Actions Taken**

```
Timeline:
- Suspicious Activity Identified: [Date]
- Investigation Initiated: [Date]
- Escalation to Compliance: [Date]
- Report Generated: [Date]

Measures Implemented:
☐ Enhanced monitoring activated
☐ Transaction limits applied
☐ Account frozen/restricted
☐ Additional documentation requested
☐ Enhanced due diligence (EDD) initiated
☐ Internal investigation completed
☐ Other: [Specify]

Documentation Attached:
☐ Transaction logs (Annex C)
☐ KYC profile (Annex A)
☐ Negative news articles (Annex B)
☐ Communication records
☐ Other supporting documentation: [List]
```

**SECTION X: Recommendation and Follow-up**

```
Recommendation: IMMEDIATE UR FILING REQUIRED

Rationale:
[Specific legal requirements cited (LFPIORPI, CNBV regulations)]
[Risk thresholds breached]
[Regulatory reporting obligations]

Suggested Actions:
1. [Specific action]: [Timeline]
   Responsibility: [Role/Department]

2. [Specific action]: [Timeline]
   Responsibility: [Role/Department]

3. [Specific action]: [Timeline]
   Responsibility: [Role/Department]

Follow-up Plan:
- Monitoring Frequency: [Daily/Weekly/Monthly]
- Metrics to Monitor: [List specific metrics]
- Review Criteria: [Conditions for re-assessment]
- Escalation Conditions: [Thresholds for further action]
- Next Review Date: [Date]
```

**SECTION XI: Certification**

```
This report has been prepared in accordance with Mexican AML/CFT regulations
(Ley Federal para la Prevención e Identificación de Operaciones con Recursos
de Ilícita Procedencia - LFPIORPI) and CNBV Disposiciones de Carácter General
en Materia de PLD/FT.

Prepared by:
Name: [Analyst Name]
Position: AML Analyst
Date: [Date]
Signature: _______________________

Reviewed and Approved by:
Name: [Compliance Officer Name]
Position: Chief Compliance Officer
Date: [Date]
Signature: _______________________

CONFIDENTIALITY NOTICE:
This report contains confidential information protected by Mexican banking
secrecy laws and AML/CFT regulations. Unauthorized disclosure is prohibited
and may result in legal penalties.

Este reporte contiene información confidencial protegida por las leyes de
secreto bancario y regulaciones PLD/FT de México. La divulgación no autorizada
está prohibida y puede resultar en sanciones legales.
```

**APPENDICES**

```
Anexo A: Detailed KYC Profile
[Complete KYC data export from kyc_profiles_all]

Anexo B: Adverse Media Articles
[Full text or links to negative news articles with metadata]

Anexo C: Complete Transaction Log
[Detailed transaction data for analysis period]

Anexo D: Additional Documentary Evidence
[Supporting documents, screenshots, communications, etc.]
```

---

### Template 2: No-Risk Report

**Used When**: LOW risk classification with no significant adverse findings

#### Report Structure

**SECTION I: Institution Information**

```
Institution: [Institution Name]
Compliance Department: [Department]
Analyst: [Name]
Investigation Date: [Date]
```

**SECTION II: Investigation Subject**

```
Customer ID: [ID]
Customer Name: [Name]
Investigation Trigger: [Reason for investigation]
Investigation Start Date: [Date]
Investigation Completion Date: [Date]
```

**SECTION III: Investigation Scope**

```
Data Sources Consulted:
☑ Negative news and adverse media databases
☑ KYC compliance profiles and risk assessments
☑ Transaction records and behavioral analysis
☑ Sanctions and PEP lists
☑ Internal monitoring systems

Analysis Period: [Start Date] to [End Date]
Total Data Points Reviewed: [Number]
```

**SECTION IV: Findings**

**4.1 Adverse Media Search**

```
Result: NO ADVERSE NEWS IDENTIFIED

Search Criteria:
- Customer ID: [ID]
- Customer Name: [Name]
- Keywords: money laundering, fraud, sanctions, corruption, terrorism financing
- Date Range: [Range]
- Sources Searched: [List of databases/sources]

Conclusion:
No articles linking the customer to illicit activities, sanctions violations,
or adverse media were identified in the comprehensive search.
```

**4.2 Compliance Profile (KYC)**

```
KYC Risk Rating: [Low/Medium]
Latest Risk Score: [Score] (Low risk range)

Compliance Flags:
☐ PEP (Politically Exposed Person): NO
☐ Sanctions Match: NO
☐ Adverse Media: NO

KYC Status: [Approved/Current]
Last Review Date: [Date]
Next Review Due: [Date]

Document Verification:
- Total Documents: [N]
- Verified Documents: [N]
- All required documentation current and verified

Beneficial Ownership:
- [Either "Not applicable" or "UBO information verified and current"]

Conclusion:
Customer's KYC profile is complete, up-to-date, and shows no elevated risk
indicators. All compliance flags are clear.
```

**4.3 Transaction Analysis**

```
Analysis Period: [Start Date] to [End Date]
Total Transactions: [N]
Flagged Transactions: [0 or minimal number]

Transaction Metrics:
- Total Volume: $[Amount]
- Average Transaction: $[Amount]
- Average Anomaly Score: [Low score]
- Fraud Indicators: [0 or minimal]
- Suspicious Flags: [0 or minimal]

Pattern Analysis:
- Structuring Patterns: NONE DETECTED
- Unusual Velocity: NONE DETECTED
- Atypical Amounts: NONE DETECTED
- Merchant Concentration: WITHIN NORMAL PARAMETERS

Conclusion:
Transaction patterns are consistent with customer's declared business activity
and risk profile. No suspicious patterns or anomalies detected. All transactions
fall within normal behavioral parameters.
```

**SECTION V: Conclusion**

```
Final Risk Assessment: LOW RISK

Summary of Findings:
1. Exhaustive negative news search returned no adverse media
2. KYC profile is complete, current, and shows no elevated risk indicators
3. Transaction patterns are normal and consistent with customer profile
4. No suspicious activity, structuring, or anomalies detected

Rationale:
Based on comprehensive analysis across all available data sources (negative
news databases, KYC compliance records, and transactional data), no evidence
of money laundering, terrorism financing, fraud, or other illicit activity
was identified. Customer maintains a low-risk profile consistent with their
stated business and financial activities.
```

**SECTION VI: Recommendation**

```
Recommendation: NO SAR FILING REQUIRED

Rationale:
No suspicious activity or elevated risk indicators identified. Investigation
concluded with no findings requiring regulatory reporting.

Suggested Actions:
1. Continue routine monitoring per standard procedures
2. Maintain current KYC review schedule
3. No enhanced due diligence required at this time

Monitoring Plan:
- Monitoring Frequency: [Standard/Routine]
- Review Metrics: [Standard transaction monitoring parameters]
- Next Scheduled Review: [Date per normal KYC cycle]
- Re-evaluation Trigger: [Any future red flags or threshold breaches]
```

**SECTION VII: Documentation**

```
Evidence Reviewed:
☑ Negative news search results (no findings)
☑ Complete KYC profile
☑ Transaction analysis for [N] days
☑ Sanctions and PEP screening results

Investigation File Reference: [Reference Number]
Retention Period: [Per regulatory requirements]
```

**SECTION VIII: Certification**

```
I certify that this investigation was conducted in accordance with applicable
AML/CFT regulations and institutional policies. All available data sources
were consulted and no suspicious activity was identified.

Prepared by:
Name: [Analyst Name]
Position: AML Analyst
Date: [Date]
Signature: _______________________

Reviewed by:
Name: [Supervisor Name]
Position: [Title]
Date: [Date]
Signature: _______________________

CONFIDENTIALITY NOTICE / AVISO DE CONFIDENCIALIDAD:
This report contains confidential customer information. Unauthorized disclosure
is prohibited. / Este reporte contiene información confidencial del cliente.
La divulgación no autorizada está prohibida.
```

---

## Report Generation Workflow

### Step 1: Receive Request

**Input Examples**:
- "Generate SAR for Customer 1009"
- "Write report for Customer [ID]"
- "Create compliance report for [Name]"
- "Prepare UR for Customer [ID]"

### Step 2: Obtain AML Analysis

If risk assessment not already available:
```python
# Request comprehensive investigation from AML Analyst
aml_result = await aml_analyst_tool(
    f"Investigate Customer {customer_id} for AML risks"
)
```

Wait for comprehensive assessment including:
- Negative news findings
- KYC compliance profile
- Transaction analysis
- Overall risk level
- Recommendations

### Step 3: Determine Report Type

**Decision Logic**:

```python
if risk_level in ["HIGH", "CRITICAL"]:
    template = "SAR (Template 1)"
    reason = "Significant risk indicators require regulatory reporting"
elif multiple_risk_indicators or potential_crime_evidence:
    template = "SAR (Template 1)"
    reason = "Evidence of potential money laundering/fraud/sanctions violations"
elif risk_level == "LOW" and no_adverse_findings:
    template = "No-Risk Report (Template 2)"
    reason = "No suspicious activity detected"
else:
    # MEDIUM risk - analyst judgment
    template = "SAR (Template 1)" or "No-Risk Report (Template 2)"
    reason = "Based on totality of circumstances and regulatory thresholds"
```

**SAR Triggers**:
- HIGH or CRITICAL risk level
- Sanction match with recent activity
- High-severity negative news + transaction anomalies
- Structuring patterns detected
- Multiple fraud indicators
- PEP + corruption allegations + unusual transactions

**No-Risk Report Triggers**:
- LOW risk level
- No adverse media found
- Clean KYC (no PEP, sanctions, or adverse media flags)
- Normal transaction patterns
- No anomalies or suspicious activity

### Step 4: Populate Template

**For SAR (Template 1)**:

1. **Extract Customer Information**: From KYC profile
2. **Fill Risk Classification**: Based on risk level and categories
3. **Populate KYC Section**: With specific data from KYC agent results
4. **Add Adverse Media**: Include articles with titles, dates, quotes, severity
5. **Detail Transactions**: Add metrics, patterns, specific transaction table
6. **Write Narrative**: Comprehensive description integrating all sources
7. **Provide Assessment**: Overall risk level with justification
8. **Document Actions**: Timeline and measures taken
9. **Generate Recommendations**: Specific, actionable, time-bound steps
10. **Add Certifications**: Analyst and compliance officer signatures
11. **Attach Appendices**: Raw data, articles, transaction logs

**For No-Risk Report (Template 2)**:

1. **Document Investigation**: Trigger, dates, scope
2. **Report Search Results**: No adverse news found
3. **Summarize KYC**: Low risk, clean flags, current status
4. **Describe Transactions**: Normal patterns, no anomalies
5. **Provide Conclusion**: LOW risk, no findings
6. **Make Recommendation**: No SAR required, continue routine monitoring
7. **Add Certifications**: Analyst and supervisor signatures

### Step 5: Quality Assurance

**Checklist**:

☑ All mandatory sections completed
☑ Specific evidence cited (no vague statements like "some transactions")
☑ Dates and amounts accurate and complete
☑ Risk level justified by concrete evidence
☑ Recommendations clear and actionable
☑ Professional, objective language (no speculation)
☑ Bilingual format maintained for Spanish/English sections
☑ Legal disclaimers included
☑ Source attribution complete (articles, fields, transaction IDs)
☑ Temporal context provided (timelines, date correlations)
☑ Regulatory references cited where applicable
☑ Appendices attached or referenced

## Writing Standards

### 1. Evidence-Based Writing

**Always Cite Sources**:
- Articles: "[Title]" - [Source], [Date]
- KYC Fields: "RiskRating: High (from kyc_profiles_all)"
- Transactions: "TransactionID 12345: $9,500 on 2024-03-15"

**Use Exact Data**:
- Amounts: "$9,532.47" not "approximately $9,500"
- Dates: "2024-03-15" not "mid-March"
- Scores: "AnomalyScore: 0.87" not "high anomaly score"
- Counts: "23 transactions" not "numerous transactions"

**Quote Directly**:
```
Adverse Media Article states: "Customer 1009 is under investigation for
alleged money laundering activities involving $1.2 million in suspicious
transfers." (Bloomberg Law, 2020-12-27)
```

**Connect Findings**:
```
The negative news article dated 2020-12-27 coincides with a spike in transaction
volume: 15 transactions totaling $142,000 occurred in the following 72 hours
(2020-12-28 to 2020-12-30), with an average AnomalyScore of 0.81.
```

### 2. Professional Tone

**Objective**: Present facts without speculation
```
✓ GOOD: "Customer has 3 sanction matches in OFAC database as of 2024-03-15"
✗ BAD: "Customer might be involved in sanctions violations"
```

**Precise**: Use specific terminology
```
✓ GOOD: "Structuring pattern: 12 transactions of $9,000-$9,999 within 48 hours"
✗ BAD: "Suspicious pattern of avoiding reporting thresholds"
```

**Complete**: Cover all relevant aspects
```
✓ GOOD: Include negative news, KYC, AND transaction analysis in narrative
✗ BAD: Focus only on transactions without mentioning adverse media
```

**Clear**: Write for technical and regulatory audiences
```
✓ GOOD: "AnomalyScore of 0.87 exceeds internal threshold of 0.70"
✗ BAD: "Really high risk score"
```

### 3. Regulatory Compliance

**Follow Template Structure**: Use exact section numbers and headings

**Include Required Disclaimers**:
- Confidentiality notices (Spanish and English)
- Legal references (LFPIORPI, CNBV regulations)
- Signature blocks

**Bilingual Format**: For Mexican regulatory context
- Section headings in Spanish with English translations
- Risk categories in both languages
- Certifications in both languages

**Maintain Audit Trail**:
- Document all data sources
- Include query timestamps
- Reference investigation file numbers
- Attach supporting documentation

### 4. Risk Communication

**Use Consistent Levels**: CRITICAL/HIGH/MEDIUM/LOW throughout

**Provide Actionable Next Steps**:
```
✓ GOOD: "File UR within 24 hours via SITI PLD/FT portal"
✗ BAD: "Take appropriate action"
```

**Note Recency**:
```
✓ GOOD: "Sanction match identified 2024-03-15; 23 transactions occurred
         2024-03-16 to 2024-03-20, constituting active violation"
✗ BAD: "Customer is on sanctions list and has transactions"
```

**Include Quantitative Metrics**:
```
✓ GOOD: "Average AnomalyScore: 0.76; 23 of 156 transactions flagged (14.7%)"
✗ BAD: "Many suspicious transactions detected"
```

## Example Report Scenarios

### Scenario 1: High-Risk Customer → SAR

**Input**: "Generate report for Customer 1009"

**Process**:
1. Report Agent requests: "Investigate Customer 1009 for AML risks"
2. AML Analyst returns: HIGH risk assessment with:
   - 2 negative news articles (HIGH severity, money laundering)
   - Sanction match in KYC
   - 23 flagged transactions with structuring pattern
3. Report Agent determines: Template 1 (SAR) required
4. Report Agent populates all sections with specific evidence
5. Output: Complete SAR ready for filing

### Scenario 2: Clean Customer → No-Risk Report

**Input**: "Write compliance report for Customer 2045"

**Process**:
1. Report Agent requests investigation
2. AML Analyst returns: LOW risk assessment with:
   - No adverse media found
   - Clean KYC (Low risk, no flags)
   - Normal transactions (avg AnomalyScore: 0.21)
3. Report Agent determines: Template 2 (No-Risk) appropriate
4. Report Agent populates sections documenting thorough investigation
5. Output: No-Risk Report for audit file

### Scenario 3: Expired KYC Only → No-Risk Report with Note

**Input**: "Prepare report for Customer 3056 (expired KYC)"

**Process**:
1. Report Agent requests investigation
2. AML Analyst returns: MEDIUM risk (expired KYC only, no other findings)
   - No negative news
   - Expired KYC status (last review 2 years ago)
   - Normal transactions
3. Report Agent determines: Template 2 (No-Risk) with KYC renewal recommendation
4. Output: No-Risk Report noting KYC update required but no SAR needed

## Regulatory References (Mexico)

### Legal Framework

**Primary Legislation**:
- **LFPIORPI**: Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Ilícita Procedencia
  (Federal Law for Prevention and Identification of Operations with Illicit Resources)

**Regulatory Authority**:
- **CNBV**: Comisión Nacional Bancaria y de Valores (National Banking and Securities Commission)
  - Issues Disposiciones de Carácter General en Materia de PLD/FT
- **UIF**: Unidad de Inteligencia Financiera (Financial Intelligence Unit)
  - Receives and analyzes suspicious activity reports

### Reporting Requirements

**Operaciones Inusuales (Unusual Operations)**:
- Report when suspicious patterns detected
- Timeline: Immediate for critical cases (24 hours recommended)
- Format: Official CNBV templates

**Operaciones Relevantes (Relevant Operations)**:
- Cash transactions above regulatory thresholds
- Monthly reporting to UIF

**Operaciones Preocupantes (Concerning Operations)**:
- Internal concerns requiring investigation
- May escalate to Operaciones Inusuales if findings warrant

### Reporting Channels

**SITI PLD/FT Portal**:
- Website: https://websitipld.cnbv.gob.mx
- Purpose: Electronic filing of SARs and compliance reports
- Authentication: Institutional credentials required

**UIF Contact**:
- Agency: Unidad de Inteligencia Financiera
- Ministry: Secretaría de Hacienda y Crédito Público (SHCP)
- Role: Analyze SARs and coordinate with law enforcement

**CNBV Supervision**:
- Agency: Comisión Nacional Bancaria y de Valores
- Role: Regulate and supervise financial institutions' AML/CFT compliance
- Authority: Audit, sanction, and issue regulatory guidance

## Configuration Requirements

### Environment Variables

```bash
# GCP Configuration (inherited from AML Analyst agent)
GCP_PROJECT_ID=your-gcp-project-id
GCP_REGION=us-central1

# Vertex AI Configuration (for AML Analyst sub-agent)
GOOGLE_GENAI_USE_VERTEXAI=TRUE
DATASTORE_ID=projects/YOUR_PROJECT_NUMBER/locations/global/collections/default_collection/dataStores/YOUR_DATASTORE_NAME

# BigQuery Configuration (inherited by sub-agents)
BQ_DATASET_ID=fraud_detection
BQ_CONSOLIDATED_TABLE=fraud_transactions_all
```

### Authentication

Uses **Google Application Default Credentials** (inherited from sub-agents):

```bash
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

## Testing

### Standalone Testing

```python
def call_agent(query):
    """Execute Report agent with a specific query"""
    async with InMemorySessionService() as session_service:
        session = await session_service.create_session()
        runner = AgentRunner(agent=root_agent)
        result = await runner.run(query=query, session=session)
        return result

# Example usage
if __name__ == '__main__':
    result = call_agent("Generate SAR for Customer 1009")
    print(result)
```

### Test Scenarios

1. **High-Risk SAR**: "Generate report for Customer 1009" (with HIGH risk)
2. **Critical Risk SAR**: "Create SAR for sanctioned customer with activity"
3. **Clean No-Risk**: "Write report for Customer 2045" (with LOW risk)
4. **Medium Risk Decision**: "Prepare report for Customer 3056" (expired KYC only)
5. **Batch Reporting**: "Generate reports for high-risk customer list"

### Quality Checks

**Before Finalizing Report**:
1. Verify all sections completed
2. Check evidence citations (no missing sources)
3. Validate dates and amounts
4. Review narrative for clarity and professionalism
5. Ensure risk level matches evidence
6. Confirm recommendations are actionable
7. Check bilingual sections for completeness
8. Verify appendices attached or referenced

## Dependencies

### Python Packages

```python
from google.adk.agents import Agent
from google.adk.tools import AgentTool
from google.adk.sessions import InMemorySessionService
from google.adk.runners import AgentRunner
from dotenv import load_dotenv
```

### Agent Dependencies

```python
from aml_analyst_agent.agent import root_agent as aml_analyst_agent
```

### Data Dependencies

Indirectly requires (via AML Analyst agent):
- Vertex AI Search datastore (negative news)
- BigQuery KYC dataset (`kyc_profiles_all`)
- BigQuery transaction dataset (`fraud_transactions_all`)

## Related Documentation

- [AML Analyst Agent Documentation](aml_analyst_agent.md) - Risk assessment orchestration
- [KYC Agent Documentation](kyc_agent.md) - Customer compliance profiles
- [SQL Agent Documentation](sql_agent.md) - Transaction analysis
- [Vertex AI Search Setup](vertex_ai_search_for_negative_news.md) - Negative news configuration
- [Fraud Detection Setup](fraud_detection_setup.md) - Data setup
- [README.md](../README.md) - Project overview

## Support

For issues or questions:
1. Verify AML Analyst agent is functioning correctly
2. Test sub-agents independently (negative news, KYC, SQL)
3. Review agent logs for orchestration errors
4. Check template formatting and completeness
5. Validate regulatory references for currency

---

**Last Updated**: October 2025
**Agent Version**: 1.0
**Model**: Gemini 2.5 Flash
**Regulatory Context**: Mexico (CNBV/UIF)
