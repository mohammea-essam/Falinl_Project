from __future__ import annotations

import pandas as pd
from sqlalchemy import text

from .config import settings
from .extract import get_engine
from .utils import logger


def clear_recommendations(source_type: str) -> None:
    sql = text(f'''DELETE FROM "{settings.recommendation_table}" WHERE source_type = :source_type''')
    with get_engine().begin() as conn:
        conn.execute(sql, {'source_type': source_type})
    logger.info('Cleared old recommendations for source_type=%s', source_type)


def save_recommendations_to_db(df: pd.DataFrame) -> None:
    if df.empty:
        logger.info('No recommendations to save.')
        return

    save_df = df.copy()
    with get_engine().begin() as conn:
        save_df.to_sql(settings.recommendation_table, conn, if_exists='append', index=False)
    logger.info('Saved %s recommendation rows to %s', len(save_df), settings.recommendation_table)
