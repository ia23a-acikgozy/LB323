"""
Functional Helpers
==================
Pure Functions und Higher-Order Functions für funktionale Programmierung.
"""

from typing import Callable
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.book import Book


# =============================================================================
# Pure Functions (A1G)
# Diese Funktionen haben keine Seiteneffekte und liefern bei gleichem Input
# immer den gleichen Output.
# =============================================================================

def calculate_price_per_page(book: Book) -> float:
    """
    Pure Function: Berechnet den Preis pro Seite.
    
    - Keine Seiteneffekte
    - Gleicher Input = Gleicher Output
    - Verändert das Buch-Objekt nicht
    
    Args:
        book: Das Buch
        
    Returns:
        Preis pro Seite (gerundet auf 4 Dezimalstellen)
    """
    if book.pages <= 0:
        return 0.0
    return round(book.price / book.pages, 4)


def calculate_value_score(book: Book) -> float:
    """
    Pure Function: Berechnet einen Value-Score.
    
    Formel: (Rating * 100) / Preis
    Je höher der Score, desto besser das Preis-Leistungs-Verhältnis.
    
    Args:
        book: Das Buch
        
    Returns:
        Value-Score (gerundet auf 2 Dezimalstellen)
    """
    if book.price <= 0:
        return 0.0
    return round(book.rating * 100 / book.price, 2)


def enrich_book_with_calculations(book: Book) -> dict:
    """
    Pure Function: Fügt berechnete Felder zu einem Buch hinzu.
    
    WICHTIG: Diese Funktion verändert das Original-Objekt NICHT!
    Stattdessen wird ein neues Dictionary zurückgegeben.
    Dies demonstriert das Immutability-Prinzip (A1F).
    
    Args:
        book: Das Original-Buch
        
    Returns:
        Neues Dictionary mit allen Feldern plus berechnete Werte
    """
    book_dict = book.to_dict()
    book_dict["price_per_page"] = calculate_price_per_page(book)
    book_dict["value_score"] = calculate_value_score(book)
    return book_dict


# =============================================================================
# Closure Factories (B2E)
# Diese Funktionen erstellen und geben andere Funktionen zurück.
# Die inneren Funktionen "schliessen über" die äusseren Variablen.
# =============================================================================

def create_genre_filter(genre: str) -> Callable[[Book], bool]:
    """
    Closure Factory: Erstellt einen Genre-Filter.
    
    Die zurückgegebene Funktion "schliesst über" den genre-Parameter.
    Das bedeutet, sie hat auch nach dem Aufruf von create_genre_filter
    noch Zugriff auf den genre-Wert.
    
    Args:
        genre: Das zu filternde Genre
        
    Returns:
        Eine Filter-Funktion
        
    Beispiel:
        fantasy_filter = create_genre_filter("Fantasy")
        fantasy_books = filter(fantasy_filter, all_books)
    """
    def filter_func(book: Book) -> bool:
        # Diese Funktion hat Zugriff auf 'genre' aus dem äusseren Scope
        return book.genre == genre
    
    return filter_func


def create_rating_filter(min_rating: float) -> Callable[[Book], bool]:
    """
    Closure Factory: Erstellt einen Mindestbewertungs-Filter.
    
    Args:
        min_rating: Mindestbewertung (1.0 - 5.0)
        
    Returns:
        Eine Filter-Funktion
    """
    def filter_func(book: Book) -> bool:
        return book.rating >= min_rating
    
    return filter_func


def create_search_filter(search_term: str) -> Callable[[Book], bool]:
    """
    Closure Factory: Erstellt einen Such-Filter für Titel und Autor.
    
    Args:
        search_term: Der Suchbegriff
        
    Returns:
        Eine Filter-Funktion die True zurückgibt wenn
        der Suchbegriff in Titel oder Autor vorkommt
    """
    search_lower = search_term.lower()
    
    def filter_func(book: Book) -> bool:
        return (search_lower in book.title.lower() or 
                search_lower in book.author.lower())
    
    return filter_func


def create_range_filter(field: str, min_val: float = None, max_val: float = None) -> Callable[[Book], bool]:
    """
    Closure Factory: Erstellt einen Bereichsfilter für numerische Felder.
    
    Args:
        field: Name des Feldes (year, pages, price, rating)
        min_val: Minimalwert (optional)
        max_val: Maximalwert (optional)
        
    Returns:
        Eine Filter-Funktion
    """
    def filter_func(book: Book) -> bool:
        value = getattr(book, field, 0)
        
        if min_val is not None and value < min_val:
            return False
        if max_val is not None and value > max_val:
            return False
        
        return True
    
    return filter_func


# =============================================================================
# Higher-Order Functions (B2F)
# Diese Funktionen nehmen andere Funktionen als Argumente.
# =============================================================================

def compose_filters(*filters: Callable[[Book], bool]) -> Callable[[Book], bool]:
    """
    Higher-Order Function: Kombiniert mehrere Filter zu einem.
    
    Alle Filter werden mit AND verknüpft - ein Buch muss alle
    Filter bestehen um im Ergebnis zu erscheinen.
    
    Args:
        *filters: Beliebig viele Filter-Funktionen
        
    Returns:
        Eine kombinierte Filter-Funktion
        
    Beispiel:
        combined = compose_filters(
            create_genre_filter("Fantasy"),
            create_rating_filter(4.5)
        )
        # Findet Fantasy-Bücher mit Rating >= 4.5
    """
    def combined_filter(book: Book) -> bool:
        # all() gibt True zurück wenn ALLE Filter True zurückgeben
        return all(f(book) for f in filters)
    
    return combined_filter


def apply_filters(books: list, *filter_functions) -> list:
    """
    Higher-Order Function: Wendet mehrere Filter nacheinander an.
    
    Args:
        books: Liste von Book-Objekten
        *filter_functions: Beliebig viele Filter-Funktionen
        
    Returns:
        Gefilterte Liste
    """
    result = books
    for filter_func in filter_functions:
        result = list(filter(filter_func, result))
    return result


def create_sort_key(field: str, reverse: bool = False) -> Callable[[Book], any]:
    """
    Higher-Order Function: Erstellt eine Sortierfunktion.
    
    Args:
        field: Feldname zum Sortieren
        reverse: Wenn True, wird absteigend sortiert
        
    Returns:
        Eine Funktion die als key für sorted() verwendet werden kann
    """
    def sort_key(book: Book):
        value = getattr(book, field, "")
        if isinstance(value, str):
            value = value.lower()
        if reverse:
            # Für numerische Werte negieren
            if isinstance(value, (int, float)):
                return -value
        return value
    
    return sort_key
