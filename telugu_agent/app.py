import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import time
from agent.core import TeluguAgent
from voice.stt import listen_telugu
from voice.tts import speak_telugu
from colorama import init, Fore, Style

# Initialize Colorama
init(autoreset=True)

def main():
    print(Fore.CYAN + "================================================")
    print(Fore.CYAN + "   Telugu Voice-First Government Service Agent   ")
    print(Fore.CYAN + "================================================")
    
    agent = TeluguAgent()
    
    # Intial Greeting
    greeting = "నమస్కారం! నేను ప్రభుత్వ పథకాల సహాయకుడిని. నేను మీకు ఎలా సహాయపడగలను? (Namaste! How can I help?)"
    speak_telugu(greeting)
    
    while True:
        try:
            # 1. Listen
            print(Fore.YELLOW + "\nListening... (మాట్లాడండి)")
            user_text = listen_telugu()
            
            if user_text:
                # 2. Agent Reasoning & Action
                print(Fore.GREEN + "Thinking... (ఆలోచిస్తున్నాను)")
                response_text = agent.step(user_text)
                
                # 3. Speak Response
                if response_text:
                    speak_telugu(response_text)
                
                # Check for termination
                if agent.state == "END":
                    print(Fore.CYAN + "Ending conversation.")
                    break
            else:
                # Silence or Error handled by STT returning None
                pass
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(Fore.RED + f"Critical Error: {e}")
            break

if __name__ == "__main__":
    main()
