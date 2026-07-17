from psd_tools import PSDImage


def extract_psd_info(psd_path):

    try:

        psd = PSDImage.open(psd_path)

        return {
            "width": psd.width,
            "height": psd.height,
            "layers": len(list(psd))
        }

    except Exception as e:

        print(
            "PSD Info Error:",
            str(e)
        )

        return None


def convert_psd_to_png(
    psd_path,
    output_path
):

    try:

        psd = PSDImage.open(
            psd_path
        )

        image = psd.composite()

        image.save(
            output_path
        )

        return output_path

    except Exception as e:

        print(
            "PSD Conversion Error:",
            str(e)
        )

        return None