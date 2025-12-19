class ConversationMemory:
    def __init__(self):
        self.history = []
        self.user_profile = {
            "name": None,
            "age": None,
            "income": None,
            "occupation": None,
            "caste": None,
            "gender": None,
            "documents": {}  # Track document availability: {doc_name: True/False}
        }
        self.eligible_schemes = []  # Store eligible schemes for document verification
    
    def add_turn(self, user_input, agent_response):
        self.history.append({"user": user_input, "agent": agent_response})
    
    def update_profile(self, key, value):
        """
        Updates profile and checks for contradictions.
        Returns: (success, old_value) if contradiction found.
        """
        old_value = self.user_profile.get(key)
        
        # Simple contradiction check (if value changes significantly)
        if old_value is not None and old_value != value:
            # For demo: specific logic for numerical shifts
            return False, old_value
            
        self.user_profile[key] = value
        return True, None
    
    def get_missing_fields(self):
        """Returns list of required fields that are still None."""
        # For this demo, we assume Name, Age and Income are mandatory for most schemes
        missing = []
        if self.user_profile["name"] is None: missing.append("name")
        if self.user_profile["age"] is None: missing.append("age")
        if self.user_profile["income"] is None: missing.append("income")
        return missing
    
    def get_missing_documents(self):
        """Returns list of documents that are marked as unavailable (False)."""
        missing = []
        for doc, available in self.user_profile["documents"].items():
            if not available:
                missing.append(doc)
        return missing

    def clear(self):
        self.__init__()
