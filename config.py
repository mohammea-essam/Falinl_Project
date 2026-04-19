from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    db_host: str = os.getenv('DB_HOST', 'localhost')
    db_port: int = int(os.getenv('DB_PORT', '5432'))
    db_name: str = os.getenv('DB_NAME', 'postgres')
    db_user: str = os.getenv('DB_USER', 'postgres')
    db_password: str = os.getenv('DB_PASSWORD', 'postgres')

    admin_api_token: str = os.getenv('ADMIN_API_TOKEN', '')

    recommendation_table: str = os.getenv('RECOMMENDATION_TABLE', 'recommendation')
    orders_table: str = os.getenv('ORDERS_TABLE', 'orders')
    order_items_table: str = os.getenv('ORDER_ITEMS_TABLE', 'order_items')
    product_variant_table: str = os.getenv('PRODUCT_VARIANT_TABLE', 'product_variants')
    product_table: str = os.getenv('PRODUCT_TABLE', 'products')
    review_table: str = os.getenv('REVIEW_TABLE', 'reviews')
    product_view_table: str = os.getenv('PRODUCT_VIEW_TABLE', 'product_views')

    delivered_status: str = os.getenv('DELIVERED_STATUS', 'DELIVERED')
    top_k_neighbors: int = int(os.getenv('TOP_K_NEIGHBORS', '5'))
    top_n_recommendations: int = int(os.getenv('TOP_N_RECOMMENDATIONS', '10'))
    min_rating_count: int = int(os.getenv('MIN_RATING_COUNT', '3'))

    def sqlalchemy_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


settings = Settings()