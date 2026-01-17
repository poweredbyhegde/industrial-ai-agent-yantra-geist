# 🛡️ Industrial AI Guardian (AWS Bedrock + Step Functions)

An autonomous "Virtual Technician" agent that monitors industrial machinery, diagnoses failures using GenAI, and orchestrates emergency responses.

## 🏭 The Problem
When critical industrial machinery fails, technicians waste hours manually cross-referencing sensor data with technical manuals. This delay causes costly downtime.

## 💡 The Solution
A Serverless AI Agent that:
1. **Ingests Telemetry:** Real-time vibration, temperature, and RPM data.
2. **Retrieves Knowledge:** Uses RAG (Retrieval-Augmented Generation) to search PDF technical manuals.
3. **Diagnoses Root Cause:** Uses **Amazon Bedrock (Nova Lite)** to identify specific part failures (e.g., "Bearing B-520").
4. **Orchestrates Action:** Uses **AWS Step Functions** to trigger Emergency Stops or Maintenance Tickets based on severity.

## 🏗️ Architecture
* **Frontend:** Streamlit (Python) for the Operator Dashboard.
* **Orchestration:** AWS Step Functions.
* **Compute:** AWS Lambda (Python 3.12).
* **AI Model:** Amazon Nova Lite v1.
* **Knowledge Base:** Amazon Bedrock (S3 Data Source).
* **Validation:** Pydantic (Ensures 100% valid JSON output).

## 🚀 How to Run
### Prerequisites
* AWS Account with Bedrock Model Access enabled.
* Python 3.12+
* Terraform (optional, for infra).

### 1. Clone the Repo

git clone [https://github.com/YOUR_USERNAME/industrial-ai-guardian.git](https://github.com/YOUR_USERNAME/industrial-ai-guardian.git)
cd industrial-ai-guardian

---
## 👨‍💻 Connect with Me

This project was built with a lot of coffee and (many) failed CI/CD runs. Find me here:
[![Portfolio](https://img.shields.io/badge/Portfolio-manoj--hegde.com-7025F5?style=flat&logo=dribbble&logoColor=white)](https://manoj-hegde.com)
