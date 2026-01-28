"""
Books RESTful API Blueprint
===========================
Implementiert eine vollständige REST-API mit allen HTTP-Methoden.

Endpunkte:
    GET    /api/books          - Alle Bücher abrufen
    GET    /api/books/<id>     - Einzelnes Buch abrufen  
    POST   /api/books          - Neues Buch erstellen
    PUT    /api/books/<id>     - Buch aktualisieren
    DELETE /api/books/<id>     - Buch löschen
    GET    /api/statistics     - Bibliotheksstatistiken
    GET    /api/genres         - Alle Genres
    GET    /api/authors        - Alle Autoren
"""

from flask import Blueprint, request, jsonify
from functools import reduce

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Book
from dao import (
    BookDao,
    enrich_book_with_calculations,
    create_genre_filter,
    create_rating_filter,
    create_search_filter,
    compose_filters
)

# Blueprint erstellen
books_api = Blueprint('books_api', __name__)

# DAO-Instanz (wird von aussen initialisiert)
dao: BookDao = None


def init_dao(dao_instance: BookDao):
    """
    Initialisiert die DAO-Referenz für den Blueprint.
    
    Args:
        dao_instance: Eine BookDao-Instanz
    """
    global dao
    dao = dao_instance


# =============================================================================
# CRUD Endpunkte
# =============================================================================

@books_api.route('/books', methods=['GET'])
def get_all_books():
    """
    GET /api/books - Alle Bücher abrufen
    
    Query Parameters (alle optional):
        genre: Filter nach Genre (z.B. "Fantasy")
        author: Filter nach Autor
        min_rating: Mindestbewertung (1.0 - 5.0)
        search: Suchbegriff für Titel/Autor
        sort: Sortierfeld (title, year, rating, pages, price, author)
        order: Sortierreihenfolge (asc, desc)
        enriched: Mit berechneten Feldern (true/false)
    
    Returns:
        200: JSON-Array mit Büchern
        
    Beispiele:
        GET /api/books
        GET /api/books?genre=Fantasy
        GET /api/books?min_rating=4.5&sort=rating&order=desc
        GET /api/books?search=Kafka&enriched=true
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
    
    # Sortierung (Lambda-Ausdrücke für B3)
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
        
    Query Parameters:
        enriched: Mit berechneten Feldern (true/false)
        
    Returns:
        200: Das Buch als JSON
        404: Buch nicht gefunden
    """
    book = dao.get_book(book_id)
    
    if book:
        enriched = request.args.get('enriched', 'false').lower() == 'true'
        if enriched:
            return jsonify(enrich_book_with_calculations(book)), 200
        return jsonify(book.to_dict()), 200
    
    return jsonify({
        'error': 'Book not found',
        'id': book_id
    }), 404


@books_api.route('/books', methods=['POST'])
def create_book():
    """
    POST /api/books - Neues Buch erstellen
    
    Request Body (JSON):
        {
            "title": "string",      (required)
            "author": "string",     (required)
            "year": int,            (required)
            "pages": int,           (required)
            "genre": "string",      (required)
            "rating": float,        (required, 1.0-5.0)
            "price": float          (required)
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
        # Book-Objekt erstellen
        new_book = Book(
            id=None,
            title=data['title'],
            author=data['author'],
            year=int(data['year']),
            pages=int(data['pages']),
            genre=data['genre'],
            rating=float(data['rating']),
            price=float(data['price'])
        )
        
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
        Wie bei POST, aber alle Felder optional.
        Nur übergebene Felder werden aktualisiert.
        
    Returns:
        200: Das aktualisierte Buch
        404: Buch nicht gefunden
        400: Ungültige Eingabedaten
    """
    book = dao.get_book(book_id)
    
    if not book:
        return jsonify({
            'error': 'Book not found',
            'id': book_id
        }), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        # Nur übergebene Felder aktualisieren (partial update)
        if 'title' in data:
            book.title = data['title']
        if 'author' in data:
            book.author = data['author']
        if 'year' in data:
            book.year = int(data['year'])
        if 'pages' in data:
            book.pages = int(data['pages'])
        if 'genre' in data:
            book.genre = data['genre']
        if 'rating' in data:
            book.rating = float(data['rating'])
        if 'price' in data:
            book.price = float(data['price'])
        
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
            'id': book_id
        }), 200
    
    return jsonify({
        'error': 'Book not found',
        'id': book_id
    }), 404


# =============================================================================
# Statistik-Endpunkte
# =============================================================================

@books_api.route('/statistics', methods=['GET'])
def get_statistics():
    """
    GET /api/statistics - Bibliotheksstatistiken
    
    Verwendet Reduce für Aggregation (B4E).
    
    Returns:
        200: Aggregierte Statistiken als JSON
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
    
    # Map: Konvertiert zu Dictionaries für JSON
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
    GET /api/authors - Alle Autoren mit Statistiken
    
    Returns:
        200: Liste aller Autoren mit Buchanzahl
    """
    author_stats = dao.get_author_statistics()
    result = list(map(lambda a: a.to_dict(), author_stats))
    return jsonify(result), 200


# =============================================================================
# Fehlerbehandlung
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
