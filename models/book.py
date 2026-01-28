"""
Book Model
==========
Datenmodell für Bücher mit @dataclass.
"""

from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Book:
    """
    Repräsentiert ein Buch in der Bibliothek.
    
    Die @dataclass Annotation generiert automatisch:
    - __init__()
    - __repr__()
    - __eq__()
    
    Attribute:
        id: Eindeutige ID des Buches (None bei neuen Büchern)
        title: Titel des Buches
        author: Autor des Buches
        year: Erscheinungsjahr
        pages: Seitenzahl
        genre: Genre/Kategorie
        rating: Bewertung (1.0 - 5.0)
        price: Preis in Euro
    """
    id: Optional[int]
    title: str
    author: str
    year: int
    pages: int
    genre: str
    rating: float
    price: float
    
    def to_dict(self) -> dict:
        """
        Konvertiert das Book-Objekt zu einem Dictionary.
        Nützlich für JSON-Serialisierung und Template-Rendering.
        """
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Book':
        """
        Erstellt ein Book-Objekt aus einem Dictionary.
        Akzeptiert sowohl 'id' als auch 'book_id' als Schlüssel.
        
        Args:
            data: Dictionary mit Buchdaten
            
        Returns:
            Neues Book-Objekt
        """
        return cls(
            id=data.get('id') or data.get('book_id'),
            title=data['title'],
            author=data['author'],
            year=int(data['year']),
            pages=int(data['pages']),
            genre=data['genre'],
            rating=float(data['rating']),
            price=float(data['price'])
        )
    
    @classmethod
    def from_db_row(cls, row: tuple) -> 'Book':
        """
        Erstellt ein Book-Objekt aus einer Datenbankzeile.
        
        Args:
            row: Tuple mit (id, title, author, year, pages, genre, rating, price)
            
        Returns:
            Neues Book-Objekt
        """
        return cls(
            id=row[0],
            title=row[1],
            author=row[2],
            year=row[3],
            pages=row[4],
            genre=row[5],
            rating=row[6],
            price=row[7]
        )
