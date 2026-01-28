"""
RESTful API Blueprint für Bücher
================================
Implementiert eine vollständige REST-API mit allen HTTP-Methoden.
Verwendet DAO-Pattern und funktionale Konzepte.
"""

from flask import Blueprint, request, jsonify
from models import Book
from dao import (
    BookDao, 
    enrich_book_with_calculations,
    create_genre_filter,
    create_rating_filter,
    compose_filters
)
from functools import reduce

# Blueprint erstellen
books_api = Blueprint('books_api', __name__)

# DAO-Instanz (wird in app.py initialisiert und hier referenziert)
dao: BookDao = None


def init_dao(dao_instance: BookDao):
    """Initialisiert die DAO-Referenz für den Blueprint."""
    global dao
    dao = dao_instance


# =============================================================================
# RESTful API Endpunkte - CRUD Operationen
# =============================================================================

@books_api.route('/books', methods=['GET'])
def get_all_books():
    """
    GET /api/books - Alle Bücher abrufen
    
    Query Parameters:
        - genre: Filter nach Genre
        - author: Filter nach Autor
        - min_rating: Mindestbewertung
        - search: Suchbegriff (Titel/Autor)
        - sort: Sortierfeld (title, year, rating, pages, price)
        - order: Sortierreihenfolge (asc, desc)
        - enriched: true/false - Mit berechneten Feldern
    
    Returns:
        200: Liste aller Bücher (JSON)
    """
    # Query-Parameter auslesen
    genre = request.args.get('genre')
    author = request.args.get('author')
    min_rating = request.args.get('min_rating', type=float)
    search = request.args.get('search')
    sort_by = request.args.get('sort', 'title')
    order = request.args.get('order', 'asc')
    enriched = request.args.get('enriched', 'false').lower() == 'true'
    
    # Bücher abrufen
    if search:
        books = dao.search_books(search)
    else:
        books = dao.get_all_books()
    
    # Filter anwenden (funktional mit Closures)
    filters = []
    if genre:
        filters.append(create_genre_filter(genre))
    if min_rating:
        filters.append(create_rating_filter(min_rating))
    if author:
        filters.append(lambda b: b.author.lower() == author.lower())
    
    if filters:
        combined_filter = compose_filters(*filters)
        books = list(filter(combined_filter, books))
    
    # Sortierung (Lambda-Ausdrücke)
    sort_functions = {
        "title": lambda b: b.title.lower(),
        "year": lambda b: b.year,
        "rating": lambda b: b.rating,
        "pages": lambda b: b.pages,
        "price": lambda b: b.price,
        "author": lambda b: b.author.lower(),
    }
    
    sort_func = sort_functions.get(sort_by, sort_functions["title"])
    reverse = order.lower() == 'desc'
    books = sorted(books, key=sort_func, reverse=reverse)
    
    # Map: Zu Dictionary konvertieren
    if enriched:
        # Mit berechneten Feldern (price_per_page, value_score)
        result = list(map(enrich_book_with_calculations, books))
    else:
        result = list(map(lambda b: b.to_dict(), books))
    
    return jsonify(result), 200


@books_api.route('/books/<int:book_id>', methods=['GET'])
def get_book(book_id: int):
    """
    GET /api/books/<id> - Einzelnes Buch abrufen
    
    Args:
        book_id: Die ID des Buches
        
    Returns:
        200: Das Buch (JSON)
        404: Buch nicht gefunden
    """
    book = dao.get_book(book_id)
    
    if book:
        enriched = request.args.get('enriched', 'false').lower() == 'true'
        if enriched:
            return jsonify(enrich_book_with_calculations(book)), 200
        return jsonify(book.to_dict()), 200
    
    return jsonify({'error': 'Book not found', 'book_id': book_id}), 404


