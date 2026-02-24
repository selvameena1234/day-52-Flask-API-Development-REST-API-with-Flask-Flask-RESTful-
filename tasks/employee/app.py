from flask import Flask, request
from flask_restful import Api, Resource

app = Flask(__name__)
api = Api(app)

employees = {}      # employee_id -> employee details
departments = {}    # dept_name -> list of employee_ids


# ---------------- EMPLOYEE ----------------
class Employee(Resource):

    def get(self, emp_id):
        if emp_id not in employees:
            return {"message": "Employee not found"}, 404
        return employees[emp_id], 200

    def post(self, emp_id):
        if emp_id in employees:
            return {"message": "Employee ID already exists"}, 400

        data = request.get_json()
        required_fields = ["name", "department", "email", "salary", "joining_date"]

        if not data or not all(field in data for field in required_fields):
            return {"message": "Missing fields"}, 400

        employees[emp_id] = data

        dept = data["department"]
        departments.setdefault(dept, []).append(emp_id)

        return employees[emp_id], 201

    def put(self, emp_id):
        if emp_id not in employees:
            return {"message": "Employee not found"}, 404

        data = request.get_json()

        old_dept = employees[emp_id]["department"]
        new_dept = data.get("department", old_dept)

        if old_dept != new_dept:
            departments[old_dept].remove(emp_id)
            departments.setdefault(new_dept, []).append(emp_id)

        employees[emp_id].update(data)
        return employees[emp_id], 200

    def delete(self, emp_id):
        if emp_id not in employees:
            return {"message": "Employee not found"}, 404

        dept = employees[emp_id]["department"]
        departments[dept].remove(emp_id)
        del employees[emp_id]

        return {"message": "Employee deleted successfully"}, 200


# ---------------- EMPLOYEE LIST + FILTER ----------------
class EmployeeList(Resource):
    def get(self):
        args = request.args
        result = employees

        if "name" in args:
            name_filter = args["name"].lower()
            result = {eid: e for eid, e in result.items()
                      if name_filter in e["name"].lower()}

        if "department" in args:
            dept_filter = args["department"]
            result = {eid: e for eid, e in result.items()
                      if e["department"] == dept_filter}

        if "min_salary" in args or "max_salary" in args:
            min_salary = float(args.get("min_salary", 0))
            max_salary = float(args.get("max_salary", float("inf")))
            result = {eid: e for eid, e in result.items()
                      if min_salary <= float(e["salary"]) <= max_salary}

        if "start_date" in args or "end_date" in args:
            start_date = args.get("start_date", "0000-00-00")
            end_date = args.get("end_date", "9999-12-31")
            result = {eid: e for eid, e in result.items()
                      if start_date <= e["joining_date"] <= end_date}

        return result, 200


# ---------------- DEPARTMENT ----------------
class Department(Resource):

    def get(self, dept_name):
        if dept_name not in departments:
            return {"message": "Department not found"}, 404

        return {eid: employees[eid] for eid in departments[dept_name]}, 200

    def post(self, dept_name):
        if dept_name in departments:
            return {"message": "Department already exists"}, 400

        departments[dept_name] = []
        return {"message": f"Department '{dept_name}' created"}, 201

    def delete(self, dept_name):
        if dept_name not in departments:
            return {"message": "Department not found"}, 404

        for eid in departments[dept_name]:
            del employees[eid]

        del departments[dept_name]
        return {"message": f"Department '{dept_name}' and its employees deleted"}, 200


# ---------------- ROUTES ----------------
api.add_resource(Employee, "/employee/<int:emp_id>")
api.add_resource(EmployeeList, "/employees")
api.add_resource(Department, "/department/<string:dept_name>")


if __name__ == "__main__":
    app.run(debug=True)