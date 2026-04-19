from __future__ import annotations

import pandas as pd
from .utils import logger

REQUIRED_COLUMNS = ['user_id', 'product_id']


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Light cleanup for already-filtered database data."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f'Missing required columns: {missing}')

    clean_df = df[REQUIRED_COLUMNS].copy()
    clean_df.dropna(inplace=True)
    clean_df = clean_df.astype({'user_id': 'int64', 'product_id': 'int64'})
    clean_df.drop_duplicates(inplace=True)

    logger.info(
        'Clean transactions ready: rows=%s, users=%s, products=%s',
        len(clean_df),
        clean_df['user_id'].nunique(),
        clean_df['product_id'].nunique(),
    )
    return clean_df
