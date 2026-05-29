"""
============================================================================
Vishal-Jadoun | Part 4 — FastAPI Schemas
D2C Customer Churn Intelligence & Retention Project
============================================================================
Author : Vishal Jadoun
Date   : 2025-10-01
Desc   : Pydantic schemas for the FastAPI churn scoring service.
============================================================================
"""

from pydantic import BaseModel, Field
from typing import List, Optional

class CustomerFeatures(BaseModel):
    # Demographics & Account info
    city_tier: str = Field(..., example="Tier 1")
    age_group: str = Field(..., example="25-34")
    acquisition_channel: str = Field(..., example="Google Search")
    loyalty_tier: Optional[str] = Field("None", example="Silver")
    preferred_category: str = Field(..., example="Skin Care")
    marketing_consent: str = Field(..., example="Yes")
    days_since_signup: float = Field(..., ge=0, example=120.0)

    # Order/RFM behavior (pre-snapshot)
    recency_days: float = Field(..., ge=0, example=15.0)
    frequency_180d: float = Field(..., ge=0, example=3.0)
    monetary_180d: float = Field(..., ge=0, example=2450.0)
    return_rate_180d: float = Field(0.0, ge=0.0, le=1.0, example=0.1)
    avg_discount_pct_180d: float = Field(0.0, ge=0.0, le=1.0, example=0.15)
    avg_rating_180d: Optional[float] = Field(None, ge=1.0, le=5.0, example=4.5)
    category_diversity_180d: float = Field(1.0, ge=0, example=2.0)

    # Support interactions
    ticket_count_90d: float = Field(0.0, ge=0, example=1.0)
    negative_ticket_rate_90d: float = Field(0.0, ge=0.0, le=1.0, example=0.0)
    avg_resolution_hours_90d: float = Field(0.0, ge=0.0, example=2.5)

    # Web & App Activity (last 30 days)
    sessions_30d: float = Field(..., ge=0, example=12.0)
    product_views_30d: float = Field(..., ge=0, example=45.0)
    cart_adds_30d: float = Field(..., ge=0, example=5.0)
    wishlist_adds_30d: float = Field(..., ge=0, example=2.0)
    abandoned_carts_30d: float = Field(..., ge=0, example=1.0)
    email_opens_30d: float = Field(..., ge=0, example=8.0)
    campaign_clicks_30d: float = Field(..., ge=0, example=3.0)
    last_visit_days_ago: float = Field(..., ge=0, example=2.0)

    class Config:
        json_schema_extra = {
            "example": {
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

class PredictRequest(BaseModel):
    customer_id: str = Field(..., example="CUST00001")
    features: CustomerFeatures

class PredictResponse(BaseModel):
    customer_id: str
    churn_probability: float
    predicted_class: int
    risk_level: str
    risk_explanation: str

class BatchPredictRequest(BaseModel):
    customers: List[PredictRequest]

class BatchPredictResponse(BaseModel):
    predictions: List[PredictResponse]
    total_processed: int
    high_risk_count: int
