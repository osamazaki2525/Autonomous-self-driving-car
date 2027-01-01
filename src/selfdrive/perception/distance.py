"""Distance from apparent size (pinhole camera model)."""

SIGN_WIDTH_CM = 10.0
FOCAL_LENGTH_PX = 320.0  # calibrate for your camera and resolution


def distance_cm(pixel_width, real_width_cm=SIGN_WIDTH_CM, focal_px=FOCAL_LENGTH_PX) -> float:
    if pixel_width <= 0:
        raise ValueError("pixel_width must be positive")
    return real_width_cm * focal_px / pixel_width


def calibrate_focal_length(pixel_width, known_distance_cm, real_width_cm=SIGN_WIDTH_CM) -> float:
    return pixel_width * known_distance_cm / real_width_cm
