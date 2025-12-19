from gtts import gTTS
import os
import pygame
import time

def speak_telugu(text):
    """
    Converts Telugu text to speech and plays it.
    """
    if not text:
        return

    print(f"🤖 Agent: {text}")
    
    try:
        # Generate audio
        tts = gTTS(text=text, lang='te', slow=False)
        filename = f"temp_output_{int(time.time())}.mp3"
        tts.save(filename)
        
        # Initialize mixer
        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        
        # Wait for playback to finish
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
        # Clean up
        pygame.mixer.quit()
        try:
            os.remove(filename)
        except:
            pass
            
    except Exception as e:
        print(f"❌ TTS Error: {e}")
