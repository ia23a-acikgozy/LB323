"""
Data Access Object (DAO) für Bücher
===================================
Kapselt alle Datenbankoperationen und bietet eine saubere Schnittstelle.
Kombiniert mit funktionalen Programmierkonzepten.
"""

import sqlite3
from typing import List, Optional, Callable
from functools import reduce
from models import Book, BookStatistics, GenreStatistics
import copy


class BookDao:
    """
    Data Access Object für die Book-Entität.
    
    Bietet CRUD-Operationen und funktionale Hilfsmethoden.
    """
    
    def __init__(self, db_file: str):
        """Initialisiert die Datenbankverbindung."""
        self.db_file = db_file
        self.conn = sqlite3.connect(db_file, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_table()
        self._seed_initial_data()
    
    def create_table(self):
        """Erstellt die books-Tabelle falls nicht vorhanden."""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year INTEGER NOT NULL,
                pages INTEGER NOT NULL,
                genre TEXT NOT NULL,
                rating REAL NOT NULL,
                price REAL NOT NULL
            )
        ''')
        self.conn.commit()
    
    def _seed_initial_data(self):
        """Fügt initiale Testdaten ein, falls die Tabelle leer ist."""
        self.cursor.execute("SELECT COUNT(*) FROM books")
        count = self.cursor.fetchone()[0]
        
        if count == 0:
            initial_books = [
                ("Der Prozess", "Franz Kafka", 1925, 304, "Klassiker", 4.5, 12.99),
                ("1984", "George Orwell", 1949, 328, "Dystopie", 4.8, 9.99),
                ("Der Hobbit", "J.R.R. Tolkien", 1937, 310, "Fantasy", 4.7, 14.99),
                ("Stolz und Vorurteil", "Jane Austen", 1813, 432, "Klassiker", 4.6, 8.99),
                ("Die Verwandlung", "Franz Kafka", 1915, 96, "Klassiker", 4.3, 6.99),
                ("Brave New World", "Aldous Huxley", 1932, 288, "Dystopie", 4.4, 11.99),
                ("Der Herr der Ringe", "J.R.R. Tolkien", 1954, 1178, "Fantasy", 4.9, 29.99),
                ("Fahrenheit 451", "Ray Bradbury", 1953, 194, "Dystopie", 4.5, 10.99),
                ("Der Name der Rose", "Umberto Eco", 1980, 632, "Krimi", 4.2, 13.99),
                ("Das Parfum", "Patrick Süskind", 1985, 320, "Thriller", 4.4, 11.99),
            ]
            
            self.cursor.executemany('''
                INSERT INTO books (title, author, year, pages, genre, rating, price)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', initial_books)
            self.conn.commit()
    
    # =========================================================================
    # CRUD-Operationen
    # =========================================================================
    
    def add_book(self, book: Book) -> Book:
        """
        Fügt ein neues Buch hinzu (Create).
        
        Args:
            book: Das hinzuzufügende Buch (book_id wird ignoriert)
            
        Returns:
            Das Buch mit der zugewiesenen book_id
        """
        self.cursor.execute('''
            INSERT INTO books (title, author, year, pages, genre, rating, price)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (book.title, book.author, book.year, book.pages, 
              book.genre, book.rating, book.price))
        self.conn.commit()
        book.book_id = self.cursor.lastrowid
        return book
    
    def get_book(self, book_id: int) -> Optional[Book]:
        """
        Ruft ein einzelnes Buch ab (Read).
        
        Args:
            book_id: Die ID des gesuchten Buches
            
        Returns:
            Das Buch oder None falls nicht gefunden
        """
        self.cursor.execute("SELECT * FROM books WHERE book_id = ?", (book_id,))
        row = self.cursor.fetchone()
        if row:
            return Book(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7])
        return None
    
    def get_all_books(self) -> List[Book]:
        """
        Ruft alle Bücher ab (Read All).
        
        Returns:
            Liste aller Bücher
        """
        self.cursor.execute("SELECT * FROM books")
        rows = self.cursor.fetchall()
        # Map: Konvertiert jede Zeile zu einem Book-Objekt
        return list(map(
            lambda row: Book(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]),
            rows
        ))
    
    def update_book(self, book: Book) -> bool:
        """
        Aktualisiert ein bestehendes Buch (Update).
        
        Args:
            book: Das zu aktualisierende Buch
            
        Returns:
            True bei Erfolg, False wenn Buch nicht gefunden
        """
        self.cursor.execute('''
            UPDATE books 
            SET title = ?, author = ?, year = ?, pages = ?, genre = ?, rating = ?, price = ?
            WHERE book_id = ?
        ''', (book.title, book.author, book.year, book.pages, 
              book.genre, book.rating, book.price, book.book_id))
        
        if self.cursor.rowcount > 0:
            self.conn.commit()
            return True
        return False
    
    def delete_book(self, book_id: int) -> bool:
        """
        Löscht ein Buch (Delete).
        
        Args:
            book_id: Die ID des zu löschenden Buches
            
        Returns:
            True bei Erfolg, False wenn Buch nicht gefunden
        """
        self.cursor.execute("DELETE FROM books WHERE book_id = ?", (book_id,))
        
        if self.cursor.rowcount > 0:
            self.conn.commit()
            return True
        return False
    
    # =========================================================================
    # Funktionale Methoden mit Filter, Map, Reduce
    # =========================================================================
    
    def get_books_filtered(self, filter_func: Callable[[Book], bool]) -> List[Book]:
        """
        Higher-Order Function: Filtert Bücher mit einer benutzerdefinierten Funktion.
        
        Args:
            filter_func: Eine Funktion die True/False für jedes Buch zurückgibt
            
        Returns:
            Liste der gefilterten Bücher
        """
        all_books = self.get_all_books()
        return list(filter(filter_func, all_books))
    
    def get_books_by_genre(self, genre: str) -> List[Book]:
        """Filter: Bücher nach Genre."""
        return self.get_books_filtered(lambda book: book.genre == genre)
    
    def get_books_by_author(self, author: str) -> List[Book]:
        """Filter: Bücher nach Autor."""
        return self.get_books_filtered(lambda book: book.author == author)
    
    def get_books_by_rating_range(self, min_rating: float, max_rating: float = 5.0) -> List[Book]:
        """Filter: Bücher nach Bewertungsbereich."""
        return self.get_books_filtered(
            lambda book: min_rating <= book.rating <= max_rating
        )
    
    def search_books(self, search_term: str) -> List[Book]:
        """
        Closure-basierte Suche in Titel und Autor.
        """
        search_lower = search_term.lower()
        
        def matches_search(book: Book) -> bool:
            """Closure: schließt über search_lower"""
            return (search_lower in book.title.lower() or 
                    search_lower in book.author.lower())
        
        return self.get_books_filtered(matches_search)
    
    def get_books_sorted(self, sort_key: str = "title", reverse: bool = False) -> List[Book]:
        """
        Sortiert Bücher mit Lambda-Ausdrücken.
        
        Args:
            sort_key: Sortierkriterium (title, year, rating, pages, price)
            reverse: Absteigende Sortierung
        """
        sort_functions = {
            "title": lambda b: b.title.lower(),
            "year": lambda b: b.year,
            "rating": lambda b: -b.rating if not reverse else b.rating,
            "pages": lambda b: b.pages,
            "price": lambda b: b.price,
            "author": lambda b: b.author.lower(),
        }
        
        books = self.get_all_books()
        sort_func = sort_functions.get(sort_key, sort_functions["title"])
        return sorted(books, key=sort_func, reverse=reverse)
    
    def get_statistics(self) -> BookStatistics:
        """
        Berechnet Bibliotheksstatistiken mit Reduce.
        
        Returns:
            BookStatistics-Objekt mit aggregierten Daten
        """
        books = self.get_all_books()
        
        if not books:
            return BookStatistics()
        
        # Reduce: Aggregiert alle Werte in einem Durchlauf
        totals = reduce(
            lambda acc, book: {
                "pages": acc["pages"] + book.pages,
                "price": acc["price"] + book.price,
                "rating_sum": acc["rating_sum"] + book.rating
            },
            books,
            {"pages": 0, "price": 0, "rating_sum": 0}
        )
        
        # Map: Extrahiere einzigartige Genres und Autoren
        genres = list(set(map(lambda b: b.genre, books)))
        authors = list(set(map(lambda b: b.author, books)))
        
        return BookStatistics(
            total_books=len(books),
            total_pages=totals["pages"],
            total_value=round(totals["price"], 2),
            average_rating=round(totals["rating_sum"] / len(books), 2),
            genres=genres,
            authors=authors
        )
    
    def get_genre_statistics(self) -> List[GenreStatistics]:
        """
        Aggregiert Statistiken pro Genre mit Reduce.
        
        Returns:
            Liste von GenreStatistics-Objekten
        """
        books = self.get_all_books()
        
        # Reduce: Gruppiert Bücher nach Genre
        def accumulate_by_genre(acc: dict, book: Book) -> dict:
            genre = book.genre
            if genre not in acc:
                acc[genre] = {
                    "count": 0,
                    "total_pages": 0,
                    "total_price": 0,
                    "total_rating": 0,
                    "books": []
                }
            acc[genre]["count"] += 1
            acc[genre]["total_pages"] += book.pages
            acc[genre]["total_price"] += book.price
            acc[genre]["total_rating"] += book.rating
            acc[genre]["books"].append(book.title)
            return acc
        
        grouped = reduce(accumulate_by_genre, books, {})
        
        # Map: Konvertiert zu GenreStatistics-Objekten
        return list(map(
            lambda item: GenreStatistics(
                genre=item[0],
                count=item[1]["count"],
                total_pages=item[1]["total_pages"],
                total_price=round(item[1]["total_price"], 2),
                avg_rating=round(item[1]["total_rating"] / item[1]["count"], 2),
                avg_pages=round(item[1]["total_pages"] / item[1]["count"]),
                avg_price=round(item[1]["total_price"] / item[1]["count"], 2),
                books=item[1]["books"]
            ),
            grouped.items()
        ))
    
    def get_all_genres(self) -> List[str]:
        """Map: Extrahiert alle einzigartigen Genres."""
        books = self.get_all_books()
        return sorted(list(set(map(lambda b: b.genre, books))))
    
    def close(self):
        """Schliesst die Datenbankverbindung."""
        self.conn.close()


# =============================================================================
# Funktionale Hilfsfunktionen (Pure Functions)
# =============================================================================

def calculate_price_per_page(book: Book) -> float:
    """Pure Function: Berechnet Preis pro Seite."""
    return round(book.price / book.pages, 4) if book.pages > 0 else 0


def calculate_value_score(book: Book) -> float:
    """Pure Function: Berechnet Value-Score (Rating * 100 / Preis)."""
    return round(book.rating * 100 / book.price, 2) if book.price > 0 else 0


def enrich_book_with_calculations(book: Book) -> dict:
    """
    Pure Function: Fügt berechnete Felder zu einem Buch hinzu.
    Gibt ein neues Dictionary zurück (immutable).
    """
    book_dict = book.to_dict()
    book_dict["price_per_page"] = calculate_price_per_page(book)
    book_dict["value_score"] = calculate_value_score(book)
    return book_dict


def create_genre_filter(genre: str) -> Callable[[Book], bool]:
    """
    Closure Factory: Erstellt einen Genre-Filter.
    
    Args:
        genre: Das zu filternde Genre
        
    Returns:
        Eine Filter-Funktion
    """
    def filter_func(book: Book) -> bool:
        return book.genre == genre
    return filter_func


def create_rating_filter(min_rating: float) -> Callable[[Book], bool]:
    """
    Closure Factory: Erstellt einen Mindestbewertungs-Filter.
    """
    def filter_func(book: Book) -> bool:
        return book.rating >= min_rating
    return filter_func


def compose_filters(*filters: Callable[[Book], bool]) -> Callable[[Book], bool]:
    """
    Higher-Order Function: Kombiniert mehrere Filter zu einem.
    
    Args:
        *filters: Beliebig viele Filter-Funktionen
        
    Returns:
        Eine kombinierte Filter-Funktion (AND-Verknüpfung)
    """
    def combined_filter(book: Book) -> bool:
        return all(f(book) for f in filters)
    return combined_filter
