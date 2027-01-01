from flask import Flask, request

app = Flask(__name__)

BREAK_MINUTES = 15
OPENING_TIME = "08:00"
CLOSING_TIME = "18:00"

# Clash rules
def to_minutes(time):
    hours, minutes = time.split(":")
    return int(hours) * 60 + int(minutes)

def overlaps(start_a, end_a, start_b, end_b):
    return start_a < end_b and start_b < end_a

def find_clash(new_class, field):
    new_start = to_minutes(new_class["start"])
    new_end = to_minutes(new_class["end"]) + BREAK_MINUTES

    for existing_class in classes:
        if existing_class["id"] == new_class["id"]:
            continue        
        same_day = existing_class["day"] == new_class["day"]
        same_field = existing_class[field] == new_class[field]
        start = to_minutes(existing_class["start"])
        end = to_minutes(existing_class["end"]) + BREAK_MINUTES

        if same_day and same_field and overlaps(start, end, new_start, new_end):
            return existing_class
    return None

def find_room(name):
    for room in rooms:
        if room["name"] == name:
            return room
    return None

def check_rules(new_class):
    # Check if the room exists
    room = find_room(new_class["room"])
    if room is None:
        return {"error": f"Room {new_class['room']} does not exist."}, 400
    
    # Rule 1: a lecturer can't teach two classes at once
    clash = find_clash(new_class, "lecturer")
    if clash:
        return {"error": f"{clash['lecturer']} is already teaching {clash['subject']} from {clash['start']} to {clash['end']}. A {BREAK_MINUTES} minute break is needed."}, 409
    
    # Rule 2: a room can't have two classes at once
    clash = find_clash(new_class, "room")
    if clash:
        return {"error": f"Room {clash['room']} is taken by {clash['subject']} ({clash['lecturer']}) from {clash['start']} to {clash['end']}. A {BREAK_MINUTES} minute break is needed."}, 409
    
    # Rule 3: a student group can't have two classes at once
    clash = find_clash(new_class, "group")
    if clash:
        return {"error": f"Group {clash['group']} already has {clash['subject']} from {clash['start']} to {clash['end']}. A {BREAK_MINUTES} minute break is needed."}, 409
            
    # Rule 4: Check if the group fits in the room
    if new_class["size"] > room["capacity"]:
        return {"error": f"Group {new_class['group']} has {new_class['size']} people, but room {new_class['room']} only has {room['capacity']} seats."}, 400
    
    # Rule 5: the room must be the right type
    if new_class["room_type"] != room["type"]:
        return {"error": f"Room {room['name']} is a {room['type']}, but this class needs a {new_class['room_type']}."}, 400
        
    # Rule 6: classes must be within opening hours
    if new_class["start"] < OPENING_TIME or new_class["end"] > CLOSING_TIME:
        return {"error": f"Classes must be between {OPENING_TIME} and {CLOSING_TIME}."}, 400
    
    return None
    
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

rooms = [
    {"name": "B-04-01", "capacity": 30, "type": "classroom"},
    {"name": "B-04-02", "capacity": 40, "type": "classroom"},
    {"name": "L-03-01", "capacity": 30, "type": "lab"},
    {"name": "L-03-02", "capacity": 35, "type": "lab"},
    {"name": "A-01-01", "capacity": 120, "type": "auditorium"},
]

classes = [
    {"id": 1, "subject": "DevOps", "lecturer": "Dr Tan", "room": "B-04-01", "room_type": "classroom", "group": "SE-01", "size": 28, "day": "Monday", "start": "09:00", "end": "11:00"},
    {"id": 2, "subject": "Database Systems", "lecturer": "Ms Lee", "room": "B-04-01", "room_type": "classroom", "group": "IT-01", "size": 25, "day": "Monday", "start": "11:15", "end": "13:15"},
    {"id": 3, "subject": "Web Development", "lecturer": "Mr Kumar", "room": "L-03-01", "room_type": "lab", "group": "SE-01", "size": 28, "day": "Monday", "start": "11:30", "end": "13:30"},
    {"id": 4, "subject": "Networking", "lecturer": "Mr Kumar", "room": "L-03-02", "room_type": "lab", "group": "CS-01", "size": 35, "day": "Tuesday", "start": "08:00", "end": "10:00"},
    {"id": 5, "subject": "Software Testing", "lecturer": "Dr Aisha", "room": "B-04-02", "room_type": "classroom", "group": "CS-01", "size": 35, "day": "Tuesday", "start": "10:30", "end": "12:30"},
    {"id": 6, "subject": "Business Statistics", "lecturer": "Dr Aisha", "room": "A-01-01", "room_type": "auditorium", "group": "BM-01", "size": 90, "day": "Wednesday", "start": "09:00", "end": "11:00"},
    {"id": 7, "subject": "Cloud Computing", "lecturer": "Dr Tan", "room": "L-03-01", "room_type": "lab", "group": "IT-01", "size": 25, "day": "Wednesday", "start": "14:00", "end": "16:00"},
    {"id": 8, "subject": "Project Management", "lecturer": "Ms Lee", "room": "B-04-02", "room_type": "classroom", "group": "SE-01", "size": 28, "day": "Thursday", "start": "10:00", "end": "12:00"},
    {"id": 9, "subject": "Mobile Apps", "lecturer": "Mr Kumar", "room": "L-03-02", "room_type": "lab", "group": "SE-01", "size": 28, "day": "Thursday", "start": "13:00", "end": "15:00"},
    {"id": 10, "subject": "Information Security", "lecturer": "Dr Tan", "room": "B-04-01", "room_type": "classroom", "group": "IT-01", "size": 25, "day": "Friday", "start": "16:00", "end": "18:00"},
]