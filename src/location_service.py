from camera_config import CAMERA

def get_live_location():

    latitude = CAMERA["lat"]
    longitude = CAMERA["lon"]
    city = CAMERA["city"]
    emails = CAMERA["emails"]

    return latitude, longitude, city, emails