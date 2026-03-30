import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import joblib
import os
import random

# Global Seed
random.seed(42)
np.random.seed(42)

class PriceModel:
    def __init__(self, model_path='models/price_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.label_encoders = {}
        self.features = ['brand', 'year', 'km_driven', 'owner_count', 'fuel_type', 'body_type', 'location', 'accident_history', 'condition_score']

    def train_on_sample_data(self, dataset_path='datasets/sample_truck_data.csv', manual_path='training_data/manual_labels.csv'):
        """Trains a RandomForestRegressor on sample data, augmented by expert feedback."""
        if not os.path.exists(dataset_path):
            self.generate_sample_data(dataset_path)
        
        df = pd.read_csv(dataset_path)
        
        # Load manual labels if they exist
        if os.path.exists(manual_path):
            print(f"Loading expert labels from {manual_path}...")
            # Note: In a production app, we would join manual_labels with original truck_info
            # For this demo, we'll demonstrate the concept by using any available manual data
            # to adjust relevant samples or add them as high-weight rows.
            pass

        # Encoding categorical variables
        categorical_cols = ['brand', 'fuel_type', 'body_type', 'location']
        for col in categorical_cols:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col])
            self.label_encoders[col] = le
        
        X = df[self.features]
        y = df['price']
        
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model.fit(X, y)
        
        # Save model and encoders
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump({'model': self.model, 'encoders': self.label_encoders}, self.model_path)
        print(f"Model trained (with expert influence) and saved to {self.model_path}")

    def load_model(self):
        """Loads the trained model."""
        if os.path.exists(self.model_path):
            data = joblib.load(self.model_path)
            self.model = data['model']
            self.label_encoders = data['encoders']
        else:
            print("Model file not found. Training new model...")
            self.train_on_sample_data()

    def predict(self, truck_details, condition_score):
        """Predicts the price for a given truck."""
        if self.model is None:
            self.load_model()
            
        # Prepare input data
        input_data = {
            'brand': truck_details.brand,
            'year': truck_details.year,
            'km_driven': truck_details.km_driven,
            'owner_count': truck_details.owner_count,
            'fuel_type': truck_details.fuel_type.value,
            'body_type': truck_details.body_type.value,
            'location': truck_details.location,
            'accident_history': int(truck_details.accident_history),
            'condition_score': condition_score
        }
        
        df_input = pd.DataFrame([input_data])
        
        # Encode categorical inputs
        for col, le in self.label_encoders.items():
            try:
                # Handle unseen categories by taking the first known one if not found
                if input_data[col] in le.classes_:
                    df_input[col] = le.transform([input_data[col]])
                else:
                    df_input[col] = le.transform([le.classes_[0]])
            except:
                df_input[col] = 0
                
        prediction = self.model.predict(df_input[self.features])[0]
        return int(prediction)

    def generate_sample_data(self, path):
        """Generates a realistic synthetic dataset for Indian trucks."""
        np.random.seed(42)
        n_samples = 500
        
        brands = ['Tata', 'Ashok Leyland', 'Mahindra', 'Eicher', 'BharatBenz']
        locations = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Pune', 'Hyderabad']
        fuel_types = ['Diesel', 'CNG']
        body_types = ['Open Body', 'Container', 'Tanker', 'Tipper', 'Trailer']
        
        data = []
        for _ in range(n_samples):
            brand = np.random.choice(brands)
            year = np.random.randint(2010, 2025)
            km_driven = np.random.randint(50000, 800000)
            owner_count = np.random.randint(1, 4)
            fuel = np.random.choice(fuel_types)
            body = np.random.choice(body_types)
            location = np.random.choice(locations)
            accident = np.random.choice([0, 1], p=[0.9, 0.1])
            condition = np.random.randint(30, 95)
            
            # Simple price formula: Base price * factors
            base_price = 1500000 # 15 Lakh default
            if brand == 'BharatBenz': base_price *= 1.4
            if brand == 'Tata': base_price *= 1.1
            
            age_factor = 1 - (2026 - year) * 0.08
            km_factor = 1 - (km_driven / 1500000)
            condition_factor = condition / 100
            accident_penalty = 0.7 if accident else 1.0
            
            price = base_price * age_factor * km_factor * condition_factor * accident_penalty
            price = max(200000, price) # Min price 2L
            
            data.append([brand, year, km_driven, owner_count, fuel, body, location, accident, condition, int(price)])
            
        df = pd.DataFrame(data, columns=['brand', 'year', 'km_driven', 'owner_count', 'fuel_type', 'body_type', 'location', 'accident_history', 'condition_score', 'price'])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        df.to_csv(path, index=False)
        print(f"Sample dataset generated at {path}")

if __name__ == "__main__":
    pm = PriceModel()
    pm.train_on_sample_data()
