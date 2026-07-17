from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


def generate_report(result):

    pdf_path = "reports/report.pdf"

    pdf = canvas.Canvas(
        pdf_path,
        pagesize=letter
    )

    y = 750

    # Title
    pdf.setFont("Helvetica-Bold", 16)

    pdf.drawString(
        50,
        y,
        "Creative QA Report"
    )

    y -= 40

    # Score
    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        50,
        y,
        f'Similarity Score: {result["score"]}%'
    )

    y -= 20

    # Dimensions
    pdf.drawString(
        50,
        y,
        f'Design Size: {result["design_width"]} x {result["design_height"]}'
    )

    y -= 20

    pdf.drawString(
        50,
        y,
        f'Website Size: {result["site_width"]} x {result["site_height"]}'
    )

    y -= 20

    pdf.drawString(
        50,
        y,
        f'Dimensions Match: {result["dimensions_match"]}'
    )

    y -= 30

    # Issue Summary
    pdf.setFont("Helvetica-Bold", 12)

    pdf.drawString(
        50,
        y,
        f'Total Issues Found: {result["issue_count"]}'
    )

    y -= 30

    pdf.setFont("Helvetica", 10)

    for index, issue in enumerate(result["issues"], start=1):

        pdf.drawString(
            50,
            y,
            f'Issue {index}: '
            f'X={issue["x"]}, '
            f'Y={issue["y"]}, '
            f'W={issue["width"]}, '
            f'H={issue["height"]}'
        )

        y -= 20

        if y < 50:
            pdf.showPage()
            y = 750

    pdf.save()

    return pdf_path