from rules import to_minutes, overlaps, check_rules

def test_time_becomes_minutes():
    assert to_minutes("11:00") == 660

def test_classes_that_overlap():
    assert overlaps(540, 660, 600, 720) == True

def test_classes_that_do_not_overlap():
    assert overlaps(540, 660, 780, 840) == False
    
def make_class(**changes):
    good_class = {
        "id": 99, "subject": "Data Mining", "lecturer": "Dr Aisha",
        "room": "B-04-01", "room_type": "classroom", "group": "BM-02",
        "size": 25, "day": "Tuesday", "start": "14:00", "end": "16:00",
    }
    return {**good_class, **changes}

def test_good_class_is_accepted():
    assert check_rules(make_class()) is None

def test_class_too_big_for_room():
    error, code = check_rules(make_class(size=35))
    assert code == 400
    assert "30 seats" in error["error"]
    
def test_wrong_room_type():
    error, code = check_rules(make_class(room_type="lab"))
    assert code == 400
    assert "classroom" in error["error"]
    
def test_room_clash():
    error, code = check_rules(make_class(day="Monday", start="10:00", end="12:00"))
    assert code == 409
    assert "Room B-04-01" in error["error"]

def test_five_minute_break_is_rejected():
    error, code = check_rules(make_class(day="Monday", start="13:20", end="15:00"))
    assert code == 409

def test_fifteen_minute_break_is_accepted():
    assert check_rules(make_class(day="Monday", start="13:30", end="15:00")) is None

def test_lecturer_clash():
    error, code = check_rules(make_class(lecturer="Dr Tan", room="B-04-02", day="Monday", start="10:00", end="12:00"))
    assert code == 409
    assert "Dr Tan is already teaching" in error["error"]

def test_group_clash():
    error, code = check_rules(make_class(group="SE-01", room="B-04-02", day="Monday", start="10:00", end="12:00"))
    assert code == 409
    assert "Group SE-01 already has DevOps" in error["error"]