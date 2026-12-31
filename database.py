import sqlite3
import json
import math
import heapq


# Connect to the database
def get_connection():
    conn = sqlite3.connect("mmu_navigator.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Predefined marker positions
# Format: (marker_id, latitude, longitude)

PREDEFINED_MARKERS = [
    (1, 2.929082259531549, 101.64139037783555),
    (2, 2.9284072257119123, 101.6415808146708),
    (3, 2.9263927319085226, 101.64137052764329),
    (4, 2.9263311560088963, 101.64238336331564),
    (5, 2.927849170310881, 101.6430312161868),
    (6, 2.929258799037599, 101.64097607104763),
    (7, 2.9276419926947983, 101.64175186819351),
    (8, 2.9272448996150593, 101.64184818942755),
    (9, 2.9271127047548267, 101.64177762506522),
    (10, 2.9253805164439255, 101.64246241529088),
    (11, 2.9298548509675992, 101.64209713689212),
    (12, 2.9292978108637935, 101.64202699522222),
    (13, 2.928766644756653, 101.64287848509336),
    (14, 2.9276456059047096, 101.64230851565993),
    (15, 2.9275920317377158, 101.64175329841248),
    (16, 2.9285155160772116, 101.6434645477558),
    (17, 2.9278940560727995, 101.64380518829802),
    (18, 2.9280735294699625, 101.64495853817115),
    (19, 2.927300876613967, 101.6450467120974),
    (20, 2.9272352482430217, 101.64310345165377),
    (21, 2.9255556962819576, 101.64202118034102),
    (22, 2.929519444965187, 101.64075337441228),
    (23, 2.930123081038802, 101.64272970133177),
    (24, 2.9282738470139233, 101.64084456951356),
    (25, 2.9274488050231287, 101.64111279041065),
    (26, 2.9266097960764856, 101.64296408909587),
    (27, 2.9321560916063962, 101.64104022963424),
    (28, 2.9315560632211737, 101.64011218533345),
    (29, 2.9308035642026433, 101.64361093358868),
    (30, 2.9295392167732537, 101.64453361347154),
    (31, 2.9304304421680185, 101.64132456030475),
    (32, 2.9256090477325176, 101.64109617178903),
    (33, 2.928830491492706, 101.64296315505409),
    (34, 2.928037594402396, 101.6431046415805),
    (35, 2.927711974603724, 101.64316188720206),
    (36, 2.927112685541732, 101.64328237187048),
    (37, 2.925538970735057, 101.64200788887958),
    (38, 2.9254478944805813, 101.6418355569538),
    (39, 2.9254967810004415, 101.64215071650679),
    (40, 2.925427134450957, 101.64216680976057),
    (41, 2.928167175115056, 101.64305332846051),
    (42, 2.9280848048725185, 101.64301778919177),
    (43, 2.9280379274960233, 101.6430198008485),
    (44, 2.9279635933634744, 101.64299029655064),
    (45, 2.9279220733970477, 101.64299767262528),
    (46, 2.9279140372732173, 101.64311568981951),
    (47, 2.927845060549554, 101.64314787632735),
    (48, 2.927808228317446, 101.64311770147653),
    (49, 2.9277425999736, 101.64303254134198),
    (50, 2.927018340915729, 101.64400692581805),
    (51, 2.9268924415480573, 101.6446721136466),
    (52, 2.926447775588302, 101.64467881916529),
    (53, 2.9263781290979125, 101.64543251988356),
    (54, 2.9257580072615914, 101.64397742152222),
    (55, 2.925741934985077, 101.64525951740598),
    (56, 2.925715147857027, 101.64540838000336),
    (57, 2.9252142284366762, 101.64393987059424),
    (58, 2.9251579754405688, 101.64483841059646),
    (59, 2.9247534895131273, 101.64544727203885),
    (60, 2.9243911170856762, 101.6457042994394),
    (61, 2.9244407494719056, 101.64471301732081),
    (62, 2.9243657454247223, 101.64505634006794),
    (63, 2.924406595843932, 101.64438377617076),
    (64, 2.9237561941828636, 101.64424794086646),
    (65, 2.923511091503374, 101.6439998365375),
    (66, 2.924892200821789, 101.64298413955338),
    (67, 2.9244903935210003, 101.64300559722756),
    (68, 2.925291329259279, 101.64050980174504),
    (69, 2.924697750758057, 101.64126700262203),
    (70, 2.9244566663580702, 101.64136222104017),
    (71, 2.923742714702121, 101.64123635615675),
    (72, 2.923040501312509, 101.64547326779395),
    (73, 2.928237305449349, 101.63962794306235),
    (74, 2.927507147023607, 101.63972370581607),
    (75, 2.927539291525798, 101.6400522764139),
    (76, 2.9268872016649676, 101.63988390603964),
    (77, 2.927013101033975, 101.63931125443644),
    (78, 2.9269852608673474, 101.63869912016995),
    (79, 2.9251574576792296, 101.64578488638472),
    (80, 2.925474885263352, 101.64535305074187),
    (81, 2.925993080325854, 101.64376835989363),
    (82, 2.9265100716559758, 101.64404730962565),
    (83, 2.928437057229017, 101.63918849858071),
    (84, 2.9277138062863863, 101.639239460551)
]


# Create database tables
def create_table():
    conn = get_connection()

    # Table for predefined map markers
    conn.execute("""
        CREATE TABLE IF NOT EXISTS marker_positions (
            id INTEGER PRIMARY KEY,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL
        )
    """)

    #Category
    conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE,
            svglink TEXT DEFAULT ''
        )
    """)

    #Location
    conn.execute("""
        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_code TEXT NOT NULL UNIQUE,
            category_id INTEGER,
            description TEXT DEFAULT '',
            FOREIGN KEY (category_id) REFERENCES categories(id)
                ON DELETE SET NULL
        )
    """)

    # Check whether marker_id already exists
    columns = conn.execute("PRAGMA table_info(locations)").fetchall()
    column_names = [column["name"] for column in columns]

    # Add marker_id to an existing locations table
    if "marker_id" not in column_names:
        conn.execute("""
            ALTER TABLE locations
            ADD COLUMN marker_id INTEGER
        """)

    # Prevent two locations from using the same marker
    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_location_marker
        ON locations(marker_id)
        WHERE marker_id IS NOT NULL
    """)

    # Insert the predefined markers
    conn.executemany("""
        INSERT OR IGNORE INTO marker_positions
        (id, latitude, longitude)
        VALUES (?, ?, ?)
    """, PREDEFINED_MARKERS)

    #Feedback
    conn.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback_type TEXT NOT NULL,
            location_id INTEGER,
            message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (location_id) REFERENCES locations(id)
                ON DELETE SET NULL
        )
    """)

    # Walking paths drawn by the project owner
    conn.execute("""
        CREATE TABLE IF NOT EXISTS walking_paths (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path_name TEXT NOT NULL,
            coordinates TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    #Ai chatbot
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            cleared INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Search history
    conn.execute("""
        CREATE TABLE IF NOT EXISTS search_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_query TEXT NOT NULL,
            result_count INTEGER NOT NULL,
            searched_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


# Save a walking path
def add_walking_path(path_name, coordinates):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO walking_paths (path_name, coordinates) VALUES (?, ?)",
            (path_name, json.dumps(coordinates))
        )
        conn.commit()
        return True
    except sqlite3.Error as error:
        print("Error saving walking path:", error)
        return False
    finally:
        conn.close()


# View all saved walking paths
def view_walking_paths():
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT id, path_name, coordinates FROM walking_paths ORDER BY id"
        ).fetchall()
        paths = []
        for row in rows:
            item = dict(row)
            item["coordinates"] = json.loads(item["coordinates"])
            paths.append(item)
        return paths
    finally:
        conn.close()


# Delete a walking path
def delete_walking_path(path_id):
    conn = get_connection()
    try:
        cursor = conn.execute(
            "DELETE FROM walking_paths WHERE id = ?", (path_id,)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


# Add a new location
def add_location(room_code, category_id, description, marker_id):
    conn = get_connection()

    try:
        # Check whether the selected marker exists
        marker = conn.execute("""
            SELECT id
            FROM marker_positions
            WHERE id = ?
        """, (marker_id,)).fetchone()

        if marker is None:
            return False

        # Save the location
        conn.execute("""
            INSERT INTO locations
            (room_code, category_id, description, marker_id)
            VALUES (?, ?, ?, ?)
        """, (room_code, category_id, description, marker_id))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# View all saved locations
def view_locations():
    conn = get_connection()

    locations = conn.execute("""
        SELECT locations.*, categories.category_name
        FROM locations
        LEFT JOIN categories ON locations.category_id = categories.id
        ORDER BY room_code
    """).fetchall()

    conn.close()
    return locations


# View available markers
def view_available_markers():
    conn = get_connection()

    markers = conn.execute("""
        SELECT marker_positions.id,
               marker_positions.latitude,
               marker_positions.longitude
        FROM marker_positions
        LEFT JOIN locations
        ON marker_positions.id = locations.marker_id
        WHERE locations.id IS NULL
        ORDER BY marker_positions.id
    """).fetchall()

    conn.close()
    return [dict(marker) for marker in markers]


# View saved locations with their coordinates
def view_saved_locations():
    conn = get_connection()

    locations = conn.execute("""
        SELECT locations.id,
               locations.room_code AS name,
               locations.category_id,
               COALESCE(categories.category_name, 'Uncategorized') AS category,
               locations.description,
               locations.marker_id,
               marker_positions.latitude,
               marker_positions.longitude
        FROM locations
        INNER JOIN marker_positions
        ON locations.marker_id = marker_positions.id
        LEFT JOIN categories
        ON locations.category_id = categories.id
        ORDER BY locations.room_code
    """).fetchall()

    conn.close()
    return [dict(location) for location in locations]


# Delete a location
def delete_location(location_id):
    conn = get_connection()

    cursor = conn.execute("""
        DELETE FROM locations
        WHERE id = ?
    """, (location_id,))

    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()

    return deleted


def update_location(location_id, room_code, category_id, description):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE locations
            SET room_code = ?,
                category_id = ?,
                description = ?
            WHERE id = ?
        """, (room_code, category_id, description, location_id))

        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# Category CRUD

def add_category(category_name, svglink):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO CATEGORIES (category_name, svglink)
            VALUES (?, ?)
        """, (category_name, svglink))

        conn.commit()
        return True
    except sqlite3.IntegrityError:
        print("Category already exists")
        return False
    finally:
        conn.close()


def view_categories():
    conn = get_connection()

    categories = conn.execute("""
        SELECT * FROM CATEGORIES
        ORDER BY category_name
    """).fetchall()

    conn.close()
    return categories


def update_category(category_id, category_name, svglink):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE categories
            SET category_name = ?,
                svglink = ?
            WHERE id = ?
        """, (category_name.strip(), svglink.strip(), category_id))

        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        print("Category name already exists")
        return False

    finally:
        conn.close()


