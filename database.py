import sqlite3

def get_connection():
    conn = sqlite3.connect("mmu_navigator.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def create_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE,
            svglink TEXT DEFAULT ''
        )   
    """)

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

    conn.commit()
    conn.close()


# Location CRUD 

def add_location(room_code,category_id):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO LOCATIONS (room_code, category_id,description)
            VALUES(?,?,?)
        """,(room_code,category_id,''))

        conn.commit()
        return True   
    except sqlite3.IntegrityError:
        print("Classroom already exists")   

    finally:
        conn.close()   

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

def delete_location(location_id):
    conn = get_connection()
    cursor = conn.execute("""
        DELETE FROM locations
        WHERE id = ?
    """,(location_id,))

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