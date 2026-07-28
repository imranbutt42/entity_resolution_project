# Sab se upar Imports (Line 1)
from db_helper import get_db_connection, insert_new_entity_with_alias, lookup_existing_alias, add_new_alias_to_entity
from preprocessor import clean_sugar_mill_name
from matcher import find_best_match
from psycopg2.extras import RealDictCursor

def process_raw_mill_pipeline(raw_name):
    """Complete Entity Resolution Pipeline"""
    print(f"\n[RAW INPUT]: '{raw_name}'")

    # --- STEP 1: PREPROCESSING ---
    cleaned_name = clean_sugar_mill_name(raw_name)
    print(f" ├─ Step 1 (Cleaned): '{cleaned_name}'")

    if not cleaned_name:
        print(" └─ Result: Invalid / Empty Name")
        return None

    # --- STEP 2: EXACT DATABASE LOOKUP ---
    entity_id = lookup_existing_alias(cleaned_name)

    if entity_id:
        print(f" └─ Step 2 (Exact DB Match): Found Existing Entity ID -> SM-{entity_id}")
        return entity_id

    # --- STEP 3: FUZZY MATCHING (RAPIDFUZZ) ---
    print(" ├─ Step 2: Exact match not found. Step 3 (Fuzzy Matching Engine) is running...")
    
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT entity_id, canonical_name FROM master_sugar_mills;")
    masters = cursor.fetchall()
    cursor.close()
    conn.close()

    if masters:
        master_cleaned_map = {clean_sugar_mill_name(m["canonical_name"]): m for m in masters}
        cleaned_master_names = list(master_cleaned_map.keys())
        
        # Cleaned query ke sath fuzzy match run karna (Threshold = 75)
        matched_clean_name, score = find_best_match(cleaned_name, cleaned_master_names, threshold=75)

        if matched_clean_name and matched_clean_name in master_cleaned_map:
            matched_entity = master_cleaned_map[matched_clean_name]
            matched_entity_id = matched_entity["entity_id"]
            matched_canonical = matched_entity["canonical_name"]
            
            print(f" └─ Step 3 (Fuzzy Match Success): Matched with '{matched_canonical}' (Score: {score:.2f}%) -> Assigned Entity ID: SM-{matched_entity_id}")
            
            # ---> NAYA ALIAS DB MEIN SAVE KARNA <---
            add_new_alias_to_entity(matched_entity_id, cleaned_name, raw_name)
            
            return matched_entity_id

    # --- FALLBACK: NEW ENTITY CREATION ---
    entity_id = insert_new_entity_with_alias(
        canonical_name=raw_name,
        cleaned_name=cleaned_name,
        raw_name=raw_name,
    )
    print(f" └─ Fallback (DB Insert): No match found. New Entity Created! Assigned ID -> SM-{entity_id}")
    return entity_id


# =====================================================================
# --- FULL PIPELINE TEST RUN ---
# =====================================================================
if __name__ == "__main__":
    print("==================================================")
    print("--- FULL ENTITY RESOLUTION PIPELINE TEST ---")
    print("==================================================")

    test_cases = [
        # --- 1. Master Names (DB empty hone ki wajah se naye IDs banenge) ---
        "AL - NOOR SUGAR MILLS LTD",       
        "Jauharabad Sugar Mills Limited",  
        
        # --- 2. Variations (Yeh lazmi fuzzy match honge aur DB mein naye alias save honge) ---
        "Al Nor Sugar Mil",                
        "Jauhrabad Sugar Mill Ltd",        
        
        # --- 3. Nayi Mill ---
        "Shakarganj Limited"               
    ]

    for raw in test_cases:
        process_raw_mill_pipeline(raw)