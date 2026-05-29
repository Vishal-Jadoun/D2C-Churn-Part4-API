"""
============================================================================
Vishal-Jadoun | Part 4 — Model Loader Service
D2C Customer Churn Intelligence & Retention Project
============================================================================
Author : Vishal Jadoun
Date   : 2025-10-01
Desc   : Loads the pickled model and provides a predict interface with
         risk explanations based on feature weights and thresholds.
============================================================================
"""

import os
import pickle
import numpy as np
import pandas as pd

class ModelLoader:
    def __init__(self):
        self.model = None
        self.optimal_threshold = 0.17  # fallback threshold
        self.load_model()

    def load_model(self):
        # Check standard locations
        possible_paths = [
            os.path.join(os.path.dirname(__file__), "..", "model.pkl"),
            os.path.join(os.path.dirname(__file__), "model.pkl"),
            "model.pkl"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                try:
                    with open(path, "rb") as f:
                        self.model = pickle.load(f)
                    # Load optimal threshold from model metadata if present
                    if hasattr(self.model, "optimal_threshold"):
                        self.optimal_threshold = self.model.optimal_threshold
                    print(f"  [OK] Model successfully loaded from {path} (Threshold: {self.optimal_threshold})")
                    return
                except Exception as e:
                    print(f"  [ERROR] Failed to load model from {path}: {str(e)}")
                    
        raise FileNotFoundError("Could not locate model.pkl in any expected search path.")

    def generate_explanation(self, features_dict) -> str:
        """
        Generates a readable, personalized business explanation of the churn risk.
        """
        reasons = []
        
        # Check key risk factors based on model feature importances
        recency = features_dict.get("recency_days", 0)
        last_visit = features_dict.get("last_visit_days_ago", 0)
        sessions = features_dict.get("sessions_30d", 0)
        tickets = features_dict.get("ticket_count_90d", 0)
        neg_tickets = features_dict.get("negative_ticket_rate_90d", 0)
        return_rate = features_dict.get("return_rate_180d", 0)
        discount = features_dict.get("avg_discount_pct_180d", 0)

        # 1. Recency & Activity Gap
        if recency > 60:
            reasons.append(f"high transaction inactivity ({int(recency)} days since last order)")
        elif recency > 30:
            reasons.append(f"moderate transaction inactivity ({int(recency)} days since last order)")

        # 2. Web browsing gap
        if last_visit > 20:
            reasons.append(f"long digital absence (no website visit in {int(last_visit)} days)")
        elif last_visit > 10 and sessions <= 2:
            reasons.append(f"very low digital engagement ({int(sessions)} website sessions in the last month)")

        # 3. Support friction
        if tickets >= 2:
            reasons.append(f"high support interaction rate ({int(tickets)} tickets raised recently)")
            if neg_tickets > 0.5:
                reasons.append("high rate of dissatisfied customer support tickets")

        # 4. Profitability / Returns
        if return_rate > 0.3:
            reasons.append(f"high transaction return rate ({return_rate*100:.1f}% items returned)")

        # 5. Discount dependency
        if discount > 0.4:
            reasons.append(f"heavy discount seeker behavior (average discount of {discount*100:.1f}%)")

        if not reasons:
            return "Customer shows normal behavioral and engagement patterns with no active risk triggers flagged."
            
        # Format list neatly
        if len(reasons) == 1:
            explanation = f"Risk flagged due to {reasons[0]}."
        else:
            explanation = f"Risk flagged due to: {'; '.join(reasons[:-1])}; and {reasons[-1]}."
            
        return explanation

    def predict(self, customer_id: str, features_dict: dict) -> dict:
        if self.model is None:
            raise RuntimeError("Model is not loaded.")

        # Convert dict to pandas DataFrame (matching training pipeline)
        df_input = pd.DataFrame([features_dict])
        
        # Ensure column order matches training exactly
        if hasattr(self.model, "feature_names"):
            df_input = df_input[self.model.feature_names]
        
        # Generate probability
        prob = float(self.model.predict_proba(df_input)[0, 1])
        pred_class = int(prob >= self.optimal_threshold)
        
        # Risk level categorization
        if prob >= 0.45:
            risk_level = "Critical Churn Risk"
        elif prob >= self.optimal_threshold:
            risk_level = "High Churn Risk"
        elif prob >= 0.08:
            risk_level = "Medium Churn Risk"
        else:
            risk_level = "Low/Stable Loyalty"

        explanation = self.generate_explanation(features_dict)

        return {
            "customer_id": customer_id,
            "churn_probability": round(prob, 4),
            "predicted_class": pred_class,
            "risk_level": risk_level,
            "risk_explanation": explanation
        }
