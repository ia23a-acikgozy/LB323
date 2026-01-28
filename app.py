"""
Buchverwaltungs- und Statistik-System
=====================================
Hauptanwendung mit Flask.

Architektur:
    - models/     : Datenmodelle mit @dataclass
    - dao/        : Data Access Objects für Datenbankzugriff
    - api/        : RESTful API Blueprint
    - templates/  : Jinja2 HTML-Templates
    - app.py      : Diese Datei - Flask-Anwendung

Starten:
    python app.py
    
Browser:
    http://localhost:5000
"""

from flask import Flask, render_template, request, redirect, url_for
from functools import reduce
import os

# Eigene Module importieren
from models import Book, BookStatistics
from dao import (
    BookDao,
    enrich_book_with_calculations,
    create_genre_filter,
    create_rating_filter,
    compose_filters
)
from api import books_api, init_dao


# =============================================================================
# Flask App Konfiguration
# =============================================================================

app = Flask(__name__)

# DAO initialisieren (Datenbankverbindung)
dao = BookDao('books.db')

# API Blueprint registrieren mit URL-Präfix /api
init_dao(dao)
app.register_blueprint(books_api, url_prefix='/api')


# =============================================================================
# Funktionale Hilfsfunktionen für Templates
# =============================================================================

def filter_and_sort_books(books: list, search: str = None, genre: str = None,
                          min_rating: float = None, sort_by: str = "title") -> list:
    """
    Pipeline: Kombiniert Filter und Sortierung.
    
    Demonstriert funktionale Komposition (B1F, B1E).
    
    Args:
        books: Liste von Book-Objekten
        search: Suchbegriff (optional)
        genre: Genre-Filter (optional)
        min_rating: Mindestbewertung (optional)
        sort_by: Sortierfeld
        
    Returns:
        Gefilterte und sortierte Liste
    """
    result = books
    
    # Schritt 1: Suchfilter anwenden
    if search:
        search_lower = search.lower()
        result = list(filter(
            lambda b: search_lower in b.title.lower() or search_lower in b.author.lower(),
            result
        ))
    
    # Schritt 2: Genre-Filter anwenden
    if genre:
        genre_filter = create_genre_filter(genre)
        result = list(filter(genre_filter, result))
    
    # Schritt 3: Rating-Filter anwenden
    if min_rating:
        rating_filter = create_rating_filter(float(min_rating))
        result = list(filter(rating_filter, result))
    
    # Schritt 4: Sortierung (Lambda-Ausdrücke)
    sort_functions = {
        "title": lambda b: b.title.lower(),
        "year": lambda b: b.year,
        "rating": lambda b: -b.rating,  # Absteigend
        "pages": lambda b: b.pages,
        "price": lambda b: b.price,
        "author": lambda b: b.author.lower(),
    }
    
    sort_func = sort_functions.get(sort_by, sort_functions["title"])
    result = sorted(result, key=sort_func)
    
    return result


# =============================================================================
# Web Routes
# =============================================================================

@app.route("/")
def index():
    """Hauptseite mit Buchübersicht."""
    # Query-Parameter
    search = request.args.get("search", "")
    genre = request.args.get("genre", "")
    min_rating = request.args.get("min_rating", "")
    sort_by = request.args.get("sort", "title")
    
    # Alle Bücher holen
    books = dao.get_all_books()
    
    # Funktionale Pipeline anwenden
    filtered_books = filter_and_sort_books(
        books,
        search=search if search else None,
        genre=genre if genre else None,
        min_rating=min_rating if min_rating else None,
        sort_by=sort_by
    )
    
    # Map: Mit berechneten Feldern anreichern
    enriched_books = list(map(enrich_book_with_calculations, filtered_books))
    
    # Daten für Template
    all_genres = dao.get_all_genres()
    summary = dao.get_statistics()
    
    return render_template(
        "index.html",
        books=enriched_books,
        genres=all_genres,
        summary=summary.to_dict(),
        search=search,
        selected_genre=genre,
        selected_rating=min_rating,
        selected_sort=sort_by
    )


@app.route("/statistics")
def statistics():
    """Detaillierte Statistikseite."""
    # Statistiken vom DAO
    genre_stats = dao.get_genre_statistics()
    author_stats = dao.get_author_statistics()
    library_summary = dao.get_statistics()
    
    # Bücher für Top-Listen
    books = dao.get_all_books()
    
    # Lambda-Sortierung für Top-Listen (B3E)
    top_rated = sorted(books, key=lambda b: -b.rating)[:5]
    longest_books = sorted(books, key=lambda b: -b.pages)[:5]
    
    # Best Value mit berechneten Feldern
    enriched = list(map(enrich_book_with_calculations, books))
    best_value = sorted(enriched, key=lambda b: -b["value_score"])[:5]
    
    # Genre-Stats zu Dict für Template
    genre_stats_dict = {gs.genre: gs.to_dict() for gs in genre_stats}
    
    # Author-Stats zu Dict für Template
    author_stats_dict = {a.author: a.to_dict() for a in author_stats}
    
    return render_template(
        "statistics.html",
        genre_stats=genre_stats_dict,
        author_stats=author_stats_dict,
        summary=library_summary.to_dict(),
        top_rated=top_rated,
        longest_books=longest_books,
        best_value=best_value
    )