def delete_category(category_id):
    conn = get_connection()

    cursor = conn.execute("""
        DELETE FROM categories
        WHERE id = ?
    """, (category_id,))

    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()

    return deleted


def view_categories_with_locations():
    conn = get_connection()

    categories = conn.execute(
        "SELECT * FROM categories ORDER BY category_name"
    ).fetchall()

    result = []
    for category in categories:
        locations = conn.execute("""
            SELECT * FROM locations
            WHERE category_id = ?
            ORDER BY room_code
        """, (category["id"],)).fetchall()

        result.append({
            "id": category["id"],
            "category_name": category["category_name"],
            "svglink": category["svglink"],
            "locations": locations,
        })

    conn.close()
    return result


def search_locations(query):
    conn = get_connection()

    cleaned = (
        query.replace(" ", "")
        .replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )

    contains = f"%{cleaned}%"
    starts_with = f"{cleaned}%"

    results = conn.execute("""
        SELECT locations.id,
               locations.room_code AS name,
               locations.description,
               COALESCE(categories.category_name, 'Uncategorized') AS category
        FROM locations
        LEFT JOIN categories
        ON locations.category_id = categories.id
        WHERE locations.marker_id IS NOT NULL
        AND (
            REPLACE(locations.room_code, ' ', '') LIKE ? ESCAPE '\\'
            OR categories.category_name LIKE ? ESCAPE '\\'
            OR locations.description LIKE ? ESCAPE '\\'
        )
        ORDER BY
            CASE WHEN REPLACE(locations.room_code, ' ', '') LIKE ? ESCAPE '\\'
                THEN 0 ELSE 1 END,
            locations.room_code
    """, (contains, contains, contains, starts_with)).fetchall()

    conn.close()
    return [dict(row) for row in results]


