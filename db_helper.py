import psycopg2  # PostgreSQL Database Connector Library
from psycopg2.extras import RealDictCursor


def get_db_connection():
    """Naye Database 'sugar_mills_db' se connection establish karta hai."""
    return psycopg2.connect(
        host="localhost",
        port="5433",  # Aapki Docker Port
        database="sugar_mills_db",  # <--- Naya Database
        user="postgres",
        password="password",  # Confirmed Password
    )

def add_new_alias_to_entity(entity_id, cleaned_name, raw_name):
    """Fuzzy match kamyab hone par us variation ko alias table mein save karta hai."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Ab hum exact DBeaver wale columns use kar rahe hain: cleaned_alias aur raw_alias
        cursor.execute("SELECT alias_id FROM sugar_mill_aliases WHERE cleaned_alias = %s", (cleaned_name,))
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO sugar_mill_aliases (entity_id, cleaned_alias, raw_alias) VALUES (%s, %s, %s)",
                (entity_id, cleaned_name, raw_name)
            )
            conn.commit()
            print(f"   [DB SAVED]: Naya alias '{cleaned_name}' entity SM-{entity_id} ke liye save ho gaya!")
    except Exception as e:
        print(f"Error saving alias: {e}")
    finally:
        cursor.close()
        conn.close() 

def lookup_existing_alias(cleaned_name):
    """Layer 2 SQL Lookup: Check karta hai ke cleaned_name 'sugar_mill_aliases'

    table mein pehle se majood hai ya nahi.

    Returns: entity_id (agar mil jaye) or None
    """
    if not cleaned_name:
        return None

    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    query = """
        SELECT entity_id 
        FROM sugar_mill_aliases 
        WHERE cleaned_alias = %s 
        LIMIT 1;
    """

    cursor.execute(query, (cleaned_name,))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result:
        return result["entity_id"]
    return None


def insert_new_entity_with_alias(canonical_name, cleaned_name, raw_name):
    """Nayi Sugar Mill ko Master Table aur Alias Table dono mein insert karta

    hai.

    Returns: Newly created entity_id
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Insert into Master Table
    insert_master_query = """
        INSERT INTO master_sugar_mills (canonical_name) 
        VALUES (%s) RETURNING entity_id;
    """
    cursor.execute(insert_master_query, (canonical_name,))
    new_entity_id = cursor.fetchone()[0]

    # 2. Insert into Alias Mapping Table
    insert_alias_query = """
        INSERT INTO sugar_mill_aliases (cleaned_alias, raw_alias, entity_id) 
        VALUES (%s, %s, %s);
    """
    cursor.execute(
        insert_alias_query, (cleaned_name, raw_name, new_entity_id)
    )

    conn.commit()  # Save changes to Database
    cursor.close()
    conn.close()

    return new_entity_id


# =====================================================================
# --- TESTING STEP 2: NEW DATABASE LAYER ---
# =====================================================================
if __name__ == "__main__":
    print(
        "--- Testing Step 2: Database & SQL Mapping Engine (sugar_mills_db) ---"
    )

    test_cleaned = "al noor"
    test_raw = "AL - NOOR SUGAR MILLS LTD"

    print(f"\n1. Checking DB for alias: '{test_cleaned}'")
    existing_id = lookup_existing_alias(test_cleaned)

    if existing_id:
        print(f"   --> Found in DB! Entity ID: {existing_id}")
    else:
        print("   --> Not found. Inserting new master entity...")
        new_id = insert_new_entity_with_alias(
            canonical_name=test_raw,
            cleaned_name=test_cleaned,
            raw_name=test_raw,
        )
        print(
            f"   --> Inserted Successfully! Assigned Master Entity ID: {new_id}"
        )

    # Re-check test
    print(f"\n2. Re-checking DB for alias: '{test_cleaned}'")
    re_check_id = lookup_existing_alias(test_cleaned)
    print(
        f"   --> Lookup Result: Entity ID = {re_check_id} (Exact Match Success!)"
    )