import cv2
import numpy as np


def get_flame_area(frame):

    # convert to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # fire color ranges
    lower_fire1 = np.array([0,150,150])
    upper_fire1 = np.array([20,255,255])

    lower_fire2 = np.array([20,150,200])
    upper_fire2 = np.array([35,255,255])

    mask1 = cv2.inRange(hsv, lower_fire1, upper_fire1)
    mask2 = cv2.inRange(hsv, lower_fire2, upper_fire2)

    mask = cv2.bitwise_or(mask1, mask2)

    # remove noise
    kernel = np.ones((5,5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel)

    flame_area = cv2.countNonZero(mask)
    frame_area = frame.shape[0] * frame.shape[1]

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for cnt in contours:

        area = cv2.contourArea(cnt)

        # ignore very small regions
        if area < 300:
            continue

        perimeter = cv2.arcLength(cnt, True)

        if perimeter == 0:
            continue

        # circularity test (ignore sun / bulbs)
        circularity = 4 * 3.14 * area / (perimeter * perimeter)

        if circularity > 0.8:
            continue

        # bounding box
        x, y, w, h = cv2.boundingRect(cnt)

        # ignore wide objects
        if h < w:
            continue

        # ignore very large smooth regions (sunset sky)
        if area > 15000:
            continue

        # brightness variation check
        roi = frame[y:y+h, x:x+w]

        if roi.size == 0:
            continue

        std_dev = np.std(roi)

        # ignore stable bright objects (sun / screens)
        if std_dev < 25:
            continue

        # draw fire box
        cv2.rectangle(frame,(x,y),(x+w,y+h),(0,0,255),2)

        cv2.putText(frame,
                    "Fire",
                    (x,y-5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0,0,255),
                    2)

    return flame_area, frame_area