FEEDBACK_TYPES = [
    "Wrong location info",
    "Website bug / problem",
    "Suggestion",
    "Other"
]

def log_search(search_query, result_count):
    conn = get_connection()

    conn.execute("""
        INSERT INTO search_logs (search_query, result_count)
        VALUES (?, ?)
    """, (search_query.strip(), result_count))

    conn.commit()
    conn.close()


def get_top_searches():
    conn = get_connection()

    results = conn.execute("""
        SELECT
            MIN(TRIM(search_query)) AS search_query,
            COUNT(*) AS search_count
        FROM search_logs
        WHERE result_count > 0
        GROUP BY LOWER(TRIM(search_query))
        ORDER BY search_count DESC
        LIMIT 5
    """).fetchall()

    conn.close()

    searches = [dict(row) for row in results]

    if searches:
        highest = searches[0]["search_count"]

        for item in searches:
            item["percentage"] = round(
                item["search_count"] / highest * 100, 1
            )

    return searches


def get_failed_searches():
    conn = get_connection()

    results = conn.execute("""
        SELECT
            MIN(TRIM(search_query)) AS search_query,
            COUNT(*) AS search_count,
            MAX(searched_at) AS last_searched
        FROM search_logs
        WHERE result_count = 0
        GROUP BY LOWER(TRIM(search_query))
        ORDER BY search_count DESC
        LIMIT 10
    """).fetchall()

    conn.close()

    searches = [dict(row) for row in results]

    if searches:
        highest = searches[0]["search_count"]

        for item in searches:
            item["percentage"] = round(
                item["search_count"] / highest * 100, 1
            )

    return searches

