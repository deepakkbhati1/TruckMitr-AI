import locale

def format_inr(number):
    """Formats a number into Indian Rupee (INR) currency format."""
    try:
        # Custom formatting for INR as locale might not be set
        s, *d = str(int(number)).partition(".")
        r = ",".join([s[x-2:x] for x in range(-3, -len(s), -2)][::-1] + [s[-3:]])
        return "₹" + "".join(r).strip(",")
    except Exception:
        return f"₹{number:,}"

def get_price_range_str(min_p, max_p):
    """Returns a readable price range string in Lakhs (L)."""
    return f"{format_inr(min_p)} - {format_inr(max_p)}"

def get_condition_label(score):
    """Converts a 0-100 score to a qualitative label."""
    if score >= 85: return "Refurbished / Like New"
    if score >= 70: return "Good"
    if score >= 50: return "Average"
    if score >= 30: return "Poor"
    return "Salvage / Scrap"
