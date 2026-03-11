import cv2
import numpy as np

img = cv2.imread("dataset_split/val/fire/fire_130.jpg")

hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

lower_fire = np.array([0,100,100])
upper_fire = np.array([50,255,255])

mask = cv2.inRange(hsv, lower_fire, upper_fire)

cv2.imshow("image", img)
cv2.imshow("flame mask", mask)

cv2.waitKey(0)
cv2.destroyAllWindows()