@books_api.route('/books', methods=['POST'])
def create_book():
    """
    POST /api/books - Neues Buch erstellen
    
    Request Body (JSON):
        {
            "title": "string",
            "author": "string",
            "year": int,
            "pages": int,
            "genre": "string",
            "rating": float,
            "price": float
        }
    
    Returns:
        201: Das erstellte Buch mit ID
        400: Ungültige Eingabedaten
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Validierung
    required_fields = ['title', 'author', 'year', 'pages', 'genre', 'rating', 'price']
    missing_fields = [f for f in required_fields if f not in data]
    
    if missing_fields:
        return jsonify({
            'error': 'Missing required fields',
            'missing': missing_fields
        }), 400
    
    try:
        # Book-Objekt aus JSON erstellen
        new_book = Book.from_dict(data)
        
        # In Datenbank speichern
        saved_book = dao.add_book(new_book)
        
        return jsonify(saved_book.to_dict()), 201
    
    except (ValueError, KeyError) as e:
        return jsonify({'error': f'Invalid data: {str(e)}'}), 400


@books_api.route('/books/<int:book_id>', methods=['PUT'])
def update_book(book_id: int):
    """
    PUT /api/books/<id> - Buch aktualisieren
    
    Args:
        book_id: Die ID des zu aktualisierenden Buches
        
    Request Body (JSON):
        Wie bei POST, aber alle Felder optional
        
    Returns:
        200: Das aktualisierte Buch
        404: Buch nicht gefunden
        400: Ungültige Eingabedaten
    """
    book = dao.get_book(book_id)
    
    if not book:
        return jsonify({'error': 'Book not found', 'book_id': book_id}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        # Immutable Update: Neue Werte übernehmen, alte behalten
        book.title = data.get('title', book.title)
        book.author = data.get('author', book.author)
        book.year = int(data.get('year', book.year))
        book.pages = int(data.get('pages', book.pages))
        book.genre = data.get('genre', book.genre)
        book.rating = float(data.get('rating', book.rating))
        book.price = float(data.get('price', book.price))
        
        # In Datenbank aktualisieren
        if dao.update_book(book):
            return jsonify(book.to_dict()), 200
        
        return jsonify({'error': 'Update failed'}), 500
    
    except (ValueError, KeyError) as e:
        return jsonify({'error': f'Invalid data: {str(e)}'}), 400


@books_api.route('/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id: int):
    """
    DELETE /api/books/<id> - Buch löschen
    
    Args:
        book_id: Die ID des zu löschenden Buches
        
    Returns:
        200: Erfolgsmeldung
        404: Buch nicht gefunden
    """
    if dao.delete_book(book_id):
        return jsonify({
            'success': True,
            'message': f'Book {book_id} deleted',
            'book_id': book_id
        }), 200
    
    return jsonify({'error': 'Book not found', 'book_id': book_id}), 404


# =============================================================================
# Zusätzliche API-Endpunkte für Statistiken
# =============================================================================

@books_api.route('/statistics', methods=['GET'])
def get_statistics():
    """
    GET /api/statistics - Bibliotheksstatistiken
    
    Returns:
        200: Aggregierte Statistiken (Reduce-basiert)
    """
    stats = dao.get_statistics()
    return jsonify(stats.to_dict()), 200


@books_api.route('/statistics/genres', methods=['GET'])
def get_genre_statistics():
    """
    GET /api/statistics/genres - Statistiken pro Genre
    
    Returns:
        200: Liste von Genre-Statistiken
    """
    genre_stats = dao.get_genre_statistics()
    
    # Map: Konvertiert zu Dictionaries
    result = list(map(lambda gs: gs.to_dict(), genre_stats))
    
    return jsonify(result), 200


@books_api.route('/genres', methods=['GET'])
def get_all_genres():
    """
    GET /api/genres - Alle verfügbaren Genres
    
    Returns:
        200: Liste aller Genres
    """
    genres = dao.get_all_genres()
    return jsonify(genres), 200


@books_api.route('/authors', methods=['GET'])
def get_all_authors():
    """
    GET /api/authors - Alle Autoren mit Buchanzahl
    
    Returns:
        200: Liste aller Autoren mit Statistiken
    """
    books = dao.get_all_books()
    
    # Reduce: Gruppiert nach Autor
    def accumulate_authors(acc: dict, book: Book) -> dict:
        author = book.author
        if author not in acc:
            acc[author] = {"author": author, "book_count": 0, "books": []}
        acc[author]["book_count"] += 1
        acc[author]["books"].append(book.title)
        return acc
    
    authors_grouped = reduce(accumulate_authors, books, {})
    
    # Zu Liste konvertieren und sortieren
    result = sorted(authors_grouped.values(), key=lambda a: a["author"])
    
    return jsonify(result), 200


# =============================================================================
# Fehlerbehandlung für den Blueprint
# =============================================================================

@books_api.errorhandler(404)
def not_found_error(error):
    """Behandelt 404-Fehler innerhalb des Blueprints."""
    return jsonify({'error': 'Resource not found'}), 404


@books_api.errorhandler(400)
def bad_request_error(error):
    """Behandelt 400-Fehler innerhalb des Blueprints."""
    return jsonify({'error': 'Bad request'}), 400


@books_api.errorhandler(500)
def internal_error(error):
    """Behandelt 500-Fehler innerhalb des Blueprints."""
    return jsonify({'error': 'Internal server error'}), 500
