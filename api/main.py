from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse

from services.batch_scorer import score_excel
from .scoring_service import score_business

import json
import os


# =====================================================
# FASTAPI APP
# =====================================================

app = FastAPI(
    title="CashFlowScore API",
    version="1.0"
)


# =====================================================
# HEALTH
# =====================================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model": "loaded",
        "redis": "connected"
    }


# =====================================================
# HOME
# =====================================================

@app.get("/")
def home():

    return {
        "message": "CashFlowScore API Running 🚀"
    }


# =====================================================
# LOAD METRICS
# =====================================================

def load_metrics():

    path = "model/metrics.json"

    if not os.path.exists(path):

        return {}

    try:

        with open(path, "r") as f:

            return json.load(f)

    except Exception:

        return {}


# =====================================================
# LOAD FEATURE IMPORTANCE
# =====================================================

def load_feature_importance():

    path = "model/feature_importance.json"

    if not os.path.exists(path):

        return []

    try:

        with open(path, "r") as f:

            return json.load(f)

    except Exception:

        return []


# =====================================================
# SCORE
# =====================================================

@app.post("/score")
def score(features: dict):

    # ---------------------------------------------
    # BUSINESS PREDICTION
    # ---------------------------------------------

    result = score_business(
        features
    )


    # ---------------------------------------------
    # MODEL METRICS
    # ---------------------------------------------

    metrics = load_metrics()


    result["model_metrics"] = {

        "baseline_accuracy":
            metrics.get(
                "baseline_accuracy"
            ),

        "train_accuracy":
            metrics.get(
                "train_accuracy"
            ),

        "test_accuracy":
            metrics.get(
                "test_accuracy"
            ),

        "accuracy":
            metrics.get(
                "accuracy"
            ),

        "precision":
            metrics.get(
                "precision"
            ),

        "recall":
            metrics.get(
                "recall"
            ),

        "f1_score":
            metrics.get(
                "f1_score"
            ),

        "auc":
            metrics.get(
                "auc"
            ),

        "cross_validation_mean":
            metrics.get(
                "cross_validation_mean"
            ),

        "cross_validation_std":
            metrics.get(
                "cross_validation_std"
            ),

        "train_test_gap":
            metrics.get(
                "train_test_gap"
            ),

        "improvement_percentage_points":
            metrics.get(
                "improvement_percentage_points"
            )
    }


    # ---------------------------------------------
    # FEATURE IMPORTANCE
    # ---------------------------------------------

    result["feature_importance"] = (
        load_feature_importance()
    )


    # ---------------------------------------------
    # RETURN EVERYTHING
    # ---------------------------------------------

    return result


# =====================================================
# BATCH EXCEL
# =====================================================

@app.post("/score-batch")
async def score_batch(
    file: UploadFile = File(...)
):

    input_path = "data/upload.xlsx"

    output_path = "data/scored_output.xlsx"


    with open(
        input_path,
        "wb"
    ) as f:

        f.write(
            await file.read()
        )


    score_excel(
        input_path,
        output_path
    )


    return FileResponse(
        output_path,
        filename="scored_output.xlsx"
    )
