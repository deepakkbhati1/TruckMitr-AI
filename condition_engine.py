from utils.helpers import get_condition_label

class ConditionEngine:
    def calculate_score(self, truck_details, visual_analysis):
        """
        Combines metadata and visual analysis into a final condition score (0-100).
        """
        # 1. Age-based score (30%)
        # Assuming life of 15 years for a truck
        age = 2026 - truck_details.year
        age_score = max(0, 100 - (age * 7)) # -7% per year
        
        # 2. KM-based score (20%)
        # Assuming 1,000,000 KM is the end of life
        km_score = max(0, 100 - (truck_details.km_driven / 10000))
        
        # 3. Owner-based score (10%)
        owner_score = max(0, 100 - ((truck_details.owner_count - 1) * 15))
        
        # 4. Accident-History-based (10%)
        accident_score = 0 if truck_details.accident_history else 100
        
        # 5. Visual Damage score (30%)
        visual_score = 100 - visual_analysis['damage_score']
        
        # Weighted calculation
        final_score = (
            (age_score * 0.30) +
            (km_score * 0.20) +
            (owner_score * 0.10) +
            (accident_score * 0.10) +
            (visual_score * 0.30)
        )
        
        # Penalty for bad image quality
        if visual_analysis['image_quality_score'] < 50:
            final_score *= 0.9 # 10% penalty for uncertainty
            
        final_score = int(min(100, max(0, final_score)))
        
        return {
            "condition_score": final_score,
            "condition_label": get_condition_label(final_score),
            "breakdown": {
                "age_contribution": int(age_score),
                "visual_contribution": int(visual_score),
                "mechanical_contribution": int((km_score + owner_score)/2)
            }
        }
