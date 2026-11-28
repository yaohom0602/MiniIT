import sqlite3

def get_connection():
    conn = sqlite3.connect("mmu_navigator.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS locations (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_code TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL,
            description TEXT DEFAULT ''
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE
        )
    """)

    conn.commit()
    conn.close()


# Location CRUD 

def add_location(room_code,category):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO LOCATIONS (room_code, category,description)
            VALUES(?,?,?)
        """,(room_code,category,''))

        conn.commit()
        return True   
    except sqlite3.IntegrityError:
        print("Classroom already exists")   

    finally:
        conn.close()   

def view_locations():
    conn = get_connection()

    locations = conn.execute("""
        SELECT * FROM locations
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

def update_location(location_id,room_code,category,description):
    conn = get_connection()
    
    try:
        cursor = conn.execute("""
            UPDATE locations

            SET room_code = ?,
                category =?,
                description = ?
            
            WHERE id = ?
        """,(room_code,category,description,location_id))

        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()

#Category CRUD

def add_category (category_name):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO CATEGORIES (category_name)
            VALUES (?)
        """,(category_name,))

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
    

def update_category (category_id,category_name):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE categories

            SET category_name = ?

            WHERE id =?
        """,(category_name, category_id))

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
        