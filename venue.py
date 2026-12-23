import re

# Venue code layout, for example CQAR3001
#   C    campus   (only Cyberjaya is supported)
#   Q    building (see special_location)
#   A    wing
#   R    type     (room or theatre)
#   3    floor
#   001  room number

WINGS = {"M": "Main", "A": "Wing A", "B": "Wing B", "C": "Wing C"}
TYPES = {"R": "Room", "X": "Theatre"}
FLOORS = {
    "0": "Ground floor",
    "1": "First floor",
    "2": "Second floor",
    "3": "Third floor",
}

# 4 letters followed by 4 digits CQAR3001
CODE_SHAPE = re.compile(r"[A-Z]{4}[0-9]{4}")


def special_location(letter):
    """ Buildings that have rooms inside. """
    buildings = {
        "J": ("FCM",),
        "L": ("FOE", "FAIE"),
        "N": ("CLC",),
        "Q": ("FCI",),
        "R": ("FOM",),
    }
    return buildings.get(letter)


def find_building(name, saved_locations):
    for loc in saved_locations:
        if loc["name"].strip().lower() == name.lower():
            return loc
    return None

def find_building(name, saved_locations):
    for loc in saved_locations:
        if loc["name"].strip().lower() == name.lower():
            return loc
    return None


def decode_venue_code(text, saved_locations):
    code = re.sub(r"\s+", "", text).upper()

    if not CODE_SHAPE.fullmatch(code):
        return None

    campus, building_letter, wing_letter, type_letter = code[0:4]
    floor_digit = code[4]
    room = code[5:]

    # This project only covers Cyberjaya
    if campus != "C":
        return {"error": "Only Cyberjaya venue codes are supported (they start with C)."}

    name = special_location(building_letter)
    if name is None:
        return {"error": f"'{building_letter}' is not a known building letter."}

    if wing_letter not in WINGS:
        return {"error": f"'{wing_letter}' is not a known wing."}

    if type_letter not in TYPES:
        return {"error": f"'{type_letter}' is not a known venue type (use R or X)."}

    if room == "000":
        return {"error": "The room number cannot be 000."}

    building = find_building(name, saved_locations)
    if building is None:
        return {"error": f"Building {name[0]} is not on the map yet."}

    building_name = building["name"].strip().upper()
    wing = WINGS[wing_letter]
    floor = FLOORS.get(floor_digit, f"Floor {floor_digit}")
    venue_type = TYPES[type_letter]

    return {
        "ok": True,
        "code": code,
        "building_id": building["id"],
        "building": building_name,
        "wing": wing,
        "type": venue_type,
        "floor": floor,
        "room": room,
        "summary": f"{building_name} · {wing} · {floor} · {venue_type} {room}",
    }