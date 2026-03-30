from utils.helpers import get_price_range_str

class ValuationEngine:
    def get_valuation(self, predicted_price, condition_score):
        """
        Derives fair market value, quick sale, and ranges from predicted base price.
        """
        # Base predicted price is the Fair Market Value
        fmv = int(predicted_price)
        
        # Quick Sale Value: usually 5-10% lower
        qsv = int(fmv * 0.92)
        
        # Price Range
        # Uncertainty is higher for lower condition scores
        spread = 0.10 + (max(0, 80 - condition_score) / 200) # 10% to 50% spread
        
        min_p = int(fmv * (1 - spread/2))
        max_p = int(fmv * (1 + spread/2))
        
        return {
            "fair_market_value": fmv,
            "quick_sale_price": qsv,
            "min_price": min_p,
            "max_price": max_p,
            "price_range": get_price_range_str(min_p, max_p)
        }