def add_feedback(feedback_type, location_id, message):
    conn = get_connection()

    if location_id is not None:
        # Check if the location exists in the database
        found = conn.execute(
            "SELECT id FROM locations WHERE id = ?", (location_id,)
        ).fetchone()

        if found is None:
            location_id = None

    conn.execute("""
        INSERT INTO feedback (feedback_type, location_id, message)
        VALUES (?, ?, ?)
    """, (feedback_type, location_id, message))

    conn.commit()
    conn.close()


def view_feedback(status="all"):
    conn = get_connection()

    query = """
        SELECT feedback.*, locations.room_code AS location_name
        FROM feedback
        LEFT JOIN locations ON feedback.location_id = locations.id
    """

    params = ()

    if status in ("new", "resolved"):
        query += " WHERE feedback.status = ?"
        params = (status,)

    query += " ORDER BY feedback.created_at DESC, feedback.id DESC"

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def set_feedback_status(feedback_id, status):
    conn = get_connection()
    conn.execute(
        "UPDATE feedback SET status = ? WHERE id = ?",
        (status, feedback_id)
    )
    conn.commit()
    conn.close()


def delete_feedback(feedback_id):
    conn = get_connection()
    conn.execute("DELETE FROM feedback WHERE id = ?", (feedback_id,))
    conn.commit()
    conn.close()


