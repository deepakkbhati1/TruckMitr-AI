import cv2
import numpy as np
from PIL import Image
import os

def load_image(image_path):
    """Loads an image using OpenCV."""
    return cv2.imread(image_path)

def resize_image(image, target_size=(640, 640)):
    """Resizes image to target size."""
    return cv2.resize(image, target_size)

def normalize_image(image):
    """Normalizes image pixel values."""
    return image / 255.0

def check_image_quality(image):
    """
    Checks for blur, brightness, and general usability.
    Returns: (quality_score, is_usable, remarks)
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Laplacian variance for blur detection
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    blur_score = min(100, max(0, laplacian_var / 5.0))
    
    # Brightness check
    avg_brightness = np.mean(gray)
    brightness_score = 100 - abs(127 - avg_brightness) * 100 / 127
    
    quality_score = int((blur_score + brightness_score) / 2)
    is_usable = quality_score > 30
    
    remarks = []
    if blur_score < 40: remarks.append("Blurry")
    if avg_brightness < 40: remarks.append("Too Dark")
    if avg_brightness > 220: remarks.append("Too Bright")
    
    return quality_score, is_usable, ", ".join(remarks) if remarks else "Clear"

def get_edge_density(image):
    """Calculates edge density to estimate scratches or damage."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
    return density
