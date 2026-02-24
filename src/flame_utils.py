import cv2
import numpy as np

def get_flame_area(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return 0, 0

    h, w = img.shape[:2]
    frame_area = h * w

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Fire color range
    lower = np.array([0, 120, 120])
    upper = np.array([35, 255, 255])

    mask = cv2.inRange(hsv, lower, upper)

    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    flame_area = cv2.countNonZero(mask)

    return flame_area, frame_area