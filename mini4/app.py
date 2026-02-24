from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db = SQLAlchemy(app)
tasks=[{}]
# ---------------------- MODELS ----------------------
tasks = {
    1: {"name": "Alice", "id":1},
    2: {"name": "Bob", "id":2}
}
# ---------------------- MODELS ----------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(500))
    deadline = db.Column(db.Date)
    status = db.Column(db.String(50), default="Pending")
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    user = db.relationship('User')


with app.app_context():
    db.create_all()

# ---------------------- HOME ----------------------

@app.route("/")
def home():
    return "✅ Task API Running"

# =========================================================
#                       USER API
# =========================================================

# CREATE USER
@app.route('/users', methods=['POST'])
def create_user():
    data = request.json

    user = User(name=data['name'])
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User created"}), 201


# GET ALL USERS
@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()

    return jsonify([
        {"id": u.id, "name": u.name}
        for u in users
    ])


# GET USER BY ID
@app.route('/users/<int:id>', methods=['GET'])
def get_user(id):
    user = User.query.get_or_404(id)

    return jsonify({"id": user.id, "name": user.name})


# =========================================================
#                       TASK API
# =========================================================

# CREATE TASK
@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.json

    task = Task(
        title=data['title'],
        description=data.get('description'),
        deadline=datetime.strptime(data['deadline'], "%Y-%m-%d") if data.get('deadline') else None,
        status=data.get('status', 'Pending'),
        user_id=data.get('user_id')
    )

    db.session.add(task)
    db.session.commit()

    return jsonify({"message": "Task created"}), 201


# GET ALL TASKS + FILTER + SORT
@app.route('/tasks', methods=['GET'])
def get_tasks():

    status = request.args.get('status')
    sort = request.args.get('sort')

    query = Task.query

    # FILTER
    if status:
        query = query.filter_by(status=status)

    # SORT
    if sort == "deadline":
        query = query.order_by(Task.deadline)

    tasks = query.all()

    return jsonify([
        {
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "status": t.status,
            "deadline": t.deadline.strftime("%Y-%m-%d") if t.deadline else None,
            "user": t.user.name if t.user else None
        }
        for t in tasks
    ])


# GET TASK BY ID
@app.route('/tasks/<int:id>', methods=['GET'])
def get_task(id):
    task = Task.query.get_or_404(id)

    return jsonify({
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "deadline": task.deadline.strftime("%Y-%m-%d") if task.deadline else None,
        "user": task.user.name if task.user else None
    })


# UPDATE TASK
@app.route('/tasks/<int:id>', methods=['PUT'])
def update_task(id):

    task = Task.query.get_or_404(id)
    data = request.json

    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)
    task.status = data.get('status', task.status)

    if data.get('deadline'):
        task.deadline = datetime.strptime(data['deadline'], "%Y-%m-%d")

    if data.get('user_id'):
        task.user_id = data['user_id']

    db.session.commit()

    return jsonify({"message": "Task updated"})


# DELETE TASK
@app.route('/tasks/<int:id>', methods=['DELETE'])
def delete_task(id):

    task = Task.query.get_or_404(id)

    db.session.delete(task)
    db.session.commit()

    return jsonify({"message": "Task deleted"})


# GET TASKS BY USER
@app.route('/users/<int:id>/tasks', methods=['GET'])
def tasks_by_user(id):

    tasks = Task.query.filter_by(user_id=id).all()

    return jsonify([
        {
            "id": t.id,
            "title": t.title,
            "status": t.status
        }
        for t in tasks
    ])


# ----------------------

if __name__ == '__main__':
    app.run(debug=True)