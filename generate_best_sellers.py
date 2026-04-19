from __future__ import annotations

import pandas as pd

from .extract import extract_best_sellers_global, extract_best_sellers_by_category
from .utils import logger, utc_now


def generate_best_sellers_recommendations(top_n: int = 20) -> pd.DataFrame:
    global_df = extract_best_sellers_global().head(top_n).copy()
    global_df['user_id'] = pd.NA
    global_df['category_id'] = pd.NA
    global_df['source_type'] = 'BEST_SELLER'
    global_df['generated_at'] = utc_now()
    global_df = global_df[['user_id', 'prod_id', 'category_id', 'source_type', 'score', 'generated_at']]

    by_cat = extract_best_sellers_by_category().copy()
    by_cat = by_cat.groupby('category_id', group_keys=False).head(top_n)
    by_cat['user_id'] = pd.NA
    by_cat['source_type'] = 'BEST_SELLER'
    by_cat['generated_at'] = utc_now()
    by_cat = by_cat[['user_id', 'prod_id', 'category_id', 'source_type', 'score', 'generated_at']]

    final_df = pd.concat([global_df, by_cat], ignore_index=True)
    logger.info('Generated BEST_SELLER recommendations: rows=%s', len(final_df))
    return final_df
