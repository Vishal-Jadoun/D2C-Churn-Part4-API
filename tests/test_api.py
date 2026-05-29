"""
============================================================================
Vishal-Jadoun | Part 4 — API Unit Tests
D2C Customer Churn Intelligence & Retention Project
============================================================================
Author : Vishal Jadoun
Date   : 2025-10-01
Desc   : Pytest test suite for validating endpoints, schema validation,
         and predictions under the FastAPI service client.
============================================================================
"""

# pyrefly: ignore [missing-import]
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture
def sample_payload():
    return {
        "customer_id": "CUST99999",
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
            "return_rate_180d": 0.2,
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

def test_health_endpoint(client):
    """
    Test GET /health returns 200 OK and matches expected structure and branding.
    """
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["branding"] == "Vishal-Jadoun"
    assert "optimal_cost_threshold" in data
    assert "features_expected_count" in data

def test_predict_single_endpoint(client, sample_payload):
    """
    Test POST /predict with a valid payload returning 200 OK and model outputs.
    """
    response = client.post("/predict", json=sample_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "CUST99999"
    assert "churn_probability" in data
    assert "predicted_class" in data
    assert "risk_level" in data
    assert "risk_explanation" in data
    assert isinstance(data["churn_probability"], float)
    assert data["predicted_class"] in [0, 1]

def test_predict_invalid_schema(client):
    """
    Test POST /predict with an invalid payload returning 422 Unprocessable Entity.
    """
    # Payload with missing 'recency_days' and invalid negative 'frequency_180d'
    invalid_payload = {
        "customer_id": "CUST99999",
        "features": {
            "city_tier": "Tier 1",
            "age_group": "25-34",
            "acquisition_channel": "Google Search",
            "frequency_180d": -5.0,  # invalid negative number
            "monetary_180d": 3500.0,
            "sessions_30d": 15.0,
            "last_visit_days_ago": 1.0
            # missing several mandatory fields
        }
    }
    response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422

def test_batch_predict_endpoint(client, sample_payload):
    """
    Test POST /batch_predict returning predictions list and summary counts.
    """
    batch_payload = {
        "customers": [
            sample_payload,
            {
                "customer_id": "CUST88888",
                "features": {
                    **sample_payload["features"],
                    "recency_days": 120.0,      # High recency (high risk)
                    "last_visit_days_ago": 45.0  # High visit days (high risk)
                }
            }
        ]
    }
    response = client.post("/batch_predict", json=batch_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["total_processed"] == 2
    assert "high_risk_count" in data
    assert len(data["predictions"]) == 2
    
    # Verify both predictions are populated
    for pred in data["predictions"]:
        assert "churn_probability" in pred
        assert "risk_explanation" in pred
