from flask import Flask, jsonify, request
from flask_cors import CORS

import db

app = Flask(__name__)
CORS(app)

# Instructions:
# - Use the functions in backend/db.py in your implementation.
# - You are free to use additional data structures in your solution
# - You must define and tell your tutor one edge case you have devised and how you have addressed this


def _get_request_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    return data


def _normalize_required_text(data, field):
    value = data.get(field)
    if not isinstance(value, str):
        raise ValueError(f"invalid {field}")
    normalized = value.strip()
    if normalized == "":
        raise ValueError(f"invalid {field}")
    return normalized


def _normalize_optional_text(data, field):
    value = data.get(field)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"invalid {field}")
    value = value.strip()
    return value if value != "" else None


def _parse_mark(student_data):
    if "mark" not in student_data:
        return True, None

    mark = student_data.get("mark")
    if mark is None:
        return True, None
    if isinstance(mark, str) and mark.strip() == "":
        return True, None
    if isinstance(mark, bool) or not isinstance(mark, int):
        return False, None
    if mark < 0 or mark > 100:
        return False, None
    return True, mark


@app.route("/students")
def get_students():
    """
    Route to fetch all students from the database
    return: Array of student objects
    """
    return jsonify(db.get_all_students())


@app.route("/students", methods=["POST"])
def create_student():
    """
    Route to create a new student
    param name: The name of the student (from request body)
    param course: The course the student is enrolled in (from request body)
    param mark: The mark the student received (from request body)
    return: The created student if successful
    """

    student_data = _get_request_body()
    if student_data is None:
        return "", 404

    try:
        name = _normalize_required_text(student_data, "name")
        course = _normalize_required_text(student_data, "course")
    except ValueError:
        return "", 404

    valid_mark, mark = _parse_mark(student_data)
    if not valid_mark:
        return "", 404

    student = db.insert_student(name=name, course=course, mark=mark)
    return jsonify(student), 200


@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    """
    Route to update student details by id
    param name: The name of the student (from request body)
    param course: The course the student is enrolled in (from request body)
    param mark: The mark the student received (from request body)
    return: The updated student if successful
    """
    student_data = _get_request_body()
    if student_data is None:
        return "", 404

    try:
        name = _normalize_optional_text(student_data, "name")
        course = _normalize_optional_text(student_data, "course")
    except ValueError:
        return "", 404

    valid_mark, mark = _parse_mark(student_data)
    if not valid_mark:
        return "", 404

    student = db.update_student(student_id=student_id, name=name, course=course, mark=mark)

    if student is None:
        return "", 404
    else:
        return jsonify(student), 200


@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    """
    Route to delete student by id
    return: The deleted student
    """
    student = db.delete_student(student_id=student_id)

    if student is None:
        return "", 404
    else:
        return jsonify(student), 200


@app.route("/stats")
def get_stats():
    """
    Route to show the stats of all student marks
    return: An object with the stats (count, average, min, max)
    """

    all_students = db.get_all_students()
    student_marks = [
        student["mark"]
        for student in all_students
        if isinstance(student.get("mark"), int) and not isinstance(student.get("mark"), bool)
    ]

    if not student_marks:
        return {"count": 0, "average": None, "min": None, "max": None}, 200

    count = len(student_marks)
    average = round(sum(student_marks) / count, 2)
    return {
        "count": count,
        "average": average,
        "min": min(student_marks),
        "max": max(student_marks),
    }, 200


@app.route("/")
def health():
    """Health check."""
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
