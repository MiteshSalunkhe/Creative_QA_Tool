import os
import cv2
from skimage.metrics import structural_similarity as ssim

from services.issue_classifier import classify_issue


def compare_images(design_path, screenshot_path):
    os.makedirs("reports", exist_ok=True)

    # Read images in BGR format
    design = cv2.imread(design_path, cv2.IMREAD_COLOR)
    screenshot = cv2.imread(screenshot_path, cv2.IMREAD_COLOR)

    if design is None:
        raise ValueError(
            f"Could not read design image: {design_path}"
        )

    if screenshot is None:
        raise ValueError(
            f"Could not read screenshot image: {screenshot_path}"
        )

    print("Design Shape:", design.shape)
    print("Screenshot Shape:", screenshot.shape)

    # Original dimensions before resizing
    design_height, design_width = design.shape[:2]
    site_height, site_width = screenshot.shape[:2]

    dimensions_match = (
        design_width == site_width
        and design_height == site_height
    )

    # Mean colour difference before resize
    color_difference = abs(
        float(design.mean()) - float(screenshot.mean())
    )

    # The design is the reference size.
    # For banner QA, the screenshot should ideally already be this size.
    if not dimensions_match:
        screenshot = cv2.resize(
            screenshot,
            (design_width, design_height),
            interpolation=cv2.INTER_AREA
        )

    # This is the image on which red boxes will be drawn.
    highlighted = screenshot.copy()

    # Blur slightly to reduce anti-aliasing / compression noise
    design_blur = cv2.GaussianBlur(
        design,
        (5, 5),
        0
    )

    screenshot_blur = cv2.GaussianBlur(
        screenshot,
        (5, 5),
        0
    )

    design_gray = cv2.cvtColor(
        design_blur,
        cv2.COLOR_BGR2GRAY
    )

    screenshot_gray = cv2.cvtColor(
        screenshot_blur,
        cv2.COLOR_BGR2GRAY
    )

    # SSIM returns similarity map:
    # white = similar, dark = different
    ssim_score, similarity_map = ssim(
        design_gray,
        screenshot_gray,
        full=True
    )

    score = round(float(ssim_score) * 100, 2)

    similarity_map = (
        similarity_map * 255
    ).clip(0, 255).astype("uint8")

    # Darker pixels are visual differences
    similarity_map = cv2.GaussianBlur(
        similarity_map,
        (3, 3),
        0
    )

    # Higher threshold = fewer detections.
    # 235 is a reasonable start for banners.
    threshold = cv2.threshold(
        similarity_map,
        235,
        255,
        cv2.THRESH_BINARY_INV
    )[1]

    # Remove isolated pixels first
    small_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (3, 3)
    )

    threshold = cv2.morphologyEx(
        threshold,
        cv2.MORPH_OPEN,
        small_kernel
    )

    # Merge nearby letters, icons and changed pixels into meaningful areas.
    merge_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (15, 15)
    )

    threshold = cv2.morphologyEx(
        threshold,
        cv2.MORPH_CLOSE,
        merge_kernel
    )

    threshold = cv2.dilate(
        threshold,
        merge_kernel,
        iterations=1
    )

    # Debug output
    cv2.imwrite(
        "reports/gray.png",
        similarity_map
    )

    cv2.imwrite(
        "reports/threshold.png",
        threshold
    )

    contours, _ = cv2.findContours(
        threshold,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    print("Contours Found:", len(contours))

    issues = []

    banner_area = design_width * design_height

    # Ignore tiny text/pixel changes.
    # 0.15% works better than a fixed number across banner sizes.
    min_area = max(500, banner_area * 0.0015)

    # Ignore nearly whole-banner mismatch caused by scaling/alignment.
    max_area = banner_area * 0.70

    for contour in contours:
        area = cv2.contourArea(contour)

        if area < min_area or area > max_area:
            continue

        x, y, w, h = cv2.boundingRect(contour)

        # Reject small label-level changes
        if w < 45 or h < 30:
            continue

        aspect_ratio = w / float(h)

        # Reject horizontal/vertical lines
        if aspect_ratio > 15 or aspect_ratio < 0.07:
            continue

        # Ignore a region that covers almost the whole banner
        if (
            w > design_width * 0.92
            and h > design_height * 0.92
        ):
            continue

        issue = classify_issue(
            x,
            y,
            w,
            h,
            design_height
        )

        issue["label"] = (
            "Meaningful visual difference detected"
        )
        issue["x"] = int(x)
        issue["y"] = int(y)
        issue["width"] = int(w)
        issue["height"] = int(h)
        issue["area"] = round(float(area), 2)

        issues.append(issue)

        print(
            "Detected:",
            f"x={x}, y={y}, w={w}, h={h}, area={area}"
        )

        cv2.rectangle(
            highlighted,
            (x, y),
            (x + w, y + h),
            (0, 0, 255),
            3
        )

        severity = issue.get("severity", "Issue")

        cv2.putText(
            highlighted,
            severity,
            (x, max(y - 8, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 255),
            2,
            cv2.LINE_AA
        )

    # Save image with red boxes
    diff_path = "reports/highlighted_difference.png"

    cv2.imwrite(
        diff_path,
        highlighted
    )

    # Save same output as a debugging copy
    cv2.imwrite(
        "reports/contours_debug.png",
        highlighted
    )

    critical = sum(
        1 for issue in issues
        if issue.get("severity") == "Critical"
    )

    major = sum(
        1 for issue in issues
        if issue.get("severity") == "Major"
    )

    minor = sum(
        1 for issue in issues
        if issue.get("severity") == "Minor"
    )

    return {
        "score": score,
        "dimensions_match": dimensions_match,
        "design_width": design_width,
        "design_height": design_height,
        "site_width": site_width,
        "site_height": site_height,
        "issue_count": len(issues),
        "summary": {
            "critical": critical,
            "major": major,
            "minor": minor
        },
        "issues": issues,
        "difference_image": diff_path,
        "color_difference": round(
            color_difference,
            2
        )
    }