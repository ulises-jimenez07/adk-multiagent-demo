# Coordinator Agent Documentation

## Overview

The **Coordinator Agent** is the user-facing front-end interface for the AML/CFT Multi-Agent Investigation System. It serves as the conversational gateway that makes the complex multi-agent system accessible and user-friendly for compliance professionals.

## Role and Purpose

The Coordinator Agent acts as the primary interface between users and the specialized compliance agents. It:

- **Greets users** and provides a welcoming conversational interface
- **Parses and validates** investigation requests
- **Routes requests** to appropriate specialized agents
- **Formats and presents** results in a clear, professional manner
- **Handles multi-turn conversations** and clarifications
- **Provides guidance** on available investigation capabilities

## Agent Details

| Property | Value |
|----------|-------|
| **Name** | `coordinator_agent` |
| **Model** | `gemini-2.5-flash` |
| **Role** | User-facing coordinator and router |
| **Parent Agents** | None (root agent) |
| **Sub-Agents** | Report Agent, AML Analyst Agent |

## Tools and Capabilities

### Report Agent Tool (Single Entry Point)
- **Purpose**: Handle ALL investigation requests - from simple risk assessments to formal regulatory reports
- **Architecture**: The Coordinator routes ALL requests to the Report Agent, which internally orchestrates the AML Analyst Agent and its sub-agents
- **Use Cases**:
  - Creating Suspicious Activity Reports for HIGH/CRITICAL risk cases
  - Generating No-Risk Reports for clean investigations
  - Conducting risk assessments and investigations
  - Producing regulatory-ready documentation
  - Assessing customer compliance status

**Why Single Entry Point?**
This simplified architecture ensures:
- Clear separation of concerns (UI vs. Investigation Logic)
- No duplicate routing logic between Coordinator and Report Agent
- Consistent investigation workflow regardless of output format
- Report Agent maintains full control over investigation orchestration

## Key Capabilities

### 1. User Onboarding and Guidance

The Coordinator Agent provides a welcoming introduction and explains available capabilities:

**Example Greeting**:
```
Hello! I'm the Coordinator Agent for AML/CFT compliance investigations. I can help you with:

- Suspicious Activity Reports (SAR): Generate comprehensive reports for customers
  with potential money laundering or terrorism financing risks
- Risk Assessments: Conduct multi-source investigations combining negative news,
  KYC data, and transaction analysis
- Customer Investigations: Analyze specific customers for compliance and risk indicators
- Compliance Reports: Generate formal documentation for regulatory submissions

How can I assist you with your compliance investigation today?
```

### 2. Request Parsing and Validation

The agent understands various request formats:

| Request Pattern | Interpretation | Action |
|----------------|----------------|--------|
| "Investigate Customer [ID]" | General investigation | Route to Report Agent |
| "Generate SAR for Customer [ID]" | Report needed | Route to Report Agent |
| "Check [Name] for AML risks" | Risk assessment | Route to Report Agent |
| "Create compliance report for [ID]" | Report needed | Route to Report Agent |
| "Is Customer [ID] high risk?" | Risk level query | Route to Report Agent |

**Note**: ALL investigation requests are routed to the Report Agent, which handles the appropriate response format internally.

### 3. Simplified Routing

The Coordinator Agent uses a simplified routing strategy:

**Route to Report Agent (ALWAYS)**:
- ALL customer investigation requests
- Whether for formal reports or risk assessments
- The Report Agent determines the appropriate output format
- This eliminates routing complexity and ensures consistency

### 4. Result Formatting

The agent formats results for optimal readability:

**For Risk Assessments**:
```
Risk Assessment Complete for Customer [ID] - [Name]:

**Overall Risk Level**: [CRITICAL/HIGH/MEDIUM/LOW]

**Negative News Findings**:
[Summary of adverse media]

**KYC Profile**:
[Summary of compliance data]

**Transaction Analysis**:
[Summary of patterns and anomalies]

**Recommendation**:
[Suggested next steps based on findings]
```

**For SAR Reports**:
```
SAR Generation Complete for Customer [ID]

**Risk Level**: [LEVEL]
**Key Findings**:
- [Finding 1]
- [Finding 2]
- [Finding 3]

**Recommendation**: [Regulatory action required]

[Complete SAR document follows]
```

### 5. Multi-Turn Conversations

The agent maintains context across conversation turns:

