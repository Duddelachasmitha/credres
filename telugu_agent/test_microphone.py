"""
Microphone Test Script for Telugu Voice Recognition
Run this to verify your microphone is working properly.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from voice.stt import test_microphone, listen_telugu

def main():
    print("\n" + "="*60)
    print("  TELUGU SPEECH RECOGNITION - MICROPHONE TEST")
    print("="*60)
    
    # Test microphone
    success = test_microphone()
    
    if success:
        print("\n" + "="*60)
        print("✅ Your microphone is ready for the Telugu Voice Agent!")
        print("="*60)
        
        # Ask if user wants to test again
        print("\n🔄 Want to test again? (y/n)")
        choice = input("> ").strip().lower()
        if choice == 'y':
            print("\nTesting again...")
            listen_telugu(retry_on_silence=True, max_retries=2)
    else:
        print("\n" + "="*60)
        print("❌ Microphone test failed. Please check:")
        print("   1. Microphone is connected")
        print("   2. Microphone permissions are granted")
        print("   3. Internet connection is working")
        print("="*60)

if __name__ == "__main__":
    main()
