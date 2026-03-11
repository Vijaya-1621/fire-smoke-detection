from camera_config import CAMERAS

def get_live_location(camera_id):

    camera = CAMERAS[camera_id]

    latitude = camera["lat"]
    longitude = camera["lon"]
    city = camera["city"]

    return latitude, longitude, city