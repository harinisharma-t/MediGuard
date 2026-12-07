
from rapidfuzz import process, fuzz

from backend.services.drug_name_normalizer import normalize_drug_name


def find_best_drug_match(
    drug_name,
    known_drugs,
    score_cutoff=85,
    ambiguity_margin=5,
):
    """
    Suggest a close medicine name only when the best match
    is sufficiently distinct from the second-best match.
    """

    normalized_input = normalize_drug_name(drug_name)

    if not normalized_input or not known_drugs:
        return None

    drug_mapping = {}

    for name in known_drugs:
        normalized_name = normalize_drug_name(name)

        if normalized_name:
            drug_mapping[normalized_name] = name

    if not drug_mapping:
        return None

    matches = process.extract(
        normalized_input,
        list(drug_mapping.keys()),
        scorer=fuzz.WRatio,
        limit=2,
        score_cutoff=score_cutoff,
    )

    if not matches:
        return None

    best_name, best_score, _ = matches[0]

    # Reject suggestions when the second-best match is too close.
    if (
        len(matches) > 1
        and best_score - matches[1][1] < ambiguity_margin
    ):
        return None

    return {
        "matched_name": drug_mapping[best_name],
        "score": round(best_score, 2),
    }


if __name__ == "__main__":
    known_drugs = [
        "naproxen",
        "povidone-iodine",
        "silicea",
        "benzalkonium chloride",
    ]

    result = find_best_drug_match("naproxin", known_drugs)

    print("Fuzzy drug name matching result:")
    print(result)
