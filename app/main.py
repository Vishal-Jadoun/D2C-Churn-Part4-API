"""
============================================================================
Vishal-Jadoun | Part 4 — FastAPI Churn Prediction Service
D2C Customer Churn Intelligence & Retention Project
============================================================================
Author : Vishal Jadoun
Date   : 2025-10-01
Desc   : Exposes uvicorn-hosted API endpoints for churn prediction
         scoring. Includes validation, single, and batch inference.
============================================================================
"""

from fastapi import FastAPI, HTTPException, status
from contextlib import asynccontextmanager
from app.schemas import (
    PredictRequest, PredictResponse, BatchPredictRequest, BatchPredictResponse
)
from app.model_loader import ModelLoader

# Global model loader instance
model_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model_service
    print("\n[STARTUP] Initializing Vishal-Jadoun Churn Scoring Service ...")
    try:
        model_service = ModelLoader()
        print("[STARTUP] Churn scoring model successfully loaded and ready.")
    except Exception as e:
        print(f"[STARTUP ERROR] Model loading failed: {str(e)}")
        # Raise exception to prevent startup in broken state
        raise e
    yield
    print("\n[SHUTDOWN] Stopping service ...")

app = FastAPI(
    title="Vishal-Jadoun D2C Churn Intelligence API",
    description="FastAPI predictive scoring service for identifying at-risk D2C customers.",
    version="1.0.0",
    lifespan=lifespan
)

# ── Endpoints ──────────────────────────────────────────────────────────────

@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Returns API health status and model metadata.
    """
    if model_service is None or model_service.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model service is currently unavailable or failed to initialize."
        )
    return {
        "status": "healthy",
        "branding": "Vishal-Jadoun",
        "model_version": "1.0.0 (XGBoost Classifier)",
        "optimal_cost_threshold": model_service.optimal_threshold,
        "features_expected_count": len(model_service.model.feature_names)
    }

@app.post("/predict", response_model=PredictResponse, status_code=status.HTTP_200_OK)
async def predict_single(payload: PredictRequest):
    """
    Generate churn risk predictions and tailored business explanation for a single customer.
    """
    if model_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model is not loaded or active."
        )
    try:
        # Extract features dictionary from Pydantic model
        features_dict = payload.features.dict()
        
        # Run prediction
        result = model_service.predict(payload.customer_id, features_dict)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference error: {str(e)}"
        )

@app.post("/batch_predict", response_model=BatchPredictResponse, status_code=status.HTTP_200_OK)
async def predict_batch(payload: BatchPredictRequest):
    """
    Generate batch churn risk predictions for a group of customers.
    """
    if model_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model is not loaded or active."
        )
    try:
        predictions = []
        high_risk_count = 0
        
        for item in payload.customers:
            features_dict = item.features.dict()
            res = model_service.predict(item.customer_id, features_dict)
            predictions.append(res)
            if res["predicted_class"] == 1:
                high_risk_count += 1
                
        return {
            "predictions": predictions,
            "total_processed": len(payload.customers),
            "high_risk_count": high_risk_count
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch inference error: {str(e)}"
        )
