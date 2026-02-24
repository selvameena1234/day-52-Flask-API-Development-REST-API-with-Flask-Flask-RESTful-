from flask import Flask
from flask_restful import Api

app = Flask(__name__)
api = Api(app)
@app.route('/')
def home():
    return {"message": "Employee Management API is running"}
employees = {
    1: {"name": "Alice", "age": 28, "department": "HR", "status": "Active"},
    2: {"name": "Bob", "age": 35, "department": "IT", "status": "Inactive"}
}
from flask_restful import Resource, reqparse
from flask import request

class Employee(Resource):
    def get(self, emp_id):
        if emp_id not in employees:
            return {"message": "Employee not found"}, 404
        return employees[emp_id], 200

    def post(self, emp_id):
        if emp_id in employees:
            return {"message": "Employee ID already exists"}, 400
        data = request.get_json()
        if not data or "name" not in data or "age" not in data or "department" not in data or "status" not in data:
            return {"message": "Invalid input"}, 400
        employees[emp_id] = data
        return employees[emp_id], 201

    def put(self, emp_id):
        if emp_id not in employees:
            return {"message": "Employee not found"}, 404
        data = request.get_json()
        employees[emp_id].update(data)
        return employees[emp_id], 200

    def delete(self, emp_id):
        if emp_id not in employees:
            return {"message": "Employee not found"}, 404
        del employees[emp_id]
        return {"message": "Employee deleted successfully"}, 200
    
if __name__ == '__main__':    app.run(debug=True)