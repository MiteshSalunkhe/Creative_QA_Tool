def validate_dimensions(
    design_width,
    design_height,
    site_width,
    site_height
):

    return {
        "match":
            design_width == site_width
            and
            design_height == site_height,

        "expected":
            f"{design_width}x{design_height}",

        "actual":
            f"{site_width}x{site_height}"
    }