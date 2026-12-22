import sqlite3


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
    columns = conn.execute("""
        PRAGMA table_info(locations)
    """).fetchall()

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

    # Insert the 26 predefined markers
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
    conn.commit()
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

def update_location(location_id,room_code,category_id,description):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE locations

            SET room_code = ?,
                category_id =?,
                description = ?

            WHERE id = ?
        """,(room_code,category_id,description,location_id))

        conn.commit()

        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()

#Category CRUD

def add_category (category_name,svglink):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO CATEGORIES (category_name,svglink)
            VALUES (?,?)
        """,(category_name,svglink,))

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
    

def update_category (category_id,category_name,svglink):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE categories

            SET category_name = ?,
                svglink = ?

            WHERE id =?
        """,(category_name.strip(),svglink.strip(),category_id))

        conn.commit()
        updated = cursor.rowcount > 0
        return updated

    except sqlite3.IntegrityError:
        print("Category name already exists")
        return False

    finally:
        conn.close()

def delete_category(category_id):
    conn = get_connection()

    cursor =conn.execute("""
        DELETE from categories
        WHERE ID = ?
    """,(category_id,))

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
    for c in categories:
        locations = conn.execute("""
            SELECT * FROM locations
            WHERE category_id = ?
            ORDER BY room_code
        """,(c["id"],)).fetchall()

        result.append({
            "id" : c["id"],
            "category_name" :c["category_name"],
            "svglink": c["svglink"],
            "locations" : locations,
        })

    conn.close()
    return result

def search_locations(query):
    conn = get_connection()

    cleaned =(query.replace(" ","")
                   .replace("\\","\\\\")
                   .replace("%","\\%")
                   .replace("_","\\_"))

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
        AND(
            REPLACE(locations.room_code,' ','')LIKE ? ESCAPE '\\'
            OR categories.category_name LIKE ? ESCAPE '\\'
            OR locations.description LIKE ? ESCAPE '\\'
        )

        ORDER BY
            CASE WHEN REPLACE(locations.room_code,' ','')LIKE ? ESCAPE '\\'
                THEN 0 ELSE 1 END,
            locations.room_code 
    """,(contains,contains,contains,starts_with)).fetchall()

    conn.close()

    return [dict(row) for row in results]

FEEDBACK_TYPES = ["Wrong location info", "Website bug / problem", "Suggestion", "Other"]

def add_feedback(feedback_type,location_id,message):
    conn = get_connection()

    if location_id is not None:
        #Check if the locations exists in the database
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
            "SELECT COUNT(*) FROM locations").fetchone()[0],
        "categories": conn.execute(
            "SELECT COUNT(*) FROM categories").fetchone()[0],
        "free_markers": conn.execute("""
            SELECT COUNT(*) FROM marker_positions
            WHERE id NOT IN (
                SELECT marker_id FROM locations WHERE marker_id IS NOT NULL
            )
        """).fetchone()[0],
        "new_feedback": conn.execute(
            "SELECT COUNT(*) FROM feedback WHERE status = 'new'").fetchone()[0],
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