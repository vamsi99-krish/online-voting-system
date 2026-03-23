import cv2
import numpy as np
from io import BytesIO
from PIL import Image
import base64
from django.core.files.base import ContentFile


def decode_base64_image(data_url):
    """Decode a base64 data URL into a PIL Image and raw bytes."""
    if ',' in data_url:
        data_url = data_url.split(',')[1]
    image_bytes = base64.b64decode(data_url)
    image = Image.open(BytesIO(image_bytes))
    return image, image_bytes


def detect_face(image_bytes):
    """Detect if there is a face in the given image bytes. Returns True/False."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return False
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
    return len(faces) > 0


def compare_faces(registered_image_path, verification_image_bytes, threshold=0.55):
    """
    Compare two face images using histogram comparison.
    Returns (match: bool, similarity: float).
    """
    # Load registered image
    reg_img = cv2.imread(registered_image_path)
    if reg_img is None:
        return False, 0.0

    # Decode verification image
    nparr = np.frombuffer(verification_image_bytes, np.uint8)
    ver_img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if ver_img is None:
        return False, 0.0

    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    # Extract face region from registered image
    gray_reg = cv2.cvtColor(reg_img, cv2.COLOR_BGR2GRAY)
    faces_reg = face_cascade.detectMultiScale(gray_reg, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
    if len(faces_reg) == 0:
        return False, 0.0
    x, y, w, h = faces_reg[0]
    face_reg = reg_img[y:y+h, x:x+w]

    # Extract face region from verification image
    gray_ver = cv2.cvtColor(ver_img, cv2.COLOR_BGR2GRAY)
    faces_ver = face_cascade.detectMultiScale(gray_ver, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
    if len(faces_ver) == 0:
        return False, 0.0
    x, y, w, h = faces_ver[0]
    face_ver = ver_img[y:y+h, x:x+w]

    # Resize both faces to same size
    size = (150, 150)
    face_reg = cv2.resize(face_reg, size)
    face_ver = cv2.resize(face_ver, size)

    # Convert to HSV for better histogram comparison
    hsv_reg = cv2.cvtColor(face_reg, cv2.COLOR_BGR2HSV)
    hsv_ver = cv2.cvtColor(face_ver, cv2.COLOR_BGR2HSV)

    # Calculate histograms
    hist_reg = cv2.calcHist([hsv_reg], [0, 1], None, [50, 60], [0, 180, 0, 256])
    hist_ver = cv2.calcHist([hsv_ver], [0, 1], None, [50, 60], [0, 180, 0, 256])

    # Normalize histograms
    cv2.normalize(hist_reg, hist_reg, 0, 1, cv2.NORM_MINMAX)
    cv2.normalize(hist_ver, hist_ver, 0, 1, cv2.NORM_MINMAX)

    # Compare using correlation method
    similarity = cv2.compareHist(hist_reg, hist_ver, cv2.HISTCMP_CORREL)

    return similarity >= threshold, round(similarity, 4)


def save_face_photo(base64_data):
    """Convert base64 face data into a Django ContentFile for saving."""
    if ',' in base64_data:
        base64_data = base64_data.split(',')[1]
    image_bytes = base64.b64decode(base64_data)
    return ContentFile(image_bytes, name='face.jpg')
