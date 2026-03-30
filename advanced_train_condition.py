import os
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, models, transforms
from torch.utils.data import DataLoader, Dataset
from PIL import Image
import numpy as np

# 1. Define Dataset
class TruckImageDataset(Dataset):
    def __init__(self, root_dir, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.image_paths = []
        self.labels = []
        
        # Heuristic labeling for training on existing uploads
        # In real-world, this would come from a CSV mapping
        # Load Expert Labels if available
        self.expert_labels = {}
        labels_file = "training_data/manual_labels.csv"
        if os.path.exists(labels_file):
            import pandas as pd
            df_labels = pd.read_csv(labels_file)
            for _, row in df_labels.iterrows():
                self.expert_labels[row['session_id']] = row['expert_score'] / 100.0

        for session_id in os.listdir(root_dir):
            session_path = os.path.join(root_dir, session_id)
            if not os.path.isdir(session_path): continue
            
            # Use expert label if exists for this session, else default 0.7
            label = self.expert_labels.get(session_id, 0.7)
            
            for img_name in os.listdir(session_path):
                if img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    self.image_paths.append(os.path.join(session_path, img_name))
                    self.labels.append(label) 

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        img_path = self.image_paths[idx]
        image = Image.open(img_path).convert('RGB')
        if self.transform:
            image = self.transform(image)
        return image, torch.tensor(self.labels[idx], dtype=torch.float32)

# 2. Setup Model (Transfer Learning)
def train_model(data_dir, model_save_path):
    print(f"Initializing Transfer Learning on images in {data_dir}...")
    
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    dataset = TruckImageDataset(data_dir, transform=transform)
    if len(dataset) == 0:
        print("No images found for training. Model will stay at base pre-trained state.")
        # Create a dummy model and save
        model = models.mobilenet_v2(pretrained=True)
        model.classifier[1] = nn.Linear(model.last_channel, 1)
        torch.save(model.state_dict(), model_save_path)
        return

    loader = DataLoader(dataset, batch_size=4, shuffle=True)
    
    # Using MobileNetV2 for speed on CPU
    model = models.mobilenet_v2(pretrained=True)
    # Freeze backbone
    for param in model.parameters():
        param.requires_grad = False
        
    # Replace head for regression (score 0-1)
    model.classifier[1] = nn.Linear(model.last_channel, 1)
    
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.classifier.parameters(), lr=0.001)
    
    model.train()
    for epoch in range(3): # Short training for real-time demo
        running_loss = 0.0
        for inputs, labels in loader:
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs.squeeze(), labels)
            loss.backward()
            optimizer.step()
            running_loss += loss.item()
        print(f"Epoch {epoch+1}/3 - Loss: {running_loss/len(loader):.4f}")
        
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    torch.save(model.state_dict(), model_save_path)
    print(f"Advanced Model saved to {model_save_path}")

if __name__ == "__main__":
    UPLOAD_DIR = "uploads"
    MODEL_PATH = "models/condition_resnet.pth"
    train_model(UPLOAD_DIR, MODEL_PATH)
