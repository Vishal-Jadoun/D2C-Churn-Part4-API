# Part 4 — FastAPI Churn Scoring Service

**Author:** Vishal Jadoun  
**Project:** D2C Customer Churn Intelligence & Retention  
**Snapshot Date:** 2025-09-30  
**Model Architecture:** Cost-tuned XGBoost Pipeline (Threshold = `0.17`)

---

This repository contains the code, Docker configurations, and tests for **Part 4** of the D2C Customer Churn Intelligence & Retention Capstone. The objective of this part is to operationalize our machine learning model by wrapping it in a production-ready, highly validated FastAPI service.

## Service Features

* **High Performance**: Pre-loads the binary XGBoost pipeline at startup to ensure sub-50ms inference times.
* **Input Validation**: Strictly validates types and mathematical bounds of input payloads using Pydantic models.
* **Dynamic Risk Explanations**: Generates tailored, human-readable reasons explaining *why* a customer was classified as at-risk, giving marketing and customer support teams actionable insights.
* **Dockerized**: Fully ready for containerized cloud deployment using a multi-stage Docker build.
* **API Testing**: Features a comprehensive pytest test suite to validate endpoints and schema boundary errors.

---

## 1. Installation & Running Locally

### Prerequisites
* Python 3.8+
* `pip` package manager

### Setup Instructions
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Start the FastAPI uvicorn development server:
   ```bash
   # Enable UTF-8 encoding in PowerShell
   $env:PYTHONIOENCODING="utf-8"

   # Start uvicorn
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   The interactive API documentation will be available at: http://localhost:8000/docs

---

## 2. API Endpoints Reference & Payloads

### GET `/health`
* **Purpose**: Health check & model version tracking.
* **Response**:
  ```json
  {
    "status": "healthy",
    "branding": "Vishal-Jadoun",
    "model_version": "1.0.0 (XGBoost Classifier)",
    "optimal_cost_threshold": 0.17,
    "features_expected_count": 25
  }
  ```

### POST `/predict`
* **Purpose**: Scoring and detailed explanation for a single customer.
* **Sample Request Payload**:
  ```json
  {
    "customer_id": "CUST00001",
    "features": {
      "city_tier": "Tier 1",
      "age_group": "25-34",
      "acquisition_channel": "Google Search",
      "loyalty_tier": "Silver",
      "preferred_category": "Skin Care",
      "marketing_consent": "Yes",
      "days_since_signup": 150.0,
      "recency_days": 10.0,
      "frequency_180d": 4.0,
      "monetary_180d": 3500.0,
      "return_rate_180d": 0.25,
      "avg_discount_pct_180d": 0.1,
      "avg_rating_180d": 4.8,
      "category_diversity_180d": 3.0,
      "ticket_count_90d": 2.0,
      "negative_ticket_rate_90d": 0.5,
      "avg_resolution_hours_90d": 12.0,
      "sessions_30d": 15.0,
      "product_views_30d": 50.0,
      "cart_adds_30d": 6.0,
      "wishlist_adds_30d": 2.0,
      "abandoned_carts_30d": 1.0,
      "email_opens_30d": 10.0,
      "campaign_clicks_30d": 4.0,
      "last_visit_days_ago": 1.0
    }
  }
  ```
* **Sample Response Payload**:
  ```json
  {
    "customer_id": "CUST00001",
    "churn_probability": 0.1659,
    "predicted_class": 0,
    "risk_level": "Medium Churn Risk",
    "risk_explanation": "Risk flagged due to: high support interaction rate (2 tickets raised recently); and high rate of dissatisfied customer support tickets."
  }
  ```

---

## 3. Running Automated Tests

To verify that all endpoints, schema validations, and mock predictions function perfectly, run the pytest suite:

```bash
pytest -v
```

---

## 4. Docker Deployment Instructions

To build and run the service inside a Docker container:

```bash
# Build the Docker image
docker build -t vishal-jadoun-churn-api .

# Run the container mapping host port 8000 to container port 8000
docker run -p 8000:8000 vishal-jadoun-churn-api
```

---

## 5. Responsible Use & Operational Guidelines

### How the Retention Team SHOULD Use this API
1. **Targeted Service Recovery**: Actively search for high-risk customers who have a high `ticket_count` or negative sentiment and offer them concierge resolution.
2. **VIP Proactive Care**: For highly active, high-spending customers marked as high risk, offer early access to new releases or handwritten loyalty cards without margin dilution.
3. **Threshold Sensitivity**: The marketing team must realize that at a threshold of `0.17`, we catch almost all churners but will have high False Positives. Therefore, the offers sent must be margin-friendly and high-value (like free samples) rather than flat-rate discount codes.

### How the Retention Team SHOULD NOT Use this API
1. **Exclusionary Policies**: Do not use high churn risk as a reason to downgrade support tiers, delay order fulfillment, or lower delivery priority.
2. **Predatory Couponing**: Do not target customers who buy at full price with excessive discount codes, which dilutes long-term brand monetary value.
3. **Black-box Dependency**: Do not treat the model output as absolute truth. Use human-in-the-loop verification for critical customer segments (refer to the manual review cases document).

---
*Operational Guide compiled by Vishal Jadoun — Systems Architect*