def get_dashboard_stats():
    conn = get_connection()

    stats = {
        "locations": conn.execute(
            "SELECT COUNT(*) FROM locations"
        ).fetchone()[0],
        "categories": conn.execute(
            "SELECT COUNT(*) FROM categories"
        ).fetchone()[0],
        "free_markers": conn.execute("""
            SELECT COUNT(*) FROM marker_positions
            WHERE id NOT IN (
                SELECT marker_id FROM locations WHERE marker_id IS NOT NULL
            )
        """).fetchone()[0],
        "new_feedback": conn.execute(
            "SELECT COUNT(*) FROM feedback WHERE status = 'new'"
        ).fetchone()[0],
    }

    conn.close()
    return stats


def get_locations_for_ai():
    conn = get_connection()

    rows = conn.execute("""
        SELECT locations.room_code,
               COALESCE(categories.category_name, 'Uncategorized') AS category,
               locations.description
        FROM locations
        LEFT JOIN categories ON locations.category_id = categories.id
        ORDER BY locations.room_code
    """).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def add_chat_message(chat_id, role, content):
    conn = get_connection()
    conn.execute(
        "INSERT INTO chat_messages (chat_id, role, content) VALUES (?, ?, ?)",
        (chat_id, role, content)
    )
    conn.commit()
    conn.close()


def get_chat_messages(chat_id, limit=20):
    conn = get_connection()

    rows = conn.execute("""
        SELECT role, content FROM (
            SELECT id, role, content FROM chat_messages
            WHERE chat_id = ? AND cleared = 0
            ORDER BY id DESC LIMIT ?
        )
        ORDER BY id ASC
    """, (chat_id, limit)).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def count_user_messages_last_minute(chat_id):
    conn = get_connection()

    count = conn.execute("""
        SELECT COUNT(*) FROM chat_messages
        WHERE chat_id = ? AND role = 'user'
        AND created_at >= datetime('now', '-1 minute')
    """, (chat_id,)).fetchone()[0]

    conn.close()
    return count


def count_user_messages_today():
    conn = get_connection()

    count = conn.execute("""
        SELECT COUNT(*) FROM chat_messages
        WHERE role = 'user' AND created_at >= date('now')
    """).fetchone()[0]

    conn.close()
    return count


def clear_chat(chat_id):
    # Hidden instead of deleted, so clearing can't be used to dodge the limits
    conn = get_connection()
    conn.execute(
        "UPDATE chat_messages SET cleared = 1 WHERE chat_id = ?",
        (chat_id,)
    )
    conn.commit()
    conn.close()

# --------------------------------------------------
# WALKING NAVIGATION NETWORK
# --------------------------------------------------
WALKING_PATH_GAP_METRES = 3.0
WALKING_ROUTE_SNAP_LIMIT_METRES = 120.0
_WALKING_GRAPH_CACHE_KEY = None
_WALKING_GRAPH_CACHE = None
_WALKING_EARTH_RADIUS = 6371000.0
_WALKING_ORIGIN_LAT = 2.9278


def _walking_to_xy(latitude, longitude):
    x = math.radians(longitude) * _WALKING_EARTH_RADIUS * math.cos(
        math.radians(_WALKING_ORIGIN_LAT)
    )
    y = math.radians(latitude) * _WALKING_EARTH_RADIUS
    return (x, y)


def _walking_to_latlng(x, y):
    latitude = math.degrees(y / _WALKING_EARTH_RADIUS)
    longitude = math.degrees(
        x / (_WALKING_EARTH_RADIUS * math.cos(math.radians(_WALKING_ORIGIN_LAT)))
    )
    return [latitude, longitude]


def _walking_node_id(point):
    return (round(point[0] * 10), round(point[1] * 10))


def _walking_distance_xy(first, second):
    return math.hypot(second[0] - first[0], second[1] - first[1])