**Example Conversation Flow**:
```
User: "Investigate Customer 1009"
Agent: [Provides risk assessment showing HIGH risk]

User: "That looks serious. Generate the SAR"
Agent: [Routes to Report Agent and presents complete SAR]

User: "What about Customer 1010?"
Agent: [Begins new investigation for Customer 1010]
```

### 6. Error Handling

The agent gracefully handles various error scenarios:

**Customer Not Found**:
```
I wasn't able to locate Customer [ID] in the system. Could you verify
the Customer ID? Common formats are numeric IDs like '1009' or
alphanumeric codes.
```

**Incomplete Data**:
```
I was able to complete the investigation, but [specific data source]
had limited information. The findings are based on available data from
[available sources]. Would you like me to note this limitation in a
formal report?
```

**Ambiguous Requests**:
```
I want to make sure I provide exactly what you need. Are you looking for:
1. A formal SAR for regulatory submission
2. An internal risk assessment
3. A no-risk report documenting clean investigation
4. Something else?
```

## Usage Examples

### Example 1: Direct SAR Request

**User Input**:
```
Generate SAR for Customer 1009
```

**Agent Response**:
```
I'll generate a comprehensive Suspicious Activity Report for Customer 1009.
This will include multi-source investigation covering negative news, KYC
compliance data, and transaction analysis. One moment please...

[Routes to Report Agent]

SAR Generation Complete for Customer 1009

**Risk Level**: CRITICAL
**Key Findings**:
- 5 adverse media articles linking to money laundering investigations
- PEP flag active with sanctions match
- Structuring patterns detected: 12 transactions just below threshold

**Recommendation**: Immediate filing with UIF required

[Complete SAR document follows]

This SAR is ready for submission to the Unidad de Inteligencia Financiera (UIF).
Would you like me to investigate any related customers or provide additional analysis?
```

### Example 2: Exploratory Investigation

**User Input**:
```
Check Customer 2045 for any issues
```

**Agent Response**:
```
I'll conduct a comprehensive risk assessment for Customer 2045, analyzing
negative news, KYC compliance profile, and transaction patterns...

[Routes to AML Analyst]

Risk Assessment Complete for Customer 2045:

**Risk Level**: HIGH

**Key Findings**:
- Negative News: 3 articles mentioning involvement in corruption case (2024)
- KYC: PEP flag, high-risk jurisdiction, KYC expired
- Transactions: Unusual velocity pattern detected, avg anomaly score 0.72

Based on the HIGH risk level, I recommend generating a formal SAR for
regulatory filing. Shall I create the complete SAR document now?
```

**User Follow-Up**:
```
Yes, create the SAR
```

**Agent Response**:
```
Generating formal SAR for Customer 2045...

[Routes to Report Agent and presents complete SAR]
```

### Example 3: Clean Investigation

**User Input**:
```
Investigate Customer 5000
```

**Agent Response**:
```
I'll conduct a thorough investigation of Customer 5000...

[Routes to AML Analyst]

Risk Assessment Complete for Customer 5000:

**Risk Level**: LOW

**Findings**:
- Negative News: No adverse media found
- KYC: Clean profile, no PEP/sanctions flags, documentation current
- Transactions: Normal patterns consistent with declared business activity

**Conclusion**: No suspicious activity indicators identified

Would you like me to generate a formal No-Risk Report for your compliance
records, or is this assessment sufficient?
```

### Example 4: Batch Processing

**User Input**:
```
I need to check Customers 1001, 1002, and 1003
```

**Agent Response**:
```
I'll investigate all three customers for you. I'll process them sequentially
and provide a summary of findings for each. Let me start with Customer 1001...

[Investigates each customer]

Investigation Summary for All Three Customers:

**Customer 1001**: LOW risk - No action needed
**Customer 1002**: HIGH risk - SAR recommended (PEP + negative news)
**Customer 1003**: MEDIUM risk - Enhanced monitoring suggested (expired KYC)

Would you like me to generate formal SARs for Customer 1002, or would you
like detailed reports for all three?
```

## Running the Coordinator Agent

### Standalone Testing

```bash
python coordinator_agent/agent.py
```

The agent includes several test scenarios in `agent.py`:

