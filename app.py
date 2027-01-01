from flask import Flask, request
from data import rooms, classes
from rules import check_rules

app = Flask(__name__)
    
# Pages
@app.route("/health")
def health():
    return "ok"

@app.route("/rooms")
def list_rooms():
    return rooms

@app.route("/classes")
def list_classes():
    return classes

@app.route("/classes", methods=["POST"])
def add_class():
    new_class = request.json
    new_class["id"] = max((existing_class["id"] for existing_class in classes), default=0) + 1
    problem = check_rules(new_class)
    if problem:
        return problem
    
    # No clash, so save it
    classes.append(new_class)
    return new_class, 201

@app.route("/classes/<int:class_id>", methods=["DELETE"])
def delete_class(class_id):
    for cls in classes:
        if cls["id"] == class_id:
            classes.remove(cls)
            return {"message": f"Deleted {cls['subject']}."}
    return {"error": f"Class {class_id} does not exist."}, 404

@app.route("/classes/<int:class_id>", methods=["PUT"])
def edit_class(class_id):
    for cls in classes:
        if cls["id"] == class_id:
            new_class = {**cls, **request.json, "id": class_id}
            problem = check_rules(new_class)
            if problem:
                return problem
            cls.update(new_class)
            return {"message": f"Updated {new_class['subject']}."}
    return {"error": f"Class {class_id} does not exist."}, 404