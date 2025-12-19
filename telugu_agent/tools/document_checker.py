"""
Document Checker Tool
Helps verify required documents for government schemes.
"""
import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'schemes.json')


def get_document_guidance(document_name):
    """
    Get guidance on how to obtain a specific document.
    
    Args:
        document_name: Name of the document in Telugu
        
    Returns:
        Guidance string on how to obtain the document
    """
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        guidance = data.get('document_guidance', {})
        return guidance.get(document_name, "మీ సమీపంలోని మీసేవా కేంద్రంలో దరఖాస్తు చేయండి.")
    except Exception as e:
        return "మీ సమీపంలోని మీసేవా కేంద్రంలో దరఖాస్తు చేయండి."


def format_document_guidance(missing_docs):
    """
    Format guidance for all missing documents.
    
    Args:
        missing_docs: List of missing document names
        
    Returns:
        Formatted string with guidance for each document
    """
    if not missing_docs:
        return ""
    
    guidance_list = []
    for doc in missing_docs:
        guidance = get_document_guidance(doc)
        guidance_list.append(f"{doc}: {guidance}")
    
    return " || ".join(guidance_list)

def get_required_documents(schemes):
    """
    Extract all unique required documents from eligible schemes.
    
    Args:
        schemes: List of scheme dictionaries with 'documents' field
        
    Returns:
        List of unique document names
    """
    all_docs = []
    for scheme in schemes:
        if "documents" in scheme:
            all_docs.extend(scheme["documents"])
    
    # Remove duplicates while preserving order
    unique_docs = []
    for doc in all_docs:
        if doc not in unique_docs:
            unique_docs.append(doc)
    
    return unique_docs


def format_document_list(documents):
    """
    Format document list in Telugu for speech output.
    
    Args:
        documents: List of document names in Telugu
        
    Returns:
        Formatted string for TTS
    """
    if not documents:
        return ""
    
    if len(documents) == 1:
        return f"{documents[0]}"
    
    # Join with commas and 'మరియు' (and) for the last item
    doc_string = ", ".join(documents[:-1])
    doc_string += f" మరియు {documents[-1]}"
    
    return doc_string


def parse_document_response(user_input):
    """
    Parse yes/no confirmation from Telugu user input.
    
    Args:
        user_input: Telugu text from STT
        
    Returns:
        True if yes, False if no, None if unclear
    """
    user_input_lower = user_input.lower()
    
    # Yes patterns in Telugu
    yes_patterns = ["అవును", "ఉంది", "ఉన్నది", "ఉన్నాయి", "yes", "వుంది", "ఉన్నది", "ఉందండి"]
    for pattern in yes_patterns:
        if pattern in user_input_lower:
            return True
    
    # No patterns in Telugu
    no_patterns = ["కాదు", "లేదు", "లేవు", "no", "లేదండి"]
    for pattern in no_patterns:
        if pattern in user_input_lower:
            return False
    
    return None  # Unclear response


def parse_name_from_input(user_input):
    """
    Extract name from Telugu user input.
    Simple heuristic: look for patterns like "నా పేరు X" or just the name itself.
    
    Args:
        user_input: Telugu text from STT
        
    Returns:
        Extracted name or the full input if no pattern matched
    """
    # Remove common prefixes
    prefixes = ["నా పేరు", "నేను", "my name is", "i am"]
    
    cleaned_input = user_input.strip()
    
    for prefix in prefixes:
        if prefix in cleaned_input.lower():
            # Remove the prefix and return the rest
            parts = cleaned_input.split(prefix, 1)
            if len(parts) > 1:
                name = parts[1].strip()
                if name:
                    return name
    
    # If no pattern matched, return the whole input (assuming it's the name)
    return cleaned_input
