from fastapi import FastAPI
from fastapi import UploadFile
from fastapi import File
from fastapi import Form

from services.screenshot_service import capture_website
from services.compare_service import compare_images
from services.report_service import generate_report
from services.banner_qa import run_banner_qa
from services.psd_service import (
    convert_psd_to_png,
    extract_psd_info
)

import shutil
import os
import cv2

app = FastAPI()

# Create folders
os.makedirs(
    "uploads/designs",
    exist_ok=True
)

os.makedirs(
    "uploads/screenshots",
    exist_ok=True
)

os.makedirs(
    "reports",
    exist_ok=True
)


@app.post("/banner-qa")
def banner_qa(
    url: str = Form(...),
    design: UploadFile = File(...)
):

    # Save uploaded file
    design_path = (
        f"uploads/designs/{design.filename}"
    )

    with open(
        design_path,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            design.file,
            buffer
        )

    file_extension = (
        design.filename
        .split(".")
        [-1]
        .lower()
    )

    # PSD Support
    if file_extension == "psd":

        psd_info = extract_psd_info(
            design_path
        )

        print(
            "PSD Info:",
            psd_info
        )

        png_path = (
            design_path
            .replace(".psd", ".png")
        )

        convert_psd_to_png(
            design_path,
            png_path
        )

        design_path = png_path

    # Read design dimensions
    design_image = cv2.imread(
        design_path
    )

    if design_image is None:
        raise Exception(
            "Could not read uploaded design"
        )

    design_height, design_width = (
        design_image.shape[:2]
    )

    screenshot_path = (
        "uploads/screenshots/banner.png"
    )

    # Capture banner
    capture_website(
        url=url,
        output_path=screenshot_path,
        width=design_width,
        height=design_height,
        capture_type="banner"
    )

    # Run Banner QA
    result = run_banner_qa(
        design_path,
        screenshot_path
    )

    result["qa_type"] = "banner"

    return result


@app.post("/analyze")
def analyze(
    url: str = Form(...),
    qa_type: str = Form("website"),
    design: UploadFile = File(...)
):

    # Save uploaded file
    design_path = (
        f"uploads/designs/{design.filename}"
    )

    with open(
        design_path,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            design.file,
            buffer
        )

    file_extension = (
        design.filename
        .split(".")
        [-1]
        .lower()
    )

    # PSD Support
    if file_extension == "psd":

        psd_info = extract_psd_info(
            design_path
        )

        print(
            "PSD Info:",
            psd_info
        )

        png_path = (
            design_path
            .replace(".psd", ".png")
        )

        convert_psd_to_png(
            design_path,
            png_path
        )

        design_path = png_path

    # Read dimensions
    design_image = cv2.imread(
        design_path
    )

    if design_image is None:
        raise Exception(
            "Could not read uploaded design image"
        )

    design_height, design_width = (
        design_image.shape[:2]
    )

    screenshot_path = (
        "uploads/screenshots/site.png"
    )

    # Capture screenshot
    capture_website(
        url=url,
        output_path=screenshot_path,
        width=design_width,
        height=design_height,
        capture_type=qa_type
    )

    # Compare
    result = compare_images(
        design_path,
        screenshot_path
    )

    # Generate PDF
    pdf_path = generate_report(
        result
    )

    result["report"] = pdf_path
    result["qa_type"] = qa_type

    return result