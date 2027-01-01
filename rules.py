from data import rooms, classes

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
    
    # A class must end after it starts
    if to_minutes(new_class["start"]) >= to_minutes(new_class["end"]):
        return {"error": "The end time must be after the start time."}, 400
    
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