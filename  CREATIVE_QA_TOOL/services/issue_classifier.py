def classify_issue(x, y, width, height, page_height):

    area = width * height

    # Determine page section
    if y < page_height * 0.15:
        section = "Header"

    elif y < page_height * 0.40:
        section = "Hero Section"

    elif y < page_height * 0.85:
        section = "Content Section"

    else:
        section = "Footer"

    # Determine severity
    if area > 100000:
        severity = "Critical"

    elif area > 20000:
        severity = "Major"

    else:
        severity = "Minor"

    return {
        "section": section,
        "severity": severity,
        "type": "Visual Difference",
        "description": (
            f"{severity} visual difference detected "
            f"in {section}"
        )
    }