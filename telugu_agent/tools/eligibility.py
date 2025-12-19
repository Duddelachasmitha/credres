import json
import os

# Load schemes
DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'schemes.json')

def load_schemes():
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get('schemes', [])
    except Exception as e:
        print(f"Error loading schemes: {e}")
        return []

def check_eligibility(age=None, income=None, occupation=None, gender=None, caste=None):
    """
    Checks which schemes the user is eligible for based on their profile.
    Returns: List of scheme names and reasons for eligibility (in Telugu).
    """
    schemes = load_schemes()
    eligible_schemes = []
    
    # Normalization (simple for demo)
    if occupation: occupation = occupation.lower()
    if gender: gender = gender.lower()

    for scheme in schemes:
        criteria = scheme.get('eligibility', {})
        is_eligible = True
        
        # Age Check
        if 'min_age' in criteria and age is not None:
            if age < criteria['min_age']:
                is_eligible = False
        
        # Income Check
        if 'max_income' in criteria and income is not None:
            if income > criteria['max_income']:
                is_eligible = False
                
        # Occupation Check
        if 'occupation' in criteria and occupation:
            allowed = [o.lower() for o in criteria['occupation']]
            if "any" not in allowed and occupation not in allowed:
                # Basic fuzzy check for "farmer" vs "రైతు"
                if not any(o in occupation for o in allowed): 
                    is_eligible = False

        # Gender Check
        if 'gender' in criteria and gender:
            if criteria['gender'].lower() != gender:
                is_eligible = False
        
        if is_eligible:
            eligible_schemes.append(scheme)

    return eligible_schemes
