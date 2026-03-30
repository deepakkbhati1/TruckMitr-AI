import os
import cv2
import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from utils.image_utils import get_edge_density, check_image_quality

def extract_features(image_path):
    """
    Extracts features from an image for condition assessment.
    In a real-world scenario, this would be a CNN feature extractor.
    Here we use HOG/Edge-based features for demonstration.
    """
    img = cv2.imread(image_path)
    if img is None:
        return None
    
    # 1. Edge density (surrogates for scratches/dents)
    edge_density = get_edge_density(img)
    
    # 2. Quality score (surrogates for image clarity)
    q_score, _, _ = check_image_quality(img)
    
    # 3. Color variance (surrogates for paint fade/rust)
    color_std = np.std(img)
    
    # 4. Aspect ratio (surrogates for body shape distortion)
    h, w, _ = img.shape
    aspect_ratio = w / h
    
    return [edge_density, q_score / 100.0, color_std / 128.0, aspect_ratio]

def train_model(data_dir, output_path):
    print("Starting Training...")
    X = []
    y = [] # This would be human-labeled condition scores (0-100)
    
    # For demonstration, we'll traverse folders and assume some labeling or generate synthetic labels
    # In a real scenario, you'd have a CSV with mapping
    for session_id in os.listdir(data_dir):
        session_path = os.path.join(data_dir, session_id)
        if not os.path.isdir(session_path):
            continue
            
        for img_name in os.listdir(session_path):
            img_path = os.path.join(session_path, img_name)
            features = extract_features(img_path)
            if features:
                X.append(features)
                # Synthetic label: better looking images (high q_score, low edge density) get higher scores
                # Condition Score: 100 - (edge_density * 500)
                condition_label = max(0, min(100, 100 - (features[0] * 500)))
                y.append(condition_label)
    
    if not X:
        print("No training data found in uploads/. Using synthetic seed data.")
        # Seed data for a "base" model
        X = [[0.02, 0.9, 0.5, 1.3], [0.08, 0.8, 0.4, 1.3], [0.12, 0.6, 0.3, 1.3]]
        y = [95, 60, 30]

    X = np.array(X)
    y = np.array(y)
    
    model = RandomForestRegressor(n_estimators=100)
    model.fit(X, y)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    joblib.dump(model, output_path)
    print(f"Model trained and saved to {output_path}")

if __name__ == "__main__":
    UPLOAD_DIR = "uploads"
    MODEL_PATH = "models/condition_model.pkl"
    train_model(UPLOAD_DIR, MODEL_PATH)
