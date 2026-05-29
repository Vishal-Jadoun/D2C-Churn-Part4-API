# API Monitoring & Drift Plan — Vishal Jadoun

**Project:** D2C Customer Churn Intelligence & Retention  
**Author:** Vishal Jadoun  
**Snapshot Date:** 2025-09-30  
**Model Service:** FastAPI Predictive Scoring Service (XGBoost pipeline)  

---

This document outlines the post-deployment monitoring and maintenance strategy for the D2C Churn Prediction API to ensure high reliability, predict and identify model decay, and schedule timely retraining cycles.

---

## 1. Metric Categories & KPIs to Monitor

To keep the service healthy, we will monitor three distinct layers:

```mermaid
flowchart TD
    A[Monitoring Pipeline] --> B[1. Infrastructure & API Health]
    A --> C[2. Data & Model Drift]
    A --> D[3. Business Outcomes & Feedback]
    
    B --> B1[Latency, 5xx Error Rates, CPU Load]
    C --> C1[Input Feature Drift, Prediction Probability Drift]
    D --> D1[Reactivation Rate, Promotion CTR, Coupon ROI]
```

### A. Infrastructure & API Health Metrics (Real-Time)
* **API Latency (p50, p95, p99)**: Capped at `<50ms` for single inference requests.
* **HTTP Status Code Distribution**: Flag alert if `5xx Server Error` rate exceeds `0.1%` of total traffic or `4xx validation error` rate spikes above `5%` (indicating a mismatch in CRM client serialization).
* **Throughput (RPS)**: Number of single and batch inference requests processed.

### B. Data & Model Drift Metrics (Daily/Weekly Batch)
* **Prediction Distribution Drift**: Track the daily average predicted churn probability. If the mean predicted probability shifts by `>0.08` or the proportion of predicted high-risk churners exceeds `65%` of the active base, an alert is triggered.
* **Input Feature Drift (PSI & KS Test)**:
  - **Population Stability Index (PSI)** for categorical inputs (`acquisition_channel`, `loyalty_tier`). Alert if `PSI > 0.2` (indicating significant population shift).
  - **Kolmogorov-Smirnov (KS) Test** for primary numerical inputs (`recency_days`, `last_visit_days_ago`, `sessions_30d`). Alert if `p-value < 0.05` (indicating statistical shift in distribution compared to training).

### C. Business Outcome & Feedback Loop (Monthly)
* **Actual vs. Predicted Churn Accuracy**: Compare the API's predictions with actual customer transaction behavior 60 days post-prediction. Track if hold-out Test ROC-AUC drops below `0.80` or F1-Score slips below `0.70`.
* **Campaign Conversion & Click-Through Rate (CTR)**: Monitor the conversion rates of targeted VIP outreach campaigns triggered by the API.

---

## 2. Threshold Drift Alerting Matrix

| Metric | Warning Threshold | Critical Threshold | Action Plan |
|---|---|---|---|
| **API Latency** | `p95 > 150ms` | `p95 > 500ms` | Warning triggers horizontal scaling of container instances. Critical pages devops. |
| **API 5xx Errors** | `>1%` of requests | `>5%` of requests | DevOps rollback to previous stable Docker container immediately. |
| **Feature Drift (PSI)** | `PSI > 0.1` | `PSI > 0.25` | Warning flags a review of marketing acquisition mixes. Critical triggers retraining. |
| **Prediction Drift** | Average probability shift `>0.05` | Average probability shift `>0.10` | Warning initiates checks on data pipeline health; Critical halts auto-campaign triggers. |
| **Model Decay (AUC)** | `ROC-AUC < 0.82` | `ROC-AUC < 0.78` | Triggers immediate offline retraining pipeline with fresh 60d label window. |

---

## 3. Retraining Triggers & Feedback Loop

The churn model operates in a dynamic e-commerce environment where seasonality (e.g. holiday sales, summer drops) changes purchase intervals. We implement three trigger types:

```
[ Feedback Loop ]
  Actual post-60d purchases  --> Save as labels
  Input feature values       --> Match with labels
  Combine into new CSV       --> Train fresh XGBoost model
  Validate on Holdout        --> Compare AUC -> Deploy if superior
```

1. **Schedule-Based Trigger**: Re-train the model **every 90 days** using the latest rolling window of customer transactions to capture organic changes in brand preferences.
2. **Performance-Based Trigger**: If actual churn accuracy drops below `78%` or Test ROC-AUC falls below `0.80` in two consecutive feedback cycles, start immediate offline training.
3. **Data Volume Trigger**: Retrain when new acquisition campaigns introduce over `10,000` new customer profiles that differ significantly in demographics from the base.

---
*Operational Plan prepared by Vishal Jadoun — DevOps & ML Engineering*
