from flask import Flask, request

app = Flask(__name__)
    
BREAK_MINUTES = 15

def overlaps(start_a, end_a, start_b, end_b):
    return start_a < end_b and start_b < end_a

def find_room_clash(new_class):
    for existing_class in classes:
        if existing_class["room"] == new_class["room"] and existing_class["day"] == new_class["day"]:
            if overlaps(to_minutes(existing_class["start"]), to_minutes(existing_class["end"]) + BREAK_MINUTES, to_minutes(new_class["start"]), to_minutes(new_class["end"]) + BREAK_MINUTES):
                return existing_class
    return None

def find_lecturer_clash(new_class):
    for existing_class in classes:
        if existing_class["lecturer"] == new_class["lecturer"] and existing_class["day"] == new_class["day"]:
            if overlaps(to_minutes(existing_class["start"]), to_minutes(existing_class["end"]) + BREAK_MINUTES, to_minutes(new_class["start"]), to_minutes(new_class["end"]) + BREAK_MINUTES):
                return existing_class
    return None

def to_minutes(time):
    hours, minutes = time.split(":")
    return int(hours) * 60 + int(minutes)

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
    lecturer_clash = find_lecturer_clash(new_class)
    if lecturer_clash:
        return {"error": f"Lecturer {lecturer_clash['lecturer']} is teaching {lecturer_clash['subject']} ({lecturer_clash['room']}) from {lecturer_clash['start']} to {lecturer_clash['end']}."}, 409
    room_clash = find_room_clash(new_class)
    if room_clash:
        return {"error": f"Room {room_clash['room']} is taken by {room_clash['subject']} ({room_clash['lecturer']}) from {room_clash['start']} to {room_clash['end']}."}, 409
    classes.append(new_class)
    return new_class, 201

@app.route("/health")
def health():
    return "ok"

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