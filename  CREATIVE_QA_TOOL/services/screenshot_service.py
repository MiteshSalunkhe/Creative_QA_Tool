from playwright.sync_api import sync_playwright


def capture_website(
    url,
    output_path,
    width=1680,
    height=756,
    capture_type="website",
    selector=None
):

    with sync_playwright() as p:

        browser = p.chromium.launch()

        page = browser.new_page(
            viewport={
                "width": width,
                "height": height
            }
        )

        page.goto(
            url,
            wait_until="networkidle"
        )

        # Website QA
        if capture_type == "website":

            page.screenshot(
                path=output_path,
                full_page=False
            )

        # Full Email Capture
        elif capture_type == "emailer":

            page.screenshot(
                path=output_path,
                full_page=True
            )

        # Capture specific element
        elif capture_type == "element":

            if selector:

                page.locator(
                    selector
                ).screenshot(
                    path=output_path
                )

            else:

                raise Exception(
                    "Selector required for element capture"
                )

        # Banner Capture
        elif capture_type == "banner":

            if selector:

                page.locator(
                    selector
                ).screenshot(
                    path=output_path
                )

            else:

                # Fallback to first image
                page.locator(
                    "img"
                ).first.screenshot(
                    path=output_path
                )

        else:

            page.screenshot(
                path=output_path,
                full_page=False
            )

        browser.close()

    return output_path