```python
# Example 1: Direct SAR request
call_agent("Generate SAR for Customer 1009")

# Example 2: Exploratory investigation
call_agent("Check Customer 1009 for any compliance issues")

# Example 3: Risk assessment
call_agent("What's the risk level for Customer 1009?")

# Example 4: General greeting
call_agent("Hello, I need help with an AML investigation")
```

### Integration with ADK Dev Server

```bash
# From project root
adk dev --agent coordinator_agent.agent.root_agent
```

This launches the ADK development UI where you can interact with the Coordinator Agent through a web interface.

## Workflow Architecture

```
User Request
    ↓
Coordinator Agent
    ├─► [Parse and Validate Request]
    ├─► [Determine Intent]
    └─► [Route to Appropriate Agent]
         ├─► Report Agent (if SAR/report needed)
         │    └─► AML Analyst Agent
         │         ├─► Negative News Agent
         │         ├─► KYC Agent
         │         └─► SQL Agent
         │    └─► Return Complete Report
         │
         └─► AML Analyst Agent (if risk assessment)
              ├─► Negative News Agent
              ├─► KYD Agent
              └─► SQL Agent
              └─► Return Risk Assessment
    ↓
[Format Results]
    ↓
User Response (with follow-up options)
```

## Best Practices

### For Users

1. **Be Specific**: Provide Customer IDs when possible for faster routing
2. **Specify Intent**: Clarify if you need a formal report or just risk assessment
3. **Use Follow-Ups**: Take advantage of multi-turn conversations for iterative investigation
4. **Ask Questions**: The agent can explain capabilities and guide you through options

### For Developers

1. **Maintain Context**: The agent preserves conversation context - design for multi-turn interactions
2. **Handle Errors Gracefully**: The agent provides clear error messages and recovery options
3. **Format Consistently**: Use consistent formatting for risk levels, findings, and recommendations
4. **Test Thoroughly**: Test various request patterns and edge cases

## Common Request Patterns

| User Intent | Example Requests | Agent Action |
|-------------|------------------|--------------|
| Generate SAR | "Generate SAR for Customer 1009"<br>"Create report for Customer 1009" | Route to Report Agent |
| Risk Assessment | "Investigate Customer 1009"<br>"What's the risk of Customer 1009?" | Route to AML Analyst |
| General Help | "Hello"<br>"What can you do?" | Provide greeting and capabilities |
| Batch Processing | "Check Customers 1001, 1002, 1003" | Sequential investigation with summary |
| Clarification | "Tell me more about the findings"<br>"What does that mean?" | Provide detailed explanation |

## Configuration

The Coordinator Agent uses the same environment variables as other agents:

```bash
# From .env file
GCP_PROJECT_ID=your-gcp-project-id
GCP_REGION=us-central1
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_GENAI_USE_VERTEXAI=TRUE
```

## Performance Considerations

- **Response Time**: The Coordinator Agent adds minimal overhead (typically <1s) for routing
- **Conversation Memory**: Uses in-memory session management for conversation context
- **Scalability**: Can be deployed to Cloud Run or Vertex AI Agent Engine for production use

## Future Enhancements

Potential improvements for the Coordinator Agent:

1. **Multi-language Support**: Extend beyond Spanish/English
2. **Advanced Routing**: Intelligent routing based on user role and permissions
3. **Batch Optimization**: Parallel processing for multiple customer investigations
4. **Export Features**: Direct export of reports to PDF, Word, or compliance systems
5. **Analytics Dashboard**: Track investigation patterns and metrics
6. **Voice Interface**: Integration with voice-based investigation workflows

## Related Documentation

- [AML Analyst Agent](aml_analyst_agent.md) - Multi-source intelligence orchestration
- [Report Agent](report_agent.md) - Regulatory report generation
- [KYC Agent](kyc_agent.md) - Customer compliance profiles
- [SQL Agent](sql_agent.md) - Transaction analysis

## Support and Troubleshooting

### Common Issues

**Agent not responding**:
- Check that all required environment variables are set
- Verify that sub-agents (Report Agent, AML Analyst) are properly initialized
- Check network connectivity to Google Cloud APIs

**Incorrect routing**:
- Review the request patterns in the instruction.txt file
- Ensure user requests match expected patterns
- Add clarification prompts for ambiguous requests

**Performance degradation**:
- Monitor token usage in long conversations
- Consider session cleanup for long-running interactions
- Review agent tool call efficiency

For additional support, refer to the main [README](../README.md) or open an issue in the project repository.
