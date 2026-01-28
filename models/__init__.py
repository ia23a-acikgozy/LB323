"""
Models Package
==============
Enthält alle Datenmodelle der Anwendung.
"""

from models.book import Book
from models.statistics import BookStatistics, GenreStatistics, AuthorStatistics

__all__ = ['Book', 'BookStatistics', 'GenreStatistics', 'AuthorStatistics']
