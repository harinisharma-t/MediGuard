from backend.services.drug_name_matcher import find_best_drug_match


KNOWN_DRUGS = [
    "naproxen",
    "povidone-iodine",
    "silicea",
    "benzalkonium chloride",
]


def test_naproxen_misspelling_matches():
    result = find_best_drug_match(
        "naproxin",
        KNOWN_DRUGS,
    )

    assert result is not None
    assert result["matched_name"] == "naproxen"


def test_povidone_iodine_misspelling_matches():
    result = find_best_drug_match(
        "povidon-iodine",
        KNOWN_DRUGS,
    )

    assert result is not None
    assert result["matched_name"] == "povidone-iodine"


def test_unknown_drug_returns_no_match():
    result = find_best_drug_match(
        "completelyunknown",
        KNOWN_DRUGS,
    )

    assert result is None


def test_matcher_handles_uppercase_and_extra_spaces():
    result = find_best_drug_match(
        "  NAPROXIN  ",
        KNOWN_DRUGS,
    )

    assert result is not None
    assert result["matched_name"] == "naproxen"


def test_matcher_rejects_empty_input():
    assert find_best_drug_match("", KNOWN_DRUGS) is None


def test_matcher_rejects_empty_drug_list():
    assert find_best_drug_match("naproxen", []) is None


def test_matcher_returns_similarity_score():
    result = find_best_drug_match("naproxin", KNOWN_DRUGS)

    assert result is not None
    assert result["score"] >= 85
    assert result["score"] <= 100


def test_matcher_respects_custom_score_cutoff():
    result = find_best_drug_match(
        "naproxin",
        KNOWN_DRUGS,
        score_cutoff=99,
    )

    assert result is None

def test_matcher_rejects_ambiguous_matches():
    known_drugs = [
        "metformin",
        "metformix",
    ]

    result = find_best_drug_match(
        "metformi",
        known_drugs,
    )

    assert result is None

def test_matcher_handles_punctuation_variations():
    result = find_best_drug_match(
        "povidone iodine",
        ["povidone-iodine"],
    )

    assert result is not None
    assert result["matched_name"] == "povidone-iodine"


def test_matcher_handles_duplicate_drug_names():
    known_drugs = [
        "naproxen",
        "Naproxen",
        "NAPROXEN",
        "povidone-iodine",
    ]

    result = find_best_drug_match(
        "naproxin",
        known_drugs,
    )

    assert result is not None
    assert result["matched_name"].lower() == "naproxen"



def test_matcher_rejects_none_input():
    result = find_best_drug_match(
        None,
        KNOWN_DRUGS,
    )

    assert result is None


def test_matcher_rejects_whitespace_only_input():
    result = find_best_drug_match(
        "     ",
        KNOWN_DRUGS,
    )

    assert result is None
