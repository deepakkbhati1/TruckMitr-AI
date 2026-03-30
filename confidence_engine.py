class ConfidenceEngine:
    def calculate_confidence(self, truck_details, visual_analysis, num_images):
        """
        Calculates a confidence score (0-100) for the valuation.
        """
        score = 0
        
        # 1. Detail completeness (30%)
        # In this Pydantic based system, details are mostly mandatory, but we can check values
        details_score = 100
        if truck_details.km_driven == 0: details_score -= 10
        if not truck_details.location: details_score -= 20
        score += details_score * 0.30
        
        # 2. Image Quantity (30%)
        # Ideal: 7 images (Front, Back, L, R, Interior, Tyres, Chassis)
        qty_score = min(100, (num_images / 7) * 100)
        score += qty_score * 0.30
        
        # 3. Image Quality (40%)
        quality_score = visual_analysis['image_quality_score']
        score += quality_score * 0.40
        
        return int(score)
