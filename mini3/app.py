from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ems.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
Employees=[{}]
# ---------------------- MODELS ----------------------
employees = {
    1: {"name": "Alice", "age": 28, "department": "HR", "status": "Active"},
    2: {"name": "Bob", "age": 35, "department": "IT", "status": "Inactive"}
}
class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    salary = db.Column(db.Float, nullable=False)
    joining_date = db.Column(db.Date, nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'))
    department = db.relationship('Department')

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return "API running"


@app.route('/departments', methods=['POST'])
def add_department():
    data = request.json
    dept = Department(name=data['name'])
    db.session.add(dept)
    db.session.commit()
    return jsonify({"message": "Department added"}), 201

# ---------------------- ADD EMPLOYEE ----------------------

@app.route('/employees', methods=['POST'])
def add_employee():
    data = request.json

    employee = Employee(
        name=data['name'],
        email=data['email'],
        salary=data['salary'],
        joining_date=datetime.strptime(data['joining_date'], "%Y-%m-%d"),
        department_id=data['department_id']
    )

    db.session.add(employee)
    db.session.commit()

    return jsonify({"message": "Employee added successfully"}), 201

# ---------------------- GET ALL ----------------------

@app.route('/employees', methods=['GET'])
def get_employees():
    employees = Employee.query.all()

    return jsonify([
        {
            "id": emp.id,
            "name": emp.name,
            "email": emp.email,
            "salary": emp.salary,
            "joining_date": emp.joining_date,
            "department": emp.department.name if emp.department else None
        }
        for emp in employees
    ])

# ----------------------

if __name__ == '__main__':
    app.run(debug=True)