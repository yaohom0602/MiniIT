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

