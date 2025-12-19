import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'schemes.json')

def get_scheme_details(scheme_name_or_id):
    """
    Retrieves details for a specific scheme.
    """
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    schemes = data.get('schemes', [])
    
    for scheme in schemes:
        # Simple match by ID or Name substring
        if scheme_name_or_id.lower() in scheme['id'].lower() or scheme_name_or_id in scheme['name']:
            return f"పథకం: {scheme['name']}\nవివరాలు: {scheme['description']}\nప్రయోజనాలు: {scheme['benefits']}\nపత్రాలు: {', '.join(scheme['documents'])}"
            
    return "క్షమించండి, ఆ పథకం గురించి సమాచారం దొరకలేదు."  # Sorry, info not found

def get_all_scheme_names():
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    schemes = data.get('schemes', [])
    return [s['name'] for s in schemes]
