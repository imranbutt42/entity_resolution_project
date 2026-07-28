from rapidfuzz import fuzz, process

def find_best_match(query_name, choices_list, threshold=80):
    """
    Query name ko choices ke sath fuzzy match karta hai aur best match return karta hai.
    WRatio use karta hai jo spelling variations, ordering aur minor formatting ko handle karta hai.
    """
    if not choices_list or not query_name:
        return None, 0

    query_lower = query_name.lower()
    choices_lower_map = {choice.lower(): choice for choice in choices_list}
    choices_lower = list(choices_lower_map.keys())

    # WRatio use kar rahe hain jo robust matching deta hai
    result = process.extractOne(
        query_lower, 
        choices_lower, 
        scorer=fuzz.WRatio
    )
    
    if result:
        matched_lower_name, score, index = result
        print(f"   (Debug) Matched against '{matched_lower_name}' -> Score: {score}%")
        if score >= threshold:
            original_match = choices_lower_map[matched_lower_name]
            return original_match, score
            
    return None, 0