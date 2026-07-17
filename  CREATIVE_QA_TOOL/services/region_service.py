def get_capture_mode(qa_type):

    if qa_type == "website":
        return "full"

    if qa_type == "banner":
        return "banner"

    if qa_type == "emailer":
        return "email"

    return "full"