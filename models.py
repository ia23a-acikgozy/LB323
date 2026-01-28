"""
Datenmodell für Bücher
======================
Verwendet @dataclass für eine saubere Datenstruktur-Repräsentation.
"""

from dataclasses import dataclass, asdict, field
from typing import Optional


@dataclass
class Book:
    """
    Repräsentiert ein Buch in der Bibliothek.
    
    Die @dataclass Annotation generiert automatisch:
    - __init__()
    - __repr__()
    - __eq__()
    """
    book_id: Optional[int]
    title: str
    author: str
    year: int
    pages: int
    genre: str
    rating: float
    price: float
    
    def to_dict(self) -> dict:
        """Konvertiert das Book-Objekt zu einem Dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Book':
        """Erstellt ein Book-Objekt aus einem Dictionary."""
        return cls(
            book_id=data.get('book_id') or data.get('id'),
            title=data['title'],
            author=data['author'],
            year=int(data['year']),
            pages=int(data['pages']),
            genre=data['genre'],
            rating=float(data['rating']),
            price=float(data['price'])
        )


@dataclass
class BookStatistics:
    """
    Repräsentiert Statistiken für eine Gruppe von Büchern.
    Demonstriert komplexere Datenmodelle.
    """
    total_books: int = 0
    total_pages: int = 0
    total_value: float = 0.0
    average_rating: float = 0.0
    genres: list = field(default_factory=list)
    authors: list = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """Konvertiert zu Dictionary für JSON-Serialisierung."""
        return asdict(self)


@dataclass
class GenreStatistics:
    """Statistiken für ein einzelnes Genre."""
    genre: str
    count: int
    total_pages: int
    total_price: float
    avg_rating: float
    avg_pages: float
    avg_price: float
    books: list = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return asdict(self)
