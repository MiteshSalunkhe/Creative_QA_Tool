from services.compare_service import compare_images
from services.report_service import generate_report
from services.ocr_service import extract_text


def run_banner_qa(
    design_path,
    screenshot_path
):

    result = compare_images(
        design_path,
        screenshot_path
    )

    design_text = extract_text(
        design_path
    )

    website_text = extract_text(
        screenshot_path
    )

    result["design_text"] = design_text

    result["website_text"] = website_text

    result["text_match"] = (
        design_text == website_text
    )

    report = generate_report(
        result
    )

    result["report"] = report

    return result