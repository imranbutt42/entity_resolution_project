import re
import pandas as pd


def clean_sugar_mill_name(raw_name):
    """Sugar Mill / Factory Names ke liye Specialized Cleaning Logic.

    Example Inputs & Outputs:
    - "Mirpurkhas Sugar Mills Limited - Unit 01" -> "01 mirpurkhas unit"
    - "AL - NOOR SUGAR MILLS LTD"                -> "al noor"
    - "Shahtaj Sugar Mills Ltd."                 -> "shahtaj"
    """

    # --- 1. Empty / Invalid Input Check ---
    if not isinstance(raw_name, str) or not raw_name.strip():
        return ""

    # --- 2. Lowercasing ---
    name = raw_name.lower()

    # --- 3. Sugar Industry Specific Noise Words Removal ---
    # Sugar mill names mein "sugar", "mills", "ltd", "limited", "ind", "industries" har jagah hota hai.
    # Unko hatana zaroori hai taake core identity (e.g., "mirpurkhas", "shahtaj", "al noor") ubhar kar samne aaye.
    mill_noise_words = [
        r"\bsugar\b",
        r"\bmill\b",
        r"\bmills\b",
        r"\bmil\b",        # <--- Yeh naya add kiya hai (single L wala mil)
        r"\bs\.m\b",       # Short form for Sugar Mills
        r"\bsm\b",
        r"\blimited\b",
        r"\bltd\b",
        r"\bindustries\b",
        r"\bindustry\b",
        r"\bind\b",
        r"\bcorp\b",
        r"\bcorporation\b",
        r"\bco\b",
        r"\bcompany\b",
        r"\bpvt\b",
        r"\bprivate\b",
    ]

    for noise in mill_noise_words:
        name = re.sub(noise, "", name)

    # --- 4. Special Characters & Punctuation Clean ---
    # Hyphens, dots, commas hatayein lekin alphanumeric (letters + numbers like unit-1) rakhein
    name = re.sub(r"[^a-z0-9\s]", " ", name)

    # --- 5. Tokenization & Alphabetic Word Sorting ---
    # Words ko sort karte hain taake word order ka farq khatam ho jaye
    words = name.split()
    words.sort()

    return " ".join(words)


def process_sugar_mill_file(df, mill_column_name):
    """Poori CSV/DataFrame par Sugar Mill Preprocessor apply karta hai."""
    if mill_column_name not in df.columns:
        raise ValueError(
            f"Column '{mill_column_name}' file mein nahi mil raha!"
        )

    # Naya column 'cleaned_name' append hoga, original file ka koi column touch nahi hoga
    df["cleaned_name"] = df[mill_column_name].apply(clean_sugar_mill_name)

    return df


# =====================================================================
# --- TESTING WITH REAL SUGAR MILL DATA SAMPLES ---
# =====================================================================
if __name__ == "__main__":
    print("--- Testing Sugar Mill Entity Resolution Preprocessor ---")

    sample_mills_data = {
        "record_id": [1, 2, 3, 4, 5, 6],
        "yields": [450.5, 320.0, 510.2, 110.0, 890.4, 430.0],
        "amount": [150000, 98000, 210000, 45000, 320000, 140000],
        "Factory_Name": [
            "Mirpurkhas Sugar Mills Limited",
            "Mirpur Khas S.M. Ltd.",
            "AL - NOOR SUGAR MILLS LTD",
            "Al Noor Sugar Mills (Pvt) Ltd",
            "Shahtaj Sugar Mills Ltd. Unit-1",
            "Shahtaj Sugar Ind. Ltd Unit 1",
        ],
    }

    df_mills = pd.DataFrame(sample_mills_data)

    print("\n--- Raw Incoming File ---")
    print(df_mills[["record_id", "yields", "amount", "Factory_Name"]])

    # Apply Sugar Mill Preprocessing
    df_result = process_sugar_mill_file(
        df_mills, mill_column_name="Factory_Name"
    )

    print("\n--- Cleaned Results ---")
    print(df_result[["Factory_Name", "cleaned_name"]])