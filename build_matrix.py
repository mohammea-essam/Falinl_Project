from __future__ import annotations

import pandas as pd
from .utils import logger


def build_user_product_matrix(transactions: pd.DataFrame) -> pd.DataFrame:
    """Build binary user-product matrix: 1 if purchased, else 0."""
    matrix = pd.crosstab(transactions['user_id'], transactions['product_id'])
    logger.info('Built user-product matrix with shape=%s', matrix.shape)
    return matrix