def _walking_project_point(point, start, end):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length_squared = dx * dx + dy * dy

    if length_squared == 0:
        return (start[0], start[1]), 0.0

    t = ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length_squared
    t = max(0.0, min(1.0, t))
    projected = (start[0] + t * dx, start[1] + t * dy)

    return projected, t


def _walking_segment_intersection(first_start, first_end, second_start, second_end):
    rx = first_end[0] - first_start[0]
    ry = first_end[1] - first_start[1]
    sx = second_end[0] - second_start[0]
    sy = second_end[1] - second_start[1]

    denominator = rx * sy - ry * sx

    if abs(denominator) < 1e-10:
        return None

    qpx = second_start[0] - first_start[0]
    qpy = second_start[1] - first_start[1]

    t = (qpx * sy - qpy * sx) / denominator
    u = (qpx * ry - qpy * rx) / denominator

    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        t = max(0.0, min(1.0, t))
        u = max(0.0, min(1.0, u))
        point = (first_start[0] + t * rx, first_start[1] + t * ry)
        return t, u, point

    return None


def _walking_add_split(segment, t, point):
    if not any(abs(existing_t - t) < 1e-8 for existing_t, _ in segment['splits']):
        segment['splits'].append((t, point))


def _walking_add_graph_edge(graph, positions, first, second, distance):
    first_id = _walking_node_id(first)
    second_id = _walking_node_id(second)

    if first_id == second_id:
        positions.setdefault(first_id, first)
        return first_id, second_id

    positions.setdefault(first_id, first)
    positions.setdefault(second_id, second)

    graph.setdefault(first_id, {})
    graph.setdefault(second_id, {})

    graph[first_id][second_id] = min(
        graph[first_id].get(second_id, float('inf')), distance
    )
    graph[second_id][first_id] = min(
        graph[second_id].get(first_id, float('inf')), distance
    )

    return first_id, second_id


