from __future__ import annotations

from .extract import extract_delivered_transactions
from .preprocess import clean_transactions
from .build_matrix import build_user_product_matrix
from .config import settings
from .generate_cf_knn import generate_cf_knn_batch
from .generate_best_sellers import generate_best_sellers_recommendations
from .generate_most_viewed import generate_most_viewed_recommendations
from .generate_top_rated import generate_top_rated_recommendations
from .save_results import clear_recommendations, save_recommendations_to_db
from .utils import logger


def run_cf_knn_batch() -> None:
    logger.info("Running CF_KNN batch...")
    transactions = extract_delivered_transactions()
    clean_df = clean_transactions(transactions)
    matrix = build_user_product_matrix(clean_df)
    rec_df = generate_cf_knn_batch(
        matrix,
        k=settings.top_k_neighbors,
        top_n=settings.top_n_recommendations,
    )
    clear_recommendations('CF_KNN')
    save_recommendations_to_db(rec_df)


def run_most_viewed_batch() -> None:
    logger.info("Running MOST_VIEWED batch...")
    rec_df = generate_most_viewed_recommendations(top_n=settings.top_n_recommendations)
    clear_recommendations('MOST_VIEWED')
    save_recommendations_to_db(rec_df)


def run_top_rated_batch() -> None:
    logger.info("Running TOP_RATED batch...")
    rec_df = generate_top_rated_recommendations(top_n=settings.top_n_recommendations)
    clear_recommendations('TOP_RATED')
    save_recommendations_to_db(rec_df)


def run_best_sellers_batch() -> None:
    logger.info("Running BEST_SELLER batch...")
    rec_df = generate_best_sellers_recommendations(top_n=settings.top_n_recommendations)
    clear_recommendations('BEST_SELLER')
    save_recommendations_to_db(rec_df)


def run_all_batches() -> None:
    logger.info("Running all recommendation batches...")
    run_cf_knn_batch()
    run_most_viewed_batch()
    run_top_rated_batch()
    run_best_sellers_batch()
    logger.info("All recommendation batches completed successfully.")


if __name__ == '__main__':
    run_all_batches()