@app.route("/add", methods=["GET", "POST"])
def add_book():
    """Buch hinzufügen."""
    if request.method == "POST":
        # Book-Objekt aus Formular erstellen
        new_book = Book(
            id=None,
            title=request.form["title"],
            author=request.form["author"],
            year=int(request.form["year"]),
            pages=int(request.form["pages"]),
            genre=request.form["genre"],
            rating=float(request.form["rating"]),
            price=float(request.form["price"])
        )
        
        # Über DAO speichern
        dao.add_book(new_book)
        return redirect(url_for("index"))
    
    # GET: Formular anzeigen
    all_genres = dao.get_all_genres()
    return render_template("add_book.html", genres=all_genres)


@app.route("/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    """Buch bearbeiten."""
    book = dao.get_book(book_id)
    
    if not book:
        return redirect(url_for("index"))
    
    if request.method == "POST":
        # Buch aktualisieren
        book.title = request.form["title"]
        book.author = request.form["author"]
        book.year = int(request.form["year"])
        book.pages = int(request.form["pages"])
        book.genre = request.form["genre"]
        book.rating = float(request.form["rating"])
        book.price = float(request.form["price"])
        
        dao.update_book(book)
        return redirect(url_for("index"))
    
    # GET: Formular mit Daten anzeigen
    all_genres = dao.get_all_genres()
    return render_template("edit_book.html", book=book, genres=all_genres)


@app.route("/delete/<int:book_id>")
def delete_book_route(book_id):
    """Buch löschen."""
    dao.delete_book(book_id)
    return redirect(url_for("index"))


@app.route("/compare")
def compare_paradigms():
    """Seite zum Vergleich der Programmierparadigmen."""
    books = dao.get_all_books()
    
    # =====================================================
    # PROZEDURALER ANSATZ (zum Vergleich - SCHLECHTER CODE)
    # =====================================================
    def calculate_stats_procedural(books):
        """
        Prozeduraler Code:
        - Mutable State (total_pages wird verändert)
        - Mehrere Verantwortlichkeiten
        - Schwer zu testen
        """
        total_pages = 0
        total_price = 0
        genres = []
        
        for book in books:
            total_pages = total_pages + book.pages
            total_price = total_price + book.price
            if book.genre not in genres:
                genres.append(book.genre)
        
        avg_pages = total_pages / len(books) if books else 0
        
        return {
            "total_pages": total_pages,
            "avg_pages": round(avg_pages, 2),
            "total_price": round(total_price, 2),
            "genres": genres
        }
    
    # =====================================================
    # FUNKTIONALER ANSATZ (GUTER CODE)
    # =====================================================
    def calculate_stats_functional(books):
        """
        Funktionaler Code:
        - Pure Functions (reduce, map)
        - Keine Seiteneffekte
        - Leicht zu testen
        - Wiederverwendbar
        """
        # Reduce für Aggregation
        total_pages = reduce(lambda acc, b: acc + b.pages, books, 0)
        total_price = reduce(lambda acc, b: acc + b.price, books, 0)
        
        # Map + Set für einzigartige Genres
        genres = list(set(map(lambda b: b.genre, books)))
        
        avg_pages = total_pages / len(books) if books else 0
        
        return {
            "total_pages": total_pages,
            "avg_pages": round(avg_pages, 2),
            "total_price": round(total_price, 2),
            "genres": genres
        }
    
    procedural_result = calculate_stats_procedural(books)
    functional_result = calculate_stats_functional(books)
    
    # Sample books für Anzeige
    books_sample = [b.to_dict() for b in books[:3]]
    
    return render_template(
        "compare.html",
        procedural_result=procedural_result,
        functional_result=functional_result,
        books_sample=books_sample
    )


@app.route("/api-docs")
def api_docs():
    """API-Dokumentationsseite."""
    return render_template("api_docs.html")


@app.route("/reset")
def reset_data():
    """Setzt die Datenbank auf Ursprungszustand zurück."""
    dao.reset()
    return redirect(url_for("index"))


# =============================================================================
# Fehlerbehandlung
# =============================================================================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


# =============================================================================
# App starten
# =============================================================================

if __name__ == "__main__":
    print("=" * 50)
    print("Buchverwaltungs-System")
    print("=" * 50)
    print("Web-Interface: http://localhost:5000")
    print("API-Docs:      http://localhost:5000/api-docs")
    print("API-Endpunkt:  http://localhost:5000/api/books")
    print("=" * 50)
    
    app.run(debug=True, port=5000)