def _build_walking_graph():
    global _WALKING_GRAPH_CACHE_KEY, _WALKING_GRAPH_CACHE

    paths = view_walking_paths()

    cache_key = tuple(
        (path['id'], json.dumps(path['coordinates'], separators=(',', ':')))
        for path in paths
    )

    if cache_key == _WALKING_GRAPH_CACHE_KEY and _WALKING_GRAPH_CACHE is not None:
        return _WALKING_GRAPH_CACHE

    segments = []
    path_endpoints = []

    for path_index, path in enumerate(paths):
        coordinates = path.get('coordinates') or []
        clean = []

        for coordinate in coordinates:
            if isinstance(coordinate, (list, tuple)) and len(coordinate) == 2:
                try:
                    latitude = float(coordinate[0])
                    longitude = float(coordinate[1])

                    if -90 <= latitude <= 90 and -180 <= longitude <= 180:
                        clean.append(_walking_to_xy(latitude, longitude))

                except (TypeError, ValueError):
                    continue

        if len(clean) < 2:
            continue

        path_endpoints.append((path_index, clean[0]))
        path_endpoints.append((path_index, clean[-1]))

        for point_index in range(len(clean) - 1):
            start = clean[point_index]
            end = clean[point_index + 1]

            if _walking_distance_xy(start, end) < 0.05:
                continue

            segments.append({
                'path_index': path_index,
                'start': start,
                'end': end,
                'splits': [(0.0, start), (1.0, end)]
            })

    if not segments:
        return None

    # Detect intersections between different drawn paths.
    for first_index in range(len(segments)):
        first = segments[first_index]

        first_min_x = min(first['start'][0], first['end'][0])
        first_max_x = max(first['start'][0], first['end'][0])
        first_min_y = min(first['start'][1], first['end'][1])
        first_max_y = max(first['start'][1], first['end'][1])

        for second_index in range(first_index + 1, len(segments)):
            second = segments[second_index]

            if first['path_index'] == second['path_index']:
                continue

            if first_max_x < min(second['start'][0], second['end'][0]) - 0.01:
                continue

            if min(first['start'][0], first['end'][0]) > max(second['start'][0], second['end'][0]) + 0.01:
                continue

            if first_max_y < min(second['start'][1], second['end'][1]) - 0.01:
                continue

            if min(first['start'][1], first['end'][1]) > max(second['start'][1], second['end'][1]) + 0.01:
                continue

            intersection = _walking_segment_intersection(
                first['start'], first['end'],
                second['start'], second['end']
            )

            if intersection:
                first_t, second_t, point = intersection
                _walking_add_split(first, first_t, point)
                _walking_add_split(second, second_t, point)

    # Connect endpoints that are within 3 metres of another path.
    gap_connections = []

    for endpoint_path_index, endpoint in path_endpoints:
        best = None

        for segment in segments:
            if segment['path_index'] == endpoint_path_index:
                continue

            projected, t = _walking_project_point(
                endpoint, segment['start'], segment['end']
            )

            distance = _walking_distance_xy(endpoint, projected)

            if distance <= WALKING_PATH_GAP_METRES:
                if best is None or distance < best[0]:
                    best = (distance, segment, t, projected)

        if best:
            distance, target_segment, target_t, projected = best
            _walking_add_split(target_segment, target_t, projected)
            gap_connections.append((endpoint, projected, distance))

    graph = {}
    positions = {}
    edge_records = []

    for segment in segments:
        split_points = sorted(segment['splits'], key=lambda item: item[0])
        compact = []

        for _, point in split_points:
            if not compact or _walking_distance_xy(compact[-1], point) > 0.01:
                compact.append(point)

        for point_index in range(len(compact) - 1):
            first = compact[point_index]
            second = compact[point_index + 1]
            distance = _walking_distance_xy(first, second)

            if distance <= 0.01:
                continue

            first_id, second_id = _walking_add_graph_edge(
                graph, positions, first, second, distance
            )

            edge_records.append({
                'first_id': first_id,
                'second_id': second_id,
                'first': first,
                'second': second,
                'distance': distance
            })

    for first, second, distance in gap_connections:
        _walking_add_graph_edge(graph, positions, first, second, distance)

    unique_edges = {}

    for record in edge_records:
        key = tuple(sorted((record['first_id'], record['second_id'])))

        if key not in unique_edges:
            unique_edges[key] = record

    result = {
        'graph': graph,
        'positions': positions,
        'edges': list(unique_edges.values())
    }

    _WALKING_GRAPH_CACHE_KEY = cache_key
    _WALKING_GRAPH_CACHE = result

    return result


def _walking_nearest_edge(point, edges):
    best = None

    for edge in edges:
        projected, t = _walking_project_point(
            point, edge['first'], edge['second']
        )

        distance = _walking_distance_xy(point, projected)

        if best is None or distance < best['distance']:
            best = {
                'distance': distance,
                'point': projected,
                't': t,
                'edge': edge
            }

    return best


def _walking_dijkstra(graph, start_node, end_node):
    distances = {start_node: 0.0}
    previous = {}
    queue = [(0.0, 0, start_node)]
    sequence = 0

    while queue:
        current_distance, _, current_node = heapq.heappop(queue)

        if current_distance != distances.get(current_node):
            continue

        if current_node == end_node:
            break

        for neighbour, edge_distance in graph.get(current_node, {}).items():
            new_distance = current_distance + edge_distance

            if new_distance < distances.get(neighbour, float('inf')):
                distances[neighbour] = new_distance
                previous[neighbour] = current_node
                sequence += 1
                heapq.heappush(queue, (new_distance, sequence, neighbour))

    if end_node not in distances:
        return None, None

    route = [end_node]

    while route[-1] != start_node:
        route.append(previous[route[-1]])

    route.reverse()

    return route, distances[end_node]


