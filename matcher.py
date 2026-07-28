from rapidfuzz import fuzz, process
import db_helper
def find_best_match(query_name, choices_list, threshold = 80):
    """
    Query name ko choices ke sath fuzzy match karta hai aur best match return karta hai.
    """
    result = process.extractOne(
        query_name, 
        choices_list,
        scorer = fuzz.token_sort_ratio
        )
    if result :
        matched_name, score, index = result
        if score >= threshold:
            return matched_name, score
    return None, 0
    if __name__ == "__main__":
        print("Matcher module ready")