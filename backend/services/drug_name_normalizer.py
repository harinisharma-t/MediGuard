import re


def normalize_drug_name(drug_name):
    """Normalize a medicine name for consistent matching."""

    if not drug_name:
        return ""

    normalized_name = str(drug_name).strip().lower()

    # Replace different dash characters with spaces.
    normalized_name = re.sub(r"[-–—]", " ", normalized_name)

    # Remove extra whitespace.
    normalized_name = re.sub(r"\s+", " ", normalized_name)

    return normalized_name


def _to_name_list(value):
    """Convert a string or list of names into a consistent list."""

    if isinstance(value, str):
        return [value] if value.strip() else []

    if isinstance(value, (list, tuple, set)):
        return [
            str(name).strip()
            for name in value
            if name and str(name).strip()
        ]

    return []


def build_drug_name_mapping(records):
    """Build mappings between brand names and generic names."""

    drug_mapping = {}

    for record in records:
        brand_names = _to_name_list(record.get("brand_name"))
        generic_names = _to_name_list(record.get("generic_name"))

        normalized_generics = [
            normalize_drug_name(name)
            for name in generic_names
            if normalize_drug_name(name)
        ]

        for brand_name in brand_names:
            normalized_brand = normalize_drug_name(brand_name)

            if normalized_brand and normalized_generics:
                drug_mapping[normalized_brand] = normalized_generics[0]
    return drug_mapping