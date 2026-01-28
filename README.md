# 📚 Buchverwaltungs-System (M323)

Flask-Applikation mit **funktionaler Programmierung**, **DAO-Pattern** und **RESTful API**.

## 🚀 Start

```bash
cd book_manager
pip install -r requirements.txt
python app.py
# Browser: http://localhost:5000
```

## 📁 Projektstruktur

```
book_manager/
├── app.py                 # Hauptanwendung
├── models/                # Datenmodelle
│   ├── __init__.py
│   ├── book.py           # Book @dataclass
│   └── statistics.py     # Statistik-Models
├── dao/                   # Data Access Objects
│   ├── __init__.py
│   ├── book_dao.py       # CRUD + funktionale Methoden
│   └── functional_helpers.py  # Pure Functions, Closures
├── api/                   # RESTful API
│   ├── __init__.py
│   └── books_api.py      # Blueprint mit Endpunkten
├── templates/             # HTML-Templates
└── requirements.txt
```

## 🌐 API-Endpunkte

| Methode | Endpunkt | Beschreibung |
|---------|----------|--------------|
| GET | /api/books | Alle Bücher |
| GET | /api/books/{id} | Einzelnes Buch |
| POST | /api/books | Neues Buch |
| PUT | /api/books/{id} | Buch aktualisieren |
| DELETE | /api/books/{id} | Buch löschen |
| GET | /api/statistics | Statistiken |

## 🎯 Kompetenz-Mapping

| Kompetenz | Datei | Beschreibung |
|-----------|-------|--------------|
| A1G | dao/functional_helpers.py | Pure Functions |
| A1F | models/book.py | @dataclass, Immutability |
| A1E | templates/compare.html | Paradigmen-Vergleich |
| B2E | dao/functional_helpers.py | Closures |
| B3E | dao/book_dao.py | Lambda-Sortierung |
| B4E | dao/book_dao.py | Reduce für Aggregation |
| C1 | app.py | Refactoring-Beispiel |

## 🧪 API testen

```bash
# Alle Bücher
curl http://localhost:5000/api/books

# Fantasy-Bücher
curl "http://localhost:5000/api/books?genre=Fantasy"

# Neues Buch
curl -X POST http://localhost:5000/api/books \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","author":"A","year":2024,"pages":100,"genre":"G","rating":4.0,"price":9.99}'
```
