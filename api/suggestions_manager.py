import json
import os

SUGGESTIONS_FILE = "data/suggestions.json"

def init_suggestions():
    if not os.path.exists("data"):
        os.makedirs("data")
    
    if not os.path.exists(SUGGESTIONS_FILE):
        default_data = {
            "brand": ["Tata", "Ashok Leyland", "BharatBenz", "Mahindra", "Eicher"],
            "model": ["LPT 1613", "Signa 4825", "Blazo X 49", "Furio 14"],
            "location": ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Pune", "Hyderabad"]
        }
        with open(SUGGESTIONS_FILE, "w") as f:
            json.dump(default_data, f, indent=4)

def get_suggestions():
    init_suggestions()
    with open(SUGGESTIONS_FILE, "r") as f:
        return json.load(f)

def add_suggestions(truck_details):
    init_suggestions()
    data = get_suggestions()
    
    changed = False
    
    # 1. Brand
    if truck_details.brand not in data["brand"]:
        data["brand"].append(truck_details.brand)
        changed = True
        
    # 2. Model
    if truck_details.model not in data["model"]:
        data["model"].append(truck_details.model)
        changed = True
        
    # 3. Location
    if truck_details.location not in data["location"]:
        data["location"].append(truck_details.location)
        changed = True
        
    if changed:
        with open(SUGGESTIONS_FILE, "w") as f:
            json.dump(data, f, indent=4)
