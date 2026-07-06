# 🔒 MAKE WORKFLOW DATA EXTRACTOR 

A Python-based AI security assessment tool developed to retrieve, analyze, and assess AI-enabled workflows built on **Make.com**.

The project programmatically extracts workflow information from the **IT Helpdesk Agent** workflow and performs automated security analysis to identify potential AI security risks and generate remediation recommendations.

---

## 📌 Project Overview

This project was developed as part of an AI Security assessment to evaluate AI-powered workflows created in **Make.com**.

The assessment consists of two main stages:

- **Workflow Extraction** using `fetch_data.py`
- **Security Assessment** using `risk_assessment.py`

The workflow analyzed during this project is:

**Workflow Name:** IT Helpdesk Agent

---

## ✨ Features

- Retrieve Make.com workflow metadata
- Extract workflow modules
- Extract workflow connections
- Discover AI prompts and agent instructions
- Identify AI model configurations
- Identify MCP Client configurations
- Perform automated AI security assessment
- Detect workflow security risks
- Generate remediation recommendations

---

## 🛠 Technologies Used

- Python
- Make.com
- Make.com API
- Google Gemini AI
- Gmail
- JSON
- MCP Client
- Notion
- REST API

---

# ⚙️ Make.com Workflow

```text
User Email
      │
      ▼
Gmail
(Watch Emails)
      │
      ▼
Google Gemini AI
(Simple Text Prompt)
      │
      ▼
JSON
(Parse JSON)
      │
      ▼
MCP Client
(Execute Action)
      │
      ▼
Notion Database
(Create Helpdesk Ticket)
      │
      ▼
Gmail
(Send Confirmation Email)
```

---

# 🔍 Python Assessment Workflow

```text
Make.com Workflow
        │
        ▼
fetch_data.py
        │
        ▼
Retrieve Workflow Metadata
        │
        ▼
Extract

• Workflow Information
• Nodes
• Connections
• AI Prompts
• AI Models
• MCP Configuration
        │
        ▼
risk_assessment.py
        │
        ▼
Analyze Workflow
        │
        ▼
Detect

• Prompt Injection
• Sensitive Data Exposure
• Missing AI Guardrails
• External Tool Risks
        │
        ▼
Generate Security Findings
```

---

## 📂 Project Structure

```text
ai-workflow-security-assessment/

│── fetch_data.py
│── risk_assessment.py
│── README.md
```

---

## 📄 fetch_data.py

Responsible for:

- Authenticating with the Make.com API
- Retrieving workflow information
- Extracting workflow metadata
- Extracting workflow modules
- Extracting node connections
- Identifying AI prompts
- Identifying AI models
- Identifying MCP Client configurations

---

## 🛡 risk_assessment.py

Responsible for:

- Loading extracted workflow information
- Detecting Prompt Injection risks
- Detecting Sensitive Data Exposure
- Detecting Missing AI Guardrails
- Detecting External Tool Data Exposure
- Generating remediation recommendations

---

## 📊 Security Risks Identified

The assessment detects risks such as:

| Risk | Severity |
|------|----------|
| Prompt Injection Opportunity | Medium |
| Sensitive Data Exposure | Medium |
| Missing AI Guardrails | Medium |
| External Tool Data Exposure | Low |

---

## 📈 Assessment Methodology

1. Authenticate with the Make.com API.
2. Retrieve the IT Helpdesk Agent workflow.
3. Extract workflow metadata.
4. Identify workflow modules and connections.
5. Discover AI prompts and configurations.
6. Analyze the extracted workflow.
7. Apply predefined AI security rules.
8. Detect workflow security risks.
9. Generate remediation recommendations.

---

## 📷 Make.com Workflow 

<img width="1280" height="551" alt="IT Helpdesk Agent" src="https://github.com/user-attachments/assets/a4b9c802-33af-4983-abac-0d658a1cc317" />

---
## ⚙️ Configuration

Before running the project, update the following configuration values in `fetch_data.py`:

```python
MAKE_API_TOKEN = "YOUR_MAKE_API_TOKEN"
SCENARIO_ID = "YOUR_SCENARIO_ID"
```
Replace the placeholders with your own Make.com credentials.

---

