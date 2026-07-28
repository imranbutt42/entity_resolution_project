from db_helper import insert_new_entity_with_alias, lookup_existing_alias
from preprocessor import clean_sugar_mill_name


def process_raw_mill_name(raw_name):
    """Step 1 (Preprocessing) aur Step 2 (Database Lookup) ka Combination Engine."""
    print(f"\n[RAW INPUT]: '{raw_name}'")

    # --- STEP 1: PREPROCESSING ENGINE ---
    cleaned_name = clean_sugar_mill_name(raw_name)
    print(f" ├─ Step 1 (Cleaned): '{cleaned_name}'")

    if not cleaned_name:
        print(" └─ Result: Invalid / Empty Name")
        return None

    # --- STEP 2: DATABASE MAPPING ENGINE ---
    entity_id = lookup_existing_alias(cleaned_name)

    if entity_id:
        print(f" └─ Step 2 (DB Lookup): Found Existing Entity ID -> SM-{entity_id}")
    else:
        # Agar DB mein pehle se majood nahi hai, toh nayi entity insert karein
        entity_id = insert_new_entity_with_alias(
            canonical_name=raw_name,
            cleaned_name=cleaned_name,
            raw_name=raw_name,
        )
        print(f" └─ Step 2 (DB Insert): New Entity Created! Assigned ID -> SM-{entity_id}")

    return entity_id


# =====================================================================
# --- COMBINED TEST RUN ---
# =====================================================================
if __name__ == "__main__":
    print("==================================================")
    print("--- COMBINED TEST: STEP 1 & STEP 2 PIPELINE ---")
    print("==================================================")

    # Test cases: Pehli aur doosri entry same mill ki alag alag rough spellings hain
    test_cases = [
        "AL - NOOR SUGAR MILLS LTD",  # DB mein pehle se 'al noor' hoga -> Exact DB match
        "Jauharabad Sugar Mills Limited",  # Nayi mill -> Preprocess 'jauharabad' -> DB mein Insert hoga
        "JAUHARABAD S.M. LTD",  # Preprocess hone ke baad 'jauharabad' banega -> DB se Same ID pakdega
    ]

    for raw in test_cases:
        process_raw_mill_name(raw)