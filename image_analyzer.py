import os
import cv2
import numpy as np
import joblib
import torch
import torch.nn as nn
import random
from torchvision import models, transforms
from PIL import Image
from utils.image_utils import check_image_quality, get_edge_density

# Ensure 100% determinism for AI results
def set_seed(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

set_seed(42)

class ImageAnalyzer:
    def __init__(self):
        self.model_path_pkl = "models/condition_model.pkl"
        self.model_path_pth = "models/condition_resnet.pth"
        self.model = None
        self.pytorch_model = None
        self.model_loaded = False
        self.pytorch_loaded = False
        self._load_models()
        self.damage_keywords = ["scratches", "dent", "rust", "broken glass", "paint fade"]
        
        # Image transforms for PyTorch
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])

    def _load_models(self):
        # 1. Try loading PyTorch Model (Advanced)
        if os.path.exists(self.model_path_pth):
            try:
                # Initialize MobileNetV2 architecture
                self.pytorch_model = models.mobilenet_v2(pretrained=False)
                self.pytorch_model.classifier[1] = nn.Linear(self.pytorch_model.last_channel, 1)
                
                # Load weights
                state_dict = torch.load(self.model_path_pth, map_location=torch.device('cpu'))
                self.pytorch_model.load_state_dict(state_dict)
                self.pytorch_model.eval()
                self.pytorch_loaded = True
                self.model_loaded = True
                print(f"Advanced PyTorch model loaded from {self.model_path_pth}")
            except Exception as e:
                print(f"Error loading PyTorch model: {e}")

        # 2. Fallback to PKL Model (HOG/Edge based)
        if not self.pytorch_loaded and os.path.exists(self.model_path_pkl):
            try:
                self.model = joblib.load(self.model_path_pkl)
                self.model_loaded = True
                print(f"Condition model loaded from {self.model_path_pkl}")
            except Exception as e:
                print(f"Error loading PKL model: {e}")


    def extract_features(self, img):
        edge_density = get_edge_density(img)
        q_score, _, _ = check_image_quality(img)
        color_std = np.std(img)
        h, w, _ = img.shape
        aspect_ratio = w / h
        return [edge_density, q_score / 100.0, color_std / 128.0, aspect_ratio]

    def analyze_images(self, image_paths):
        """
        Processes multiple truck images and returns visual damage assessment.
        """
        results = []
        total_damage_score = 0
        total_quality_score = 0
        summary = []

        view_map = {
            "front": "Front View",
            "left": "Left Side",
            "right": "Right Side",
            "rear": "Rear View",
            "interior": "Interior/Dash"
        }

        for path in image_paths:
            img = cv2.imread(path)
            if img is None:
                continue

            q_score, is_usable, remarks = check_image_quality(img)
            
            if self.pytorch_loaded:
                # Use Advanced CNN model
                with torch.no_grad():
                    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                    input_tensor = self.transform(pil_img).unsqueeze(0)
                    condition_prediction = self.pytorch_model(input_tensor).item() * 100
                visual_damage = 100 - condition_prediction
            elif self.model_loaded:
                # Use ML model (RandomForest/HOG)
                features = self.extract_features(img)
                condition_prediction = self.model.predict([features])[0]
                visual_damage = 100 - condition_prediction
            else:
                # Fallback to heuristic
                edge_density = get_edge_density(img)
                visual_damage = min(100, max(0, (edge_density - 0.04) * 1000))
            
            # Identify view from filename
            filename = os.path.basename(path).lower()
            view_name = "External View"
            for key, val in view_map.items():
                if key in filename:
                    view_name = val
                    break

            results.append({
                "path": path,
                "view": view_name,
                "quality_score": q_score,
                "is_usable": is_usable,
                "damage_score": int(visual_damage),
                "remarks": remarks
            })
            
            total_damage_score += visual_damage
            total_quality_score += q_score
            
            if visual_damage > 30:
                summary.append(f"<strong>{view_name}:</strong> Potential exterior issue")
            elif visual_damage > 15:
                summary.append(f"<strong>{view_name}:</strong> Minor surface wear")

        avg_damage = int(total_damage_score / len(results)) if results else 0
        avg_quality = int(total_quality_score / len(results)) if results else 0
        
        if not summary:
            if avg_damage < 10: summary.append("Pristine exterior panels")
            elif avg_damage < 20: summary.append("Clean exterior with minor usage marks")
            else: summary.append("Noticeable exterior wear and tear")

        return {
            "damage_score": avg_damage,
            "image_quality_score": avg_quality,
            "damage_summary": list(set(summary)),
            "detailed_results": results
        }
