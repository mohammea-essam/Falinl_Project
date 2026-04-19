from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text
from .config import settings
from .utils import logger


def get_engine():
    return create_engine(settings.sqlalchemy_url(), future=True)


def extract_delivered_transactions() -> pd.DataFrame:
    """
    Return distinct user-product pairs from delivered orders.
    Output columns: user_id, product_id
    """
    sql = text(f'''
        SELECT DISTINCT
            o.user_id,
            pv.prod_id AS product_id
        FROM "{settings.orders_table}" o
        JOIN "{settings.order_items_table}" oi 
        ON o.order_id = oi.order_id
        JOIN "{settings.product_variant_table}" pv
            ON oi.variant_id = pv.variant_id
        WHERE o.status = :delivered_status
        AND o.user_id IS NOT NULL
        AND pv.prod_id IS NOT NULL
    ''')

    with get_engine().connect() as conn:
        df = pd.read_sql(sql, conn, params={'delivered_status': settings.delivered_status})

    logger.info('Extracted %s delivered transaction rows.', len(df))
    return df



def extract_most_viewed_global() -> pd.DataFrame:
    sql = text(f'''
        SELECT
            p.prod_id,
            COUNT(*)::float AS score
        FROM "{settings.product_view_table}" v
        JOIN "{settings.product_table}" p ON v.prod_id = p.prod_id
        GROUP BY p.prod_id
        ORDER BY score DESC
    ''')
    with get_engine().connect() as conn:
        return pd.read_sql(sql, conn)


def extract_most_viewed_by_category() -> pd.DataFrame:
    sql = text(f'''
        SELECT
            p.category_id,
            p.prod_id,
            COUNT(*)::float AS score
        FROM "{settings.product_view_table}" v
        JOIN "{settings.product_table}" p ON v.prod_id = p.prod_id
        WHERE p.category_id IS NOT NULL
        GROUP BY p.category_id, p.prod_id
        ORDER BY p.category_id, score DESC
    ''')
    with get_engine().connect() as conn:
        return pd.read_sql(sql, conn)


def extract_top_rated_global() -> pd.DataFrame:
    sql = text(f'''
        SELECT
            r.prod_id,
            AVG(r.rating)::float AS score,
            COUNT(*)::int AS rating_count
        FROM "{settings.review_table}" r
        WHERE r.rating IS NOT NULL
        GROUP BY r.prod_id
        HAVING COUNT(*) >= :min_rating_count
        ORDER BY score DESC
    ''')
    with get_engine().connect() as conn:
        return pd.read_sql(sql, conn, params={'min_rating_count': settings.min_rating_count})


def extract_top_rated_by_category() -> pd.DataFrame:
    sql = text(f'''
        SELECT
            p.category_id,
            r.prod_id,
            AVG(r.rating)::float AS score,
            COUNT(*)::int AS rating_count
        FROM "{settings.review_table}" r
        JOIN "{settings.product_table}" p ON r.prod_id = p.prod_id
        WHERE r.rating IS NOT NULL
          AND p.category_id IS NOT NULL
        GROUP BY p.category_id, r.prod_id
        HAVING COUNT(*) >= :min_rating_count
        ORDER BY p.category_id, score DESC
    ''')
    with get_engine().connect() as conn:
        return pd.read_sql(sql, conn, params={'min_rating_count': settings.min_rating_count})


def extract_best_sellers_global() -> pd.DataFrame:
    sql = text(f'''
        SELECT
            pv.prod_id,
            COUNT(*)::float AS score
        FROM "{settings.orders_table}" o
        JOIN "{settings.order_items_table}" oi ON o.order_id = oi.order_id
        JOIN "{settings.product_variant_table}" pv ON oi.variant_id = pv.variant_id
        WHERE o.status = :delivered_status
        GROUP BY pv.prod_id
        ORDER BY score DESC
    ''')
    with get_engine().connect() as conn:
        return pd.read_sql(sql, conn, params={'delivered_status': settings.delivered_status})


def extract_best_sellers_by_category() -> pd.DataFrame:
    sql = text(f'''
        SELECT
            p.category_id,
            pv.prod_id,
            COUNT(*)::float AS score
        FROM "{settings.orders_table}" o
        JOIN "{settings.order_items_table}" oi ON o.order_id = oi.order_id
        JOIN "{settings.product_variant_table}" pv ON oi.variant_id = pv.variant_id
        JOIN "{settings.product_table}" p ON pv.prod_id = p.prod_id
        WHERE o.status = :delivered_status
          AND p.category_id IS NOT NULL
        GROUP BY p.category_id, pv.prod_id
        ORDER BY p.category_id, score DESC
    ''')
    with get_engine().connect() as conn:
        return pd.read_sql(sql, conn, params={'delivered_status': settings.delivered_status})
