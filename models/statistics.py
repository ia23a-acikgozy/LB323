"""
Statistics Models
=================
Datenmodelle für verschiedene Statistiken.
"""

from dataclasses import dataclass, asdict, field
from typing import List


@dataclass
class BookStatistics:
    """
    Repräsentiert Gesamtstatistiken der Bibliothek.
    Wird durch Reduce-Operationen berechnet.
    """
    total_books: int = 0
    total_pages: int = 0
    total_value: float = 0.0
    average_rating: float = 0.0
    average_pages: float = 0.0
    average_price: float = 0.0
    oldest_year: int = 0
    newest_year: int = 0
    genres: List[str] = field(default_factory=list)
    authors: List[str] = field(default_factory=list)
    highly_rated_count: int = 0
    highly_rated_titles: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """Konvertiert zu Dictionary für JSON-Serialisierung."""
        return asdict(self)


@dataclass
class GenreStatistics:
    """
    Statistiken für ein einzelnes Genre.
    Wird durch Reduce-Aggregation erstellt.
    """
    genre: str
    count: int
    total_pages: int
    total_price: float
    total_rating: float
    avg_rating: float = 0.0
    avg_pages: float = 0.0
    avg_price: float = 0.0
    books: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """Konvertiert zu Dictionary für JSON-Serialisierung."""
        return asdict(self)
    
    def calculate_averages(self):
        """Berechnet Durchschnittswerte basierend auf count."""
        if self.count > 0:
            self.avg_rating = round(self.total_rating / self.count, 2)
            self.avg_pages = round(self.total_pages / self.count)
            self.avg_price = round(self.total_price / self.count, 2)


@dataclass
class AuthorStatistics:
    """
    Statistiken für einen einzelnen Autor.
    """
    author: str
    count: int = 0
    total_pages: int = 0
    total_price: float = 0.0
    books: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """Konvertiert zu Dictionary für JSON-Serialisierung."""
        return asdict(self)
