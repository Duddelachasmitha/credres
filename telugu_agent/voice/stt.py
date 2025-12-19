import speech_recognition as sr
import time

def listen_telugu(retry_on_silence=True, max_retries=3):
    """
    Listens to microphone input and converts it to Telugu text.
    Args:
        retry_on_silence: Whether to retry if silence is detected
        max_retries: Maximum number of retries on silence
    Returns:
        str: The recognized Telugu text, or None if failed.
    """
    recognizer = sr.Recognizer()
    
    # Configure recognizer for better accuracy
    recognizer.energy_threshold = 4000  # Adjust based on ambient noise
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8  # Seconds of silence to consider end of phrase
    
    retries = 0
    
    while retries < max_retries:
        with sr.Microphone() as source:
            print("🎤 వింటున్నాను... (Listening... Speak in Telugu)")
            
            # Adjust for ambient noise
            print("⚙️  Adjusting for ambient noise...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            
            try:
                # Listen for audio
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
                print("⏳ ప్రాసెస్ చేస్తున్నాను... (Processing...)")
                
                # Recognize speech using Google Speech Recognition
                text = recognizer.recognize_google(audio, language='te-IN')
                print(f"🗣️ User Said: {text}")
                return text
                
            except sr.WaitTimeoutError:
                print("❌ సమయం మించిపోయింది (Timeout).")
                retries += 1
                if retry_on_silence and retries < max_retries:
                    print(f"🔄 Retrying... ({retries}/{max_retries})")
                    continue
                return None
                
            except sr.UnknownValueError:
                print("❌ అర్థం కాలేదు (Could not understand).")
                retries += 1
                if retry_on_silence and retries < max_retries:
                    print(f"🔄 దయచేసి మళ్ళీ చెప్పండి... ({retries}/{max_retries})")
                    continue
                return None
                
            except sr.RequestError as e:
                print(f"❌ సర్వర్ లోపం (Server Error): {e}")
                print("⚠️  Check your internet connection.")
                return None
                
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                return None
    
    return None


def test_microphone():
    """
    Test function to verify microphone is working.
    """
    print("=" * 60)
    print("🎤 MICROPHONE TEST - Telugu Speech Recognition")
    print("=" * 60)
    
    recognizer = sr.Recognizer()
    
    # List all available microphones
    print("\n📋 Available Microphones:")
    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        print(f"   [{index}] {name}")
    
    print("\n🧪 Testing microphone input...")
    print("   Please say something in Telugu...")
    
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=2)
            print("   🎤 Listening...")
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)
            print("   ⏳ Processing...")
            
            # Try recognition
            text = recognizer.recognize_google(audio, language='te-IN')
            print(f"\n✅ SUCCESS! Recognized: {text}")
            print("   Your microphone is working correctly!")
            return True
            
    except sr.WaitTimeoutError:
        print("❌ Timeout - No speech detected")
        return False
    except sr.UnknownValueError:
        print("❌ Could not understand the audio")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    # Run test when this file is executed directly
    test_microphone()
