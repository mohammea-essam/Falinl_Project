from __future__ import annotations
from datetime import datetime, timezone
from threading import Lock, Thread
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from recommender.config import settings


from recommender.main import (
    run_all_batches,
    run_cf_knn_batch,
    run_most_viewed_batch,
    run_top_rated_batch,
    run_best_sellers_batch,
)

app = FastAPI(title="Recommendation Batch API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # لاحقًا قيدها برابط الداشبورد الحقيقي
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

batch_status = {
    "is_running": False,
    "last_run": None,
    "last_result": None,
    "last_error": None,
    "last_batch_type": None,
}

batch_lock = Lock()


class RefreshRequest(BaseModel):
    batch_type: str = "all"


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def verify_admin_token(x_admin_token: str | None) -> None:
    if not settings.admin_api_token:
        raise HTTPException(
            status_code=500,
            detail="ADMIN_API_TOKEN is not configured in environment."
        )

    if x_admin_token != settings.admin_api_token:
        raise HTTPException(
            status_code=403,
            detail="Invalid admin token."
        )


def run_selected_batch(batch_type: str) -> None:
    try:
        batch_status["is_running"] = True
        batch_status["last_error"] = None
        batch_status["last_result"] = None
        batch_status["last_batch_type"] = batch_type

        if batch_type == "cf_knn":
            run_cf_knn_batch()
        elif batch_type == "most_viewed":
            run_most_viewed_batch()
        elif batch_type == "top_rated":
            run_top_rated_batch()
        elif batch_type == "best_seller":
            run_best_sellers_batch()
        else:
            run_all_batches()

        batch_status["last_run"] = now_utc_iso()
        batch_status["last_result"] = "success"

    except Exception as e:
        batch_status["last_result"] = "failed"
        batch_status["last_error"] = str(e)

    finally:
        batch_status["is_running"] = False
        if batch_lock.locked():
            batch_lock.release()


@app.get("/")
def root():
    return {"message": "Recommendation Batch API is running."}


@app.post("/admin/recommendations/refresh")
def refresh_recommendations(
    payload: RefreshRequest,
    x_admin_token: str | None = Header(default=None),
):
    verify_admin_token(x_admin_token)

    allowed_types = {"all", "cf_knn", "most_viewed", "top_rated", "best_seller"}

    if payload.batch_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid batch_type. Allowed values: {sorted(allowed_types)}"
        )

    if batch_status["is_running"]:
        return {
            "status": "already_running",
            "message": "Recommendation batch is already running.",
            "current_batch_type": batch_status["last_batch_type"],
        }

    acquired = batch_lock.acquire(blocking=False)
    if not acquired:
        return {
            "status": "already_running",
            "message": "Recommendation batch is already running."
        }

    thread = Thread(target=run_selected_batch, args=(payload.batch_type,), daemon=True)
    thread.start()

    return {
        "status": "started",
        "message": "Recommendation batch started successfully.",
        "batch_type": payload.batch_type,
    }


@app.get("/admin/recommendations/status")
def get_recommendation_status(
    x_admin_token: str | None = Header(default=None),
):
    verify_admin_token(x_admin_token)
    return batch_status