def calculate_walking_route(start_latitude, start_longitude, destination_latitude, destination_longitude):
    try:
        start_latitude = float(start_latitude)
        start_longitude = float(start_longitude)
        destination_latitude = float(destination_latitude)
        destination_longitude = float(destination_longitude)

    except (TypeError, ValueError):
        return {
            'ok': False,
            'error': 'Invalid start or destination coordinates.'
        }

    if not all([
        -90 <= start_latitude <= 90,
        -180 <= start_longitude <= 180,
        -90 <= destination_latitude <= 90,
        -180 <= destination_longitude <= 180
    ]):
        return {
            'ok': False,
            'error': 'Coordinates are outside valid ranges.'
        }

    network = _build_walking_graph()

    if not network:
        return {
            'ok': False,
            'error': 'No walking paths have been saved yet.'
        }

    graph = {
        node: dict(neighbours)
        for node, neighbours in network['graph'].items()
    }

    positions = dict(network['positions'])
    edges = network['edges']

    start_xy = _walking_to_xy(start_latitude, start_longitude)
    destination_xy = _walking_to_xy(
        destination_latitude, destination_longitude
    )

    start_snap = _walking_nearest_edge(start_xy, edges)
    destination_snap = _walking_nearest_edge(destination_xy, edges)

    if not start_snap or start_snap['distance'] > WALKING_ROUTE_SNAP_LIMIT_METRES:
        return {
            'ok': False,
            'error': 'Your GPS location is too far from the saved walking paths.'
        }

    if not destination_snap or destination_snap['distance'] > WALKING_ROUTE_SNAP_LIMIT_METRES:
        return {
            'ok': False,
            'error': 'The destination is too far from the saved walking paths. The path may need to reach its entrance.'
        }

    start_node = ('route_start',)
    end_node = ('route_end',)

    start_snap_point = start_snap['point']
    end_snap_point = destination_snap['point']

    positions[start_node] = start_snap_point
    positions[end_node] = end_snap_point

    graph[start_node] = {}
    graph[end_node] = {}

    def connect_snap(snap, virtual_node):
        edge = snap['edge']
        t = snap['t']

        first_id = edge['first_id']
        second_id = edge['second_id']

        first_distance = edge['distance'] * t
        second_distance = edge['distance'] * (1.0 - t)

        graph[virtual_node][first_id] = min(
            graph[virtual_node].get(first_id, float('inf')),
            first_distance
        )

        graph[first_id][virtual_node] = min(
            graph[first_id].get(virtual_node, float('inf')),
            first_distance
        )

        graph[virtual_node][second_id] = min(
            graph[virtual_node].get(second_id, float('inf')),
            second_distance
        )

        graph[second_id][virtual_node] = min(
            graph[second_id].get(virtual_node, float('inf')),
            second_distance
        )

    connect_snap(start_snap, start_node)
    connect_snap(destination_snap, end_node)

    # Allow a direct route if both points are on the same path segment.
    start_edge = start_snap['edge']
    end_edge = destination_snap['edge']

    same_edge = (
        {start_edge['first_id'], start_edge['second_id']}
        == {end_edge['first_id'], end_edge['second_id']}
    )

    if same_edge:
        direct_distance = (
            abs(start_snap['t'] - destination_snap['t'])
            * start_edge['distance']
        )

        graph[start_node][end_node] = direct_distance
        graph[end_node][start_node] = direct_distance

    route_nodes, network_distance = _walking_dijkstra(
        graph, start_node, end_node
    )

    if route_nodes is None:
        return {
            'ok': False,
            'error': 'No connected walking route was found. Check for gaps or disconnected paths.'
        }

    route_xy = [start_xy, start_snap_point]
    route_xy.extend(positions[node] for node in route_nodes)
    route_xy.extend([end_snap_point, destination_xy])

    coordinates = []

    for point in route_xy:
        latlng = _walking_to_latlng(point[0], point[1])

        if not coordinates or _walking_distance_xy(
            _walking_to_xy(coordinates[-1][0], coordinates[-1][1]),
            point
        ) > 0.05:
            coordinates.append(latlng)

    total_distance = (
        start_snap['distance']
        + network_distance
        + destination_snap['distance']
    )

    return {
        'ok': True,
        'coordinates': coordinates,
        'distance': round(total_distance, 1)
    }