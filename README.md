# CFO Financial Analytics

### Banking Finance Intelligence, Performance Monitoring & Reconciliation Platform

<p align="center">

**An end-to-end financial analytics platform designed to demonstrate how data engineering, business intelligence and financial controls can support CFO-level decision-making.**

[**Live Dashboard**](https://cfo-financial-analytics-5dbekqhyp2s6zz4bddr3zp.streamlit.app/) · [GitHub Repository](https://github.com/souravgupta166/cfo-financial-analytics)

</p>

---

## Overview

CFO Financial Analytics is an independent banking finance analytics platform that transforms financial data into structured management reporting, performance insights and reconciliation controls.

The project simulates a banking finance environment in which finance teams need to monitor revenue, profitability, deposits, loans, assets under management (AUM), budget performance and financial data exceptions.

It combines a PostgreSQL data warehouse, dbt transformation models, Python-based data processing and an interactive Streamlit dashboard.

The platform also includes an exception management workflow with ownership assignment, status tracking and audit history.

**The objective:** demonstrate how a modern analytics solution can help finance teams improve reporting visibility, identify financial discrepancies and maintain accountability throughout the exception resolution process.

> **Live Demo:** The public dashboard uses committed CSV snapshots of synthetic data. The local development environment uses PostgreSQL and supports exception updates and audit logging.

---

## Live Application

<https://cfo-financial-analytics-5dbekqhyp2s6zz4bddr3zp.streamlit.app/>

The interactive dashboard contains five main modules:

| Module | Capabilities |
|---|---|
| Executive Overview | Financial KPIs, revenue, operating profit and budget performance |
| Financial Performance | Monthly trends, profitability analysis and quarterly reporting |
| Balance Sheet & AUM | Deposits, loans and assets under management |
| Reconciliation Centre | Financial discrepancies, missing records and duplicate detection |
| Exception Management | Issue ownership, status tracking, comments and audit history |

---

## Business Problems Addressed

Financial institutions operate across multiple business segments and depend on accurate, timely and traceable financial reporting.

This project demonstrates solutions to several common finance analytics challenges:

### 1. Financial Performance Visibility

Finance teams need to understand how actual financial performance compares with budgets and previous reporting periods.

**Implemented capabilities:**
- Actual versus budget analysis
- Revenue and operating profit monitoring
- Monthly and quarterly performance reporting
- Month-over-month and year-over-year growth analysis
- Business-segment performance comparisons

### 2. Financial Reconciliation

Discrepancies between financial records can create reporting inconsistencies and require investigation.

**Implemented capabilities:**
- Source-to-ledger reconciliation
- Revenue and expense mismatch identification
- Missing record detection
- Duplicate record detection
- Exception severity classification
- Financial impact reporting

### 3. Exception Management and Accountability

Identifying an exception is only the first step. Finance teams also need to track ownership, investigation progress and resolution history.

**Implemented capabilities:**
- Persistent exception register
- Issue ownership assignment
- Open, investigating, resolved and closed statuses
- Investigation comments and resolution notes
- Timestamped audit history
- Change tracking for issue updates

### 4. Management Reporting

Financial information needs to be presented in a way that supports management review and decision-making.

**Implemented capabilities:**
- Interactive CFO dashboard
- Financial KPI monitoring
- Monthly and quarterly reporting
- Business-segment filtering
- Reconciliation dashboards
- Exception reporting

---

## Dashboard Preview

Explore the live application:

**[Open CFO Financial Analytics Dashboard](https://cfo-financial-analytics-5dbekqhyp2s6zz4bddr3zp.streamlit.app/)**

The dashboard is designed around a clean banking-style interface, with interactive financial charts, KPI cards, tables and management reporting views.

---

## Technical Architecture

The platform follows a modular analytics architecture:

```mermaid
flowchart TD
    A["Synthetic Financial Data"] --> B["Python Data Generation & Ingestion"]
    B --> C["PostgreSQL Raw Layer"]
    C --> D["dbt Transformation Layer"]
    D --> E["Staging Models"]
    E --> F["Intermediate Models"]
    F --> G["Financial Reporting Marts"]
    G --> H["Streamlit Dashboard"]

    I["Reconciliation Source Data"] --> C
    G --> J["Reconciliation Exceptions"]
    J --> K["Exception Management Workflow"]
    K --> L["Audit History"]

    G --> M["CSV Snapshot Export"]
    K --> M
    L --> M
    M --> N["Public Streamlit Dashboard"]
```

### Data Pipeline

1. **Data Generation:** Create synthetic financial performance and reconciliation datasets.
2. **Data Ingestion:** Load source records into PostgreSQL.
3. **Transformation:** Apply dbt models to clean, standardize and transform financial data.
4. **Financial Analytics:** Build monthly, quarterly and reconciliation reporting marts.
5. **Exception Management:** Track financial exceptions, assign owners and maintain audit history.
6. **Reporting:** Present financial insights through Streamlit.
7. **Public Deployment:** Export reporting snapshots to CSV for database-free dashboard hosting.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python 3.12 |
| Query Language | SQL |
| Database | PostgreSQL 16 |
| Data Transformation | dbt Core |
| Data Processing | Pandas, NumPy |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Database Connectivity | SQLAlchemy, Psycopg |
| Infrastructure | Docker, Docker Compose |
| Testing | Pytest, dbt tests |
| Version Control | Git, GitHub |
| Deployment | Streamlit Community Cloud |

---

## Data Model and Analytics

The project uses a layered warehouse architecture.

### Raw Layer

Stores source financial performance and reconciliation records.

### Staging Layer

Performs:
- Data cleaning and standardization
- Column normalization
- Data type handling
- Financial metric preparation

### Intermediate Layer

Contains business logic and analytical transformations, including:
- Operating profit
- Pre-tax income
- Budget variance
- Revenue growth
- Profitability metrics
- General ledger reconciliation

### Marts Layer

Provides reporting-ready datasets:

| Model | Purpose |
|---|---|
| `mart_cfo_finance_monthly` | Monthly CFO financial reporting |
| `mart_cfo_finance_quarterly` | Quarterly financial reporting |
| `mart_reconciliation_exceptions` | Reconciliation exception reporting |

---

## Reconciliation and Exception Management

The reconciliation workflow demonstrates how financial discrepancies can be detected and managed.

The synthetic test dataset includes controlled scenarios:

| Exception Type | Test Scenarios |
|---|---:|
| Revenue mismatch | 4 |
| Expense mismatch | 2 |
| Missing record | 1 |
| Duplicate record | 1 |
| **Total exceptions** | **8** |

The exception management workflow maintains two key audit tables:

- `audit.exception_issues` — stores issue ownership, financial impact, status and comments.
- `audit.exception_status_history` — records issue creation and subsequent changes.

Updates are recorded with timestamps and previous/new values.

The local PostgreSQL application supports updates. The public CSV demonstration is intentionally read-only.

---

## Synthetic Dataset

This project uses synthetic financial data generated for analytical and demonstration purposes.

The current financial performance dataset contains:

| Attribute | Details |
|---|---|
| Records | 140 monthly records |
| Reporting period | January 2024 – November 2026 |
| Business segments | 4 |
| Reporting frequency | Monthly |
| Quarterly reporting | 48 records |

### Business Segments

- Consumer Banking
- Global Banking
- Global Markets
- Global Wealth & Investment Management

### Financial Metrics

- Revenue
- Budget
- Operating expenses
- Provisions
- Deposits
- Loans
- Assets under management
- Operating profit
- Pre-tax income
- Budget variance
- Financial growth and profitability indicators

**Data transparency:** All financial values, reconciliation records and exception scenarios are synthetic. They do not represent actual transactions, financial performance or confidential information from any financial institution.

---

## Project Structure

```text
cfo-financial-analytics/
│
├── dashboard/
│   └── streamlit/
│       ├── app.py
│       ├── data_access.py
│       └── styles.py
│
├── data/
│   ├── demo/
│   ├── raw/
│   ├── processed/
│   └── synthetic/
│
├── scripts/
│   ├── export_demo_data.py
│   ├── generate_synthetic_data.py
│   ├── generate_reconciliation_data.py
│   └── load_reconciliation_source.py
│
├── src/
│   ├── ai_copilot/
│   ├── automation/
│   ├── common/
│   ├── governance/
│   ├── ingestion/
│   ├── reconciliation/
│   ├── reporting/
│   ├── transformations/
│   └── variance_analysis/
│
├── warehouse/
│   ├── models/
│   │   ├── staging/
│   │   ├── intermediate/
│   │   └── marts/
│   ├── seeds/
│   └── tests/
│
├── tests/
├── artifacts/
├── docs/
│
├── .env.example
├── .gitignore
├── dbt_project.yml
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Run Locally

### Prerequisites

- Python 3.12
- Docker and Docker Compose
- Git
- PostgreSQL through Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/souravgupta166/cfo-financial-analytics.git

cd cfo-financial-analytics
```

### 2. Create and activate a virtual environment

```bash
python3.12 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Update the local database credentials in `.env`.

Do not commit `.env` or expose database credentials.

### 5. Start PostgreSQL

```bash
docker compose up -d postgres
```

### 6. Run dbt transformations

Ensure your local dbt profile is configured for the PostgreSQL database.

```bash
dbt debug

dbt seed

dbt run

dbt test
```

### 7. Generate reporting snapshots

```bash
python scripts/export_demo_data.py
```

This exports the reporting datasets into `data/demo/` for the public dashboard.

### 8. Start the dashboard

**PostgreSQL mode:**

```bash
unset DATA_SOURCE

streamlit run dashboard/streamlit/app.py
```

**CSV demonstration mode:**

```bash
DATA_SOURCE=csv streamlit run dashboard/streamlit/app.py
```

The application will display a local URL, usually:

```text
http://localhost:8501
```

---

## Public Deployment

The public dashboard is hosted using Streamlit Community Cloud.

[**Launch the Live Application**](https://cfo-financial-analytics-5dbekqhyp2s6zz4bddr3zp.streamlit.app/)

The public deployment uses CSV snapshots instead of a direct PostgreSQL connection.

To refresh the online reporting data:

1. Update the local synthetic source data or exception records.
2. Run the dbt transformations where applicable.
3. Generate fresh CSV snapshots:

```bash
python scripts/export_demo_data.py
```

4. Commit and push the updated snapshots to GitHub.
5. Streamlit Community Cloud will redeploy the application from the updated repository.

The public application is read-only. Exception updates are available in the local PostgreSQL environment.

---

## Testing and Validation

The project includes validation at multiple stages:

- Python syntax compilation
- dbt model tests
- Database connection checks
- Financial reporting model validation
- Reconciliation exception validation
- Exception workflow and audit-history checks
- CSV snapshot loading validation

The current synthetic reconciliation test scenarios produce eight expected exceptions.

---

## Key Skills Demonstrated

This project demonstrates practical experience in:

**Data Engineering**
- Building an analytical data warehouse
- Designing layered data models
- Data ingestion and transformation
- PostgreSQL database management
- dbt development

**Data Analytics**
- Financial performance analysis
- Budget versus actual reporting
- Revenue and profitability analysis
- KPI development
- Monthly and quarterly reporting

**Financial Controls**
- Source-to-ledger reconciliation
- Financial exception detection
- Data quality checks
- Exception lifecycle management
- Audit trail implementation

**Business Intelligence**
- Interactive dashboard development
- Executive KPI reporting
- Financial visualization
- Management reporting

**Software Engineering**
- Modular Python development
- Docker-based development
- Automated testing
- Git and GitHub workflows
- Cloud application deployment

---

## Future Enhancements

Potential areas for further development include:

- AI-assisted financial variance explanations
- Automated anomaly detection
- Predictive financial forecasting
- Advanced reconciliation matching
- Role-based access control
- Approval workflows for exception resolution
- Automated financial reporting distribution
- Power BI integration

These are proposed enhancements and should not be confused with the currently implemented features.

---

## Project Disclaimer

CFO Financial Analytics is an independent educational and portfolio project.

It is not affiliated with, endorsed by or connected to Bank of America or any other financial institution.

All financial records, business segments, transactions and reconciliation scenarios used in the demonstration are synthetic. No real customer, banking or confidential financial information is included.

This project is intended to demonstrate data engineering, financial analytics, reporting and control workflows. It is not a production banking system or a substitute for regulated financial reporting.

---

## Author

**Sourav Gupta**

Data Analytics | Business Intelligence | Financial Analytics | Data Engineering

[GitHub](https://github.com/souravgupta166) · [CFO Financial Analytics – Live Demo](https://cfo-financial-analytics-5dbekqhyp2s6zz4bddr3zp.streamlit.app/)

