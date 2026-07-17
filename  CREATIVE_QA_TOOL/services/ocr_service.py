import cv2
import pytesseract


def extract_text(image_path):

    image = cv2.imread(image_path)

    if image is None:
        return ""

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    try:

        text = pytesseract.image_to_string(
            gray
        )

        return text.strip()

    except Exception as e:

        print(
            "OCR Error:",
            str(e)
        )

        return ""