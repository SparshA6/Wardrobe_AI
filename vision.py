from ultralytics import YOLO
import cv2
import numpy as np
from sklearn.cluster import KMeans

model = YOLO("yolov8n.pt")

CLOTHING_MAP = {
    "shirt": "top",
    "t-shirt": "top",
    "top": "top",
    "pants": "bottom",
    "jeans": "bottom",
    "trousers": "bottom",
    "skirt": "bottom",
    "dress": "dress",
    "jacket": "top"
}

def classify_color(rgb):
    r, g, b = rgb
    if r > 200 and g > 200 and b > 200:
        return "white"
    if r < 60 and g < 60 and b < 60:
        return "black"
    if b > r and b > g:
        return "blue"
    if r > g and r > b:
        return "red"
    if g > r and g > b:
        return "green"
    return "neutral"


def extract_dominant_color(image, box):
    x1, y1, x2, y2 = map(int, box)
    crop = image[y1:y2, x1:x2]

    if crop.size == 0:
        return "unknown"

    crop = cv2.resize(crop, (50, 50))
    pixels = crop.reshape((-1, 3))

    kmeans = KMeans(n_clusters=3, n_init=5)
    kmeans.fit(pixels)

    dominant = kmeans.cluster_centers_[0]
    return classify_color(dominant)
def analyze_wardrobe(image_paths):
    wardrobe = {
        "tops": 0,
        "bottoms": 0,
        "dresses": 0,
        "colors": []
    }

    for path in image_paths:
        img = cv2.imread(path)
        results = model(img)

        for box in results[0].boxes:
            cls = int(box.cls)
            label = model.names[cls]

            if label in CLOTHING_MAP:
                category = CLOTHING_MAP[label]
                if category == "top":
                    wardrobe["tops"] += 1
                elif category == "bottom":
                    wardrobe["bottoms"] += 1
                elif category == "dress":
                    wardrobe["dresses"] += 1

                color = extract_dominant_color(img, box.xyxy[0])
                wardrobe["colors"].append(color)

    return wardrobe
