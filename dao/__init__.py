"""
DAO Package (Data Access Objects)
=================================
Enthält alle Datenzugriffsklassen.
"""

from dao.book_dao import BookDao
from dao.functional_helpers import (
    create_genre_filter,
    create_rating_filter,
    create_search_filter,
    create_range_filter,
    compose_filters,
    calculate_price_per_page,
    calculate_value_score,
    enrich_book_with_calculations
)

__all__ = [
    'BookDao',
    'create_genre_filter',
    'create_rating_filter', 
    'create_search_filter',
    'create_range_filter',
    'compose_filters',
    'calculate_price_per_page',
    'calculate_value_score',
    'enrich_book_with_calculations'
]
