import re
from agent.memory import ConversationMemory
from tools.eligibility import check_eligibility
from tools.retriever import get_scheme_details, get_all_scheme_names
from tools.document_checker import (
    get_required_documents,
    format_document_list,
    parse_document_response,
    parse_name_from_input,
    format_document_guidance
)

class TeluguAgent:
    def __init__(self):
        self.memory = ConversationMemory()
        self.state = "START"
        self.current_doc_index = 0  # Track which document we're asking about
        self.documents_to_verify = []  # List of documents to verify
        
    def step(self, user_input):
        """
        Main Agent Loop Step.
        Args:
            user_input (str): The Telugu text from STT.
        Returns:
            str: The Telugu response to speak.
        """
        if not user_input:
            return "క్షమించండి, మీరు చెప్పింది నాకు వినిపించలేదు. దయచేసి మళ్ళీ చెప్పండి."  # Sorry, I didn't hear

        # 1. Update Memory / Intent Classification (Simple Keyword Matching for Demo)
        # In a generic LLM agent, this would be an API call. Here we implement a "Symbolic" agent.
        
        # Check for Exit
        if any(word in user_input for word in ["వద్దు", "ముగించు", "బై", "వెళ్ళొస్తా"]):
            self.state = "END"
            return "ధన్యవాదాలు. మీకు మరిన్ని వివరాలు కావాలంటే ఎప్పుడైనా అడగవచ్చు."  # Thank you. Bye

        # 2. State Machine
        response = ""
        
        if self.state == "START":
            # Initial greeting handled outside or implicitly
            # Check intent
            if "పథకం" in user_input or "apply" in user_input.lower():
                self.state = "COLLECT_NAME"
                response = "తప్పకుండా. ప్రభుత్వ పథకాలకు దరఖాస్తు చేయడంలో మీకు సహాయం చేస్తాను. మొదట మీ పేరు చెప్పండి?"
            else:
                response = "నమస్కారం, నేను ప్రభుత్వ పథకాల సహాయకుడిని. నేను మీకు ఎలా సహాయపడగలను?"
        
        elif self.state == "COLLECT_NAME":
            # Extract and store name
            name = parse_name_from_input(user_input)
            if name:
                self.memory.update_profile("name", name)
                user_name = self.memory.user_profile["name"]
                self.state = "COLLECT_INFO"
                response = f"ధన్యవాదాలు {user_name} గారు. ఇప్పుడు దయచేసి మీ వయస్సు చెప్పండి?"
            else:
                response = "క్షమించండి, మీ పేరు స్పష్టంగా వినిపించలేదు. దయచేసి మళ్ళీ చెప్పండి?"

        elif self.state == "COLLECT_INFO":
            # Attempt to extract entities
            self._extract_entities(user_input)
            
            # Check for contradictions handled in _extract not here specifically for simplicity, 
            # but memory Update would trigger it in a real robust impl.
            
            missing = self.memory.get_missing_fields()
            
            if "name" in missing:
                response = "మీ పేరు చెప్పండి?"
            elif "age" in missing:
                response = "మీ వయస్సు ఎంత?"
            elif "income" in missing:
                response = "మీ వార్షిక ఆదాయం ఎంత?"
            else:
                # All info collected, move to eligibility
                self.state = "CHECK_ELIGIBILITY"
                return self.step("PROCESS_ELIGIBILITY") # Self-transition

        if self.state == "CHECK_ELIGIBILITY" or user_input == "PROCESS_ELIGIBILITY":
            # Call Tool
            schemes = check_eligibility(
                age=self.memory.user_profile["age"],
                income=self.memory.user_profile["income"],
                occupation=self.memory.user_profile["occupation"] or "any",
                gender=self.memory.user_profile["gender"]
            )
            
            if schemes:
                # Store eligible schemes in memory for document verification
                self.memory.eligible_schemes = schemes
                scheme_names = ", ".join([s["name"] for s in schemes])
                user_name = self.memory.user_profile["name"]
                response = f"{user_name} గారు, మీ వివరాల ఆధారంగా, మీరు ఈ పథకాలకు అర్హులు: {scheme_names}."
                
                # Start document verification
                self.state = "VERIFY_DOCUMENTS"
                self.documents_to_verify = get_required_documents(schemes)
                self.current_doc_index = 0
                
                if self.documents_to_verify:
                    doc_list = format_document_list(self.documents_to_verify)
                    response += f" ఈ పథకాలకు దరఖాస్తు చేయడానికి ఈ పత్రాలు అవసరం: {doc_list}. "
                    response += f"మీ వద్ద {self.documents_to_verify[0]} ఉందా?"
                else:
                    response += " మీరు దేని గురించి అయినా వివరాలు తెలుసుకోవాలనుకుంటున్నారా?"
                    self.state = "DISCUSS_SCHEME"
            else:
                response = "క్షమించండి, మీ ప్రస్తుత వివరాలతో ఏ ప్రభుత్వ పథకం సరిపోలడం లేదు."
                self.state = "START" # Reset

        elif self.state == "VERIFY_DOCUMENTS":
            # Parse yes/no response for current document
            has_doc = parse_document_response(user_input)
            
            if has_doc is None:
                # Unclear response
                response = f"క్షమించండి, స్పష్టంగా అర్థం కాలేదు. మీ వద్ద {self.documents_to_verify[self.current_doc_index]} ఉందా? అవును లేదా కాదు అని చెప్పండి."
            else:
                # Store document availability
                current_doc = self.documents_to_verify[self.current_doc_index]
                self.memory.user_profile["documents"][current_doc] = has_doc
                
                # Move to next document
                self.current_doc_index += 1
                
                if self.current_doc_index < len(self.documents_to_verify):
                    # Ask about next document
                    next_doc = self.documents_to_verify[self.current_doc_index]
                    response = f"మీ వద్ద {next_doc} ఉందా?"
                else:
                    # All documents verified
                    missing_docs = self.memory.get_missing_documents()
                    
                    if missing_docs:
                        missing_list = format_document_list(missing_docs)
                        doc_guidance = format_document_guidance(missing_docs)
                        response = f"మీకు ఈ పత్రాలు లేవు: {missing_list}. "
                        response += f"ఈ పత్రాలను ఎలా పొందాలో వివరాలు: {doc_guidance}. "
                        response += "దయచేసి ఈ పత్రాలను సేకరించి, తర్వాత దరఖాస్తు చేయండి. మీకు ఇంకా వివరాలు కావాలా?"
                    else:
                        response = "అద్భుతం! మీ వద్ద అన్ని అవసరమైన పత్రాలు ఉన్నాయి. మీరు దరఖాస్తు చేసుకోవచ్చు. "
                        response += "మీరు పథకాల గురించి మరిన్ని వివరాలు తెలుసుకోవాలనుకుంటున్నారా?"
                    
                    self.state = "DISCUSS_SCHEME"
        
        elif self.state == "DISCUSS_SCHEME":
            # Check if user asks for specific scheme details
            # Fuzzy matching with keywords
            scheme_keywords = {
                "రైతు బంధు": ["రైతు", "బంధు", "rythu", "bandhu", "farmer", "రైతుబంధు", "రైతులు"],
                "ఆసరా పెన్షన్": ["ఆసరా", "పెన్షన", "aasara", "pension", "వృద్ధ", "ఆసరాపెన్షన్", "పింఛన్"],
                "కల్యాణ లక్ష్మి": ["కల్యాణ", "లక్ష్మి", "kalyana", "lakshmi", "వివాహ", "కల్యాణలక్ష్మి", "కళ్యాణ", "వేదిక", "లక్ష్మీ"],
            }
            
            found = False
            matched_scheme = None
            user_input_lower = user_input.lower()
            
            # First try exact match
            all_names = get_all_scheme_names()
            for name in all_names:
                if name in user_input:
                    matched_scheme = name
                    found = True
                    break
            
            # If not found, try keyword match
            if not found:
                for scheme_name, keywords in scheme_keywords.items():
                    for keyword in keywords:
                        if keyword in user_input or keyword.lower() in user_input_lower:
                            matched_scheme = scheme_name
                            found = True
                            break
                    if found:
                        break
            
            if found and matched_scheme:
                details = get_scheme_details(matched_scheme)
                response = details
                print(f"[DEBUG] Matched scheme: {matched_scheme}")
            elif "ధన్యవాదాలు" in user_input or "థాంక్స్" in user_input:  # Thanks
                self.state = "END"
                response = "ధన్యవాదాలు. శుభదిినం!"
            elif any(word in user_input for word in ["వద్దు", "లేదు", "no", "కాదు"]):
                self.state = "END"
                response = "ధన్యవాదాలు. మీకు మరిన్ని వివరాలు కావాలంటే ఎప్పుడైనా అడగవచ్చు."
            else:
                # List available schemes to help user
                response = "మీరు ఏ పథకం గురించి తెలుసుకోవాలనుకుంటున్నారు? రైతు బంధు, ఆసరా పెన్షన్, లేదా కల్యాణ లక్ష్మి?"

        return response

    def _extract_entities(self, text):
        """
        Heuristic-based entity extraction for Telugu/Numbers.
        """
        # Telugu number word mappings
        telugu_numbers = {
            # Units
            "ఒకటి": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5,
            "ఆరు": 6, "ఏడు": 7, "ఎనిమిది": 8, "తొమ్మిది": 9, "పది": 10,
            "పదకొండు": 11, "పన్నెండు": 12, "పదమూడు": 13, "పద్నాలుగు": 14,
            "పదిహేను": 15, "పదహారు": 16, "పదిహేడు": 17, "పద్దెనిమిది": 18,
            "పందొమ్మిది": 19, "ఇరవై": 20, "ముప్పై": 30, "నలభై": 40, 
            "యాభై": 50, "అరవై": 60, "డెబ్బై": 70, "ఎనభై": 80, "తొంభై": 90,
            # Large units
            "వంద": 100, "నూరు": 100, "వెయ్యి": 1000, "వేయి": 1000,
            "లక్ష": 100000, "లక్షలు": 100000, "కోటి": 10000000,
        }
        
        # Look for digit-based numbers
        numbers = re.findall(r'\d+', text)
        print(f"[DEBUG] Input text: '{text}'")
        print(f"[DEBUG] Found digit numbers: {numbers}")
        print(f"[DEBUG] Current profile: age={self.memory.user_profile['age']}, income={self.memory.user_profile['income']}")
        
        # Also try to parse Telugu number words for income
        extracted_income = None
        text_lower = text.lower()
        
        # Check for "లక్ష" or "లక్షలు" patterns (e.g., "రెండు లక్షలు" = 2 lakhs)
        if "లక్ష" in text:
            # Look for preceding number word
            multiplier = 1
            for word, val in telugu_numbers.items():
                if word in text and val < 100:  # Only use small numbers as multipliers
                    multiplier = val
                    break
            extracted_income = multiplier * 100000
            print(f"[DEBUG] Parsed Telugu lakh income: {extracted_income}")
        elif "వేయి" in text or "వెయ్యి" in text:
            # Thousands
            multiplier = 1
            for word, val in telugu_numbers.items():
                if word in text and val < 100:
                    multiplier = val
                    break
            extracted_income = multiplier * 1000
            print(f"[DEBUG] Parsed Telugu thousand income: {extracted_income}")
        
        # Set income from Telugu words if found and not already set
        if extracted_income and self.memory.user_profile["income"] is None:
            success, old = self.memory.update_profile("income", extracted_income)
            print(f"[DEBUG] Set income from Telugu words to {extracted_income}, success={success}")
        
        for num in numbers:
            val = int(num)
            print(f"[DEBUG] Processing number: {val}")
            # Heuristic: Age usually < 120, Income usually >= 100
            if val < 120 and self.memory.user_profile["age"] is None:
                 success, old = self.memory.update_profile("age", val)
                 print(f"[DEBUG] Set age to {val}, success={success}")
            elif val >= 100 and self.memory.user_profile["income"] is None:
                 success, old = self.memory.update_profile("income", val)
                 print(f"[DEBUG] Set income to {val}, success={success}")

        # Keywords for occupation/caste could go here
        if "రైతు" in text or "farmer" in text.lower():
            self.memory.update_profile("occupation", "farmer")
