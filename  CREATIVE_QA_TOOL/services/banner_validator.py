def validate_banner(
    result
):

    checks = []

    if not result["dimensions_match"]:
        checks.append(
            "Banner dimensions mismatch"
        )

    if not result["text_match"]:
        checks.append(
            "Text content mismatch"
        )

    if result["score"] < 90:
        checks.append(
            "Visual similarity below threshold"
        )

    return checks