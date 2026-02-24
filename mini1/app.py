# app.py
from flask import Flask, request
from flask_restful import Api, Resource

# Initialize Flask app and API
app = Flask(__name__)
api = Api(app)

# In-memory data structure for books
books = {
    1: {"title": "The Alchemist", "author": "Paulo Coelho", "price": 10.99, "available": True},
    2: {"title": "Atomic Habits", "author": "James Clear", "price": 15.50, "available": True}
}

# Book Resource
class Book(Resource):
    def get(self, book_id):
        """Retrieve book details by ID"""
        if book_id in books:
            return books[book_id], 200
        return {"message": "Book not found"}, 404

    def post(self, book_id):
        """Add a new book"""
        if book_id in books:
            return {"message": "Book ID already exists"}, 400
        data = request.get_json()
        books[book_id] = {
            "title": data["title"],
            "author": data["author"],
            "price": data["price"],
            "available": data["available"]
        }
        return books[book_id], 201

    def put(self, book_id):
        """Update book details"""
        if book_id not in books:
            return {"message": "Book not found"}, 404
        data = request.get_json()
        books[book_id].update(data)
        return books[book_id], 200

    def delete(self, book_id):
        """Delete a book"""
        if book_id not in books:
            return {"message": "Book not found"}, 404
        del books[book_id]
        return {"message": "Book deleted"}, 200

# Connect the resource to API endpoint
api.add_resource(Book, "/books/<int:book_id>")
# Add this in your app.py, above api.add_resource calls
class BooksList(Resource):
    def get(self):
        """Return all books"""
        return books, 200

# Add the route for listing all books
api.add_resource(BooksList, "/books")

# Run the app
if __name__ == "__main__":
    app.run(debug=True)