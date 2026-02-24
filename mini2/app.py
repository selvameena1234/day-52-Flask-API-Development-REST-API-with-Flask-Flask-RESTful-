from flask import Flask, request
from flask_restful import Api, Resource

app = Flask(__name__)
api = Api(app)

students = {
    101: {"name": "John Doe", "age": 20, "grade": "A", "courses": ["Math", "Physics"]},
    102: {"name": "Jane Smith", "age": 22, "grade": "B", "courses": ["Chemistry", "Biology"]}
}

class Student(Resource):
    def get(self, student_id):
        if student_id in students:
            return students[student_id], 200
        return {"message": "Student not found"}, 404

    def post(self, student_id):
        if student_id in students:
            return {"message": "Student ID already exists"}, 400
        data = request.get_json()
        students[student_id] = {
            "name": data.get("name"),
            "age": data.get("age"),
            "grade": data.get("grade"),
            "courses": data.get("courses")
        }
        return students[student_id], 201

    def put(self, student_id):
        if student_id not in students:
            return {"message": "Student not found"}, 404
        data = request.get_json()
        students[student_id].update(data)
        return students[student_id], 200

    def delete(self, student_id):
        if student_id not in students:
            return {"message": "Student not found"}, 404
        del students[student_id]
        return {"message": "Student deleted"}, 200

class StudentsList(Resource):
    def get(self):
        return students, 200

@app.route("/")
def home():
    return {"message": "Student Management API is running"}, 200

api.add_resource(Student, "/students/<int:student_id>")
api.add_resource(StudentsList, "/students")

if __name__ == "__main__":
    app.run(debug=True)