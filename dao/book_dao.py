"""
Book DAO (Data Access Object)
=============================
Kapselt alle Datenbankoperationen für Bücher.
Bietet CRUD-Operationen und funktionale Hilfsmethoden.
"""

import sqlite3
from typing import List, Optional, Callable
from functools import reduce

# Importiere aus dem models Package
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.book import Book
from models.statistics import BookStatistics, GenreStatistics, AuthorStatistics


class BookDao:
    """
    Data Access Object für die Book-Entität.
    
    Diese Klasse implementiert das DAO-Pattern und bietet:
    - CRUD-Operationen (Create, Read, Update, Delete)
    - Funktionale Methoden mit Filter, Map, Reduce
    - Statistische Aggregationen
    
    Beispiel:
        dao = BookDao('books.db')
        books = dao.get_all_books()
        fantasy = dao.get_books_by_genre('Fantasy')
    """
    
    def __init__(self, db_file: str):
        """
        Initialisiert die Datenbankverbindung.
        
        Args:
            db_file: Pfad zur SQLite-Datenbankdatei
        """
        self.db_file = db_file
        self.conn = sqlite3.connect(db_file, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._create_table()
        self._seed_initial_data()
    
    def _create_table(self):
        """Erstellt die books-Tabelle falls nicht vorhanden."""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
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
            book: Das hinzuzufügende Buch (id wird ignoriert)
            
        Returns:
            Das Buch mit der zugewiesenen id
        """
        self.cursor.execute('''
            INSERT INTO books (title, author, year, pages, genre, rating, price)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (book.title, book.author, book.year, book.pages, 
              book.genre, book.rating, book.price))
        self.conn.commit()
        
        # Neue ID zuweisen
        book.id = self.cursor.lastrowid
        return book
    
    def get_book(self, book_id: int) -> Optional[Book]:
        """
        Ruft ein einzelnes Buch ab (Read).
        
        Args:
            book_id: Die ID des gesuchten Buches
            
        Returns:
            Das Buch oder None falls nicht gefunden
        """
        self.cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        row = self.cursor.fetchone()
        
        if row:
            return Book.from_db_row(row)
        return None
    
    def get_all_books(self) -> List[Book]:
        """
        Ruft alle Bücher ab (Read All).
        
        Returns:
            Liste aller Bücher
        """
        self.cursor.execute("SELECT * FROM books ORDER BY title")
        rows = self.cursor.fetchall()
        
        # Map: Konvertiert jede Zeile zu einem Book-Objekt
        return list(map(Book.from_db_row, rows))
    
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
            SET title = ?, author = ?, year = ?, pages = ?, 
                genre = ?, rating = ?, price = ?
            WHERE id = ?
        ''', (book.title, book.author, book.year, book.pages, 
              book.genre, book.rating, book.price, book.id))
        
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
        self.cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        
        if self.cursor.rowcount > 0:
            self.conn.commit()
            return True
        return False
    
    # =========================================================================
    # Funktionale Methoden mit Higher-Order Functions
    # =========================================================================
    
    def get_books_filtered(self, filter_func: Callable[[Book], bool]) -> List[Book]:
        """
        Higher-Order Function: Filtert Bücher mit einer benutzerdefinierten Funktion.
        
        Dies ist ein Beispiel für B2F: Funktionen als Argumente verwenden.
        
        Args:
            filter_func: Eine Funktion die True/False für jedes Buch zurückgibt
            
        Returns:
            Liste der gefilterten Bücher
            
        Beispiel:
            # Bücher mit Rating > 4.5
            high_rated = dao.get_books_filtered(lambda b: b.rating > 4.5)
        """
        all_books = self.get_all_books()
        return list(filter(filter_func, all_books))
    
    def get_books_by_genre(self, genre: str) -> List[Book]:
        """
        Filter: Bücher nach Genre.
        Verwendet intern get_books_filtered mit Lambda.
        """
        return self.get_books_filtered(lambda book: book.genre == genre)
    
    def get_books_by_author(self, author: str) -> List[Book]:
        """Filter: Bücher nach Autor."""
        return self.get_books_filtered(
            lambda book: book.author.lower() == author.lower()
        )
    
    def get_books_by_rating_range(self, min_rating: float, max_rating: float = 5.0) -> List[Book]:
        """
        Filter: Bücher nach Bewertungsbereich.
        Verwendet Lambda mit mehreren Bedingungen.
        """
        return self.get_books_filtered(
            lambda book: min_rating <= book.rating <= max_rating
        )
    
    def search_books(self, search_term: str) -> List[Book]:
        """
        Sucht in Titel und Autor.
        Demonstriert Closure-Verwendung.
        """
        search_lower = search_term.lower()
        
        # Diese innere Funktion ist ein Closure - sie "schliesst über" search_lower
        def matches_search(book: Book) -> bool:
            return (search_lower in book.title.lower() or 
                    search_lower in book.author.lower())
        
        return self.get_books_filtered(matches_search)
    
    def get_books_sorted(self, sort_key: str = "title", reverse: bool = False) -> List[Book]:
        """
        Sortiert Bücher mit Lambda-Ausdrücken.
        
        Demonstriert B3E: Lambda für Programmfluss-Steuerung.
        
        Args:
            sort_key: Sortierkriterium (title, year, rating, pages, price, author)
            reverse: Absteigende Sortierung
        """
        # Dictionary mit Lambda-Funktionen für verschiedene Sortierungen
        sort_functions = {
            "title": lambda b: b.title.lower(),
            "year": lambda b: b.year,
            "rating": lambda b: b.rating,
            "pages": lambda b: b.pages,
            "price": lambda b: b.price,
            "author": lambda b: b.author.lower(),
        }
        
        books = self.get_all_books()
        sort_func = sort_functions.get(sort_key, sort_functions["title"])
        return sorted(books, key=sort_func, reverse=reverse)
    
    # =========================================================================
    # Statistik-Methoden mit Reduce
    # =========================================================================
    
    def get_statistics(self) -> BookStatistics:
        """
        Berechnet Bibliotheksstatistiken mit Reduce.
        
        Demonstriert B4E: Reduce für komplexe Aggregation.
        
        Returns:
            BookStatistics-Objekt mit aggregierten Daten
        """
        books = self.get_all_books()
        
        if not books:
            return BookStatistics()
        
        # Reduce: Aggregiert alle numerischen Werte in einem Durchlauf
        totals = reduce(
            lambda acc, book: {
                "pages": acc["pages"] + book.pages,
                "price": acc["price"] + book.price,
                "rating_sum": acc["rating_sum"] + book.rating
            },
            books,
            {"pages": 0, "price": 0, "rating_sum": 0}
        )
        
        # Map: Extrahiere Jahre für min/max
        years = list(map(lambda b: b.year, books))
        
        # Filter: Hochbewertete Bücher (>= 4.5)
        highly_rated = list(filter(lambda b: b.rating >= 4.5, books))
        
        # Map: Extrahiere einzigartige Genres und Autoren
        genres = sorted(list(set(map(lambda b: b.genre, books))))
        authors = sorted(list(set(map(lambda b: b.author, books))))
        
        return BookStatistics(
            total_books=len(books),
            total_pages=totals["pages"],
            total_value=round(totals["price"], 2),
            average_rating=round(totals["rating_sum"] / len(books), 2),
            average_pages=round(totals["pages"] / len(books)),
            average_price=round(totals["price"] / len(books), 2),
            oldest_year=min(years),
            newest_year=max(years),
            genres=genres,
            authors=authors,
            highly_rated_count=len(highly_rated),
            highly_rated_titles=list(map(lambda b: b.title, highly_rated))
        )
    
    def get_genre_statistics(self) -> List[GenreStatistics]:
        """
        Aggregiert Statistiken pro Genre mit Reduce.
        
        Demonstriert B4E: Komplexe Datenverarbeitungsaufgabe mit Reduce.
        
        Returns:
            Liste von GenreStatistics-Objekten
        """
        books = self.get_all_books()
        
        # Reduce: Gruppiert Bücher nach Genre in einem Dictionary
        def accumulate_by_genre(acc: dict, book: Book) -> dict:
            genre = book.genre
            if genre not in acc:
                acc[genre] = GenreStatistics(
                    genre=genre,
                    count=0,
                    total_pages=0,
                    total_price=0.0,
                    total_rating=0.0,
                    books=[]
                )
            
            stats = acc[genre]
            stats.count += 1
            stats.total_pages += book.pages
            stats.total_price += book.price
            stats.total_rating += book.rating
            stats.books.append(book.title)
            
            return acc
        
        grouped = reduce(accumulate_by_genre, books, {})
        
        # Map: Berechne Durchschnitte für jede Genre-Statistik
        result = []
        for stats in grouped.values():
            stats.calculate_averages()
            result.append(stats)
        
        return sorted(result, key=lambda s: s.genre)
    
    def get_author_statistics(self) -> List[AuthorStatistics]:
        """
        Aggregiert Statistiken pro Autor mit Reduce.
        """
        books = self.get_all_books()
        
        def accumulate_by_author(acc: dict, book: Book) -> dict:
            author = book.author
            if author not in acc:
                acc[author] = AuthorStatistics(author=author)
            
            stats = acc[author]
            stats.count += 1
            stats.total_pages += book.pages
            stats.total_price += book.price
            stats.books.append(book.title)
            
            return acc
        
        grouped = reduce(accumulate_by_author, books, {})
        
        return sorted(grouped.values(), key=lambda s: s.author)
    
    def get_all_genres(self) -> List[str]:
        """
        Map: Extrahiert alle einzigartigen Genres.
        
        Demonstriert B4G: Einfache Map-Anwendung.
        """
        books = self.get_all_books()
        # Map extrahiert Genre, set entfernt Duplikate
        return sorted(list(set(map(lambda b: b.genre, books))))
    
    def get_all_authors(self) -> List[str]:
        """Map: Extrahiert alle einzigartigen Autoren."""
        books = self.get_all_books()
        return sorted(list(set(map(lambda b: b.author, books))))
    
    def close(self):
        """Schliesst die Datenbankverbindung."""
        self.conn.close()
    
    def reset(self):
        """Löscht alle Daten und fügt Testdaten neu ein."""
        self.cursor.execute("DELETE FROM books")
        self.conn.commit()
        self._seed_initial_data()
