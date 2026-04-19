from __future__ import annotations

from datetime import datetime
import pandas as pd
from sklearn.neighbors import NearestNeighbors
from .config import settings
from .utils import logger, utc_now

def train_knn_model(user_product_matrix: pd.DataFrame, n_neighbors: int | None = None) -> NearestNeighbors:
    if n_neighbors is None:
        n_neighbors = settings.top_k_neighbors + 1  # include self

    n_neighbors = min(n_neighbors, len(user_product_matrix))

    model = NearestNeighbors(metric='jaccard', algorithm='brute', n_neighbors=n_neighbors)
    model.fit(user_product_matrix.values)
    logger.info('Trained NearestNeighbors model with n_neighbors=%s', n_neighbors)
    return model


def get_recommendations_for_user(
    target_user_id: int,
    user_product_matrix: pd.DataFrame,
    model: NearestNeighbors,
    k: int | None = None,
    top_n: int | None = None,
) -> pd.DataFrame:
    if k is None:
        k = settings.top_k_neighbors
    if top_n is None:
        top_n = settings.top_n_recommendations

    if target_user_id not in user_product_matrix.index:
        return pd.DataFrame(columns=['user_id', 'prod_id', 'category_id', 'source_type', 'score', 'generated_at'])

    row_position = user_product_matrix.index.get_loc(target_user_id)
    user_vector = user_product_matrix.iloc[[row_position]].values

    max_neighbors = min(k + 1, len(user_product_matrix))
    distances, indices = model.kneighbors(user_vector, n_neighbors=max_neighbors)    

    target_products = set(user_product_matrix.loc[target_user_id][user_product_matrix.loc[target_user_id] == 1].index)
    candidate_products: dict[int, float] = {}

    for distance, neighbor_pos in zip(distances[0], indices[0]):
        neighbor_user_id = int(user_product_matrix.index[neighbor_pos])
        if neighbor_user_id == target_user_id:
            continue

        similarity = 1.0 - float(distance)
        if similarity <= 0:
            continue

        neighbor_products = user_product_matrix.iloc[neighbor_pos]
        bought_products = neighbor_products[neighbor_products == 1].index.tolist()

        for prod_id in bought_products:
            if prod_id in target_products:
                continue
            candidate_products[int(prod_id)] = candidate_products.get(int(prod_id), 0.0) + similarity

    if not candidate_products:
        return pd.DataFrame(columns=['user_id', 'prod_id', 'category_id', 'source_type', 'score', 'generated_at'])

    recommended_products = sorted(candidate_products.items(), key=lambda x: x[1], reverse=True)[:top_n]

    rec_df = pd.DataFrame(recommended_products, columns=['prod_id', 'score'])
    rec_df['user_id'] = int(target_user_id)
    rec_df['category_id'] = pd.NA
    rec_df['source_type'] = 'CF_KNN'
    rec_df['generated_at'] = utc_now()
    rec_df = rec_df[['user_id', 'prod_id', 'category_id', 'source_type', 'score', 'generated_at']]
    return rec_df


def generate_cf_knn_batch(
    user_product_matrix: pd.DataFrame,
    k: int | None = None,
    top_n: int | None = None,
    max_users: int | None = None,
) -> pd.DataFrame:
    if user_product_matrix.empty:
        return pd.DataFrame(columns=['user_id', 'prod_id', 'category_id', 'source_type', 'score', 'generated_at'])

    effective_k = k or settings.top_k_neighbors
    model = train_knn_model(user_product_matrix, n_neighbors=effective_k + 1)

    user_ids = user_product_matrix.index.tolist()
    if max_users is not None:
        user_ids = user_ids[:max_users]

    frames: list[pd.DataFrame] = []
    for user_id in user_ids:
        rec_df = get_recommendations_for_user(user_id, user_product_matrix, model, k=k, top_n=top_n)
        if not rec_df.empty:
            frames.append(rec_df)

    if not frames:
        return pd.DataFrame(columns=['user_id', 'prod_id', 'category_id', 'source_type', 'score', 'generated_at'])

    final_df = pd.concat(frames, ignore_index=True)
    logger.info('Generated CF_KNN recommendations: rows=%s, users=%s', len(final_df), final_df['user_id'].nunique())
    return final_df