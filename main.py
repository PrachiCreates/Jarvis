import cv2
import mediapipe as mp
import threading
import queue
import subprocess
import speech_recognition as sr
import win32com.client
import ollama
from ddgs import DDGS

# Initialization
speaker = win32com.client.Dispatch("SAPI.SpVoice")

messages = [
    {
        "role": "system",
        "content": "You are Jarvis, a helpful personal AI assistant. Give simple, clear and friendly answers."
    }
]

gesture_queue = queue.Queue()
stop_camera = threading.Event()


# Text to Speech
def speak(text):
    print("\nJARVIS:", text)
    try:
        speaker.Speak(str(text))
    except Exception as e:
        print("Speech Error:", e)


# Voice Recognition
def listen():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("\nListening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)

            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=10
            )

        text = recognizer.recognize_google(audio)
        print("YOU:", text)
        return text.lower().strip()

    except sr.WaitTimeoutError:
        return ""

    except sr.UnknownValueError:
        print("Could not understand audio.")
        return ""

    except sr.RequestError:
        speak("Internet connection problem.")
        return ""

    except Exception as e:
        print("Microphone Error:", e)
        return ""


# AI Response
def ask_jarvis(question):
    print("\nProcessing your question...")

    messages.append({
        "role": "user",
        "content": question
    })

    try:
        response = ollama.chat(
            model="qwen2.5:3b",
            messages=messages
        )

        answer = response["message"]["content"]

        messages.append({
            "role": "assistant",
            "content": answer
        })

        print("\nAI RESPONSE:", answer)
        return answer

    except Exception as e:
        print("AI ERROR:", e)
        messages.pop()
        return "Sorry, I am unable to generate an answer right now."


# Open Applications
def open_application(command):

    if "notepad" in command:
        subprocess.Popen("notepad.exe")
        speak("Opening Notepad.")

    elif "calculator" in command:
        subprocess.Popen("calc.exe")
        speak("Opening Calculator.")

    elif "paint" in command:
        subprocess.Popen("mspaint.exe")
        speak("Opening Paint.")

    elif "chrome" in command:
        subprocess.Popen("cmd /c start chrome", shell=True)
        speak("Opening Chrome.")

    else:
        return False

    return True


# Web Search
def search_web(query):
    speak("Searching the internet.")

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))

        if not results:
            speak("Sorry, no search results found.")
            return

        for i, result in enumerate(results, start=1):

            title = result.get("title") or "No title"
            description = result.get("body") or "No description"
            link = result.get("href") or "No link"

            print("\nResult:", i)
            print("Title:", title)
            print("Description:", description)
            print("Link:", link)
            print("-" * 50)

            if i <= 2:
                speak(f"Result {i}. {title}. {description[:250]}")

        speak("That is all I found.")

    except Exception as e:
        print("Search Error:", e)
        speak("Sorry, web search is not working right now.")


# Gesture Detection
def detect_gesture(hand):

    landmarks = hand.landmark

    fingers = []

    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]

    for tip, pip in zip(tips, pips):
        fingers.append(landmarks[tip].y < landmarks[pip].y)

    thumb_up = landmarks[4].y < landmarks[3].y

    if thumb_up and sum(fingers) == 0:
        return "Thumbs Up"

    thumb = landmarks[4].x < landmarks[3].x

    if all(fingers) and thumb:
        return "Open Palm"

    elif sum(fingers) == 2 and fingers[0] and fingers[1]:
        return "Two Fingers"

    elif sum(fingers) == 0:
        return "Fist"

    return "Unknown"


# Camera Recognition
def camera_recognition():

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Camera could not be opened.")
        return

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )

    last_gesture = "None"

    try:
        while not stop_camera.is_set():

            success, frame = camera.read()

            if not success:
                break

            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            results = hands.process(rgb)

            if results.multi_hand_landmarks:

                for hand in results.multi_hand_landmarks:

                    mp_draw.draw_landmarks(
                        frame,
                        hand,
                        mp_hands.HAND_CONNECTIONS
                    )

                    gesture = detect_gesture(hand)

                    if gesture != last_gesture:

                        if gesture != "Unknown":
                            gesture_queue.put(gesture)

                        last_gesture = gesture

                    cv2.putText(
                        frame,
                        gesture,
                        (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2
                    )

            else:
                last_gesture = "None"

            cv2.imshow("Jarvis Gesture Recognition", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                stop_camera.set()
                break

    finally:
        camera.release()
        hands.close()
        cv2.destroyAllWindows()


# Handle Gestures
def handle_gesture(gesture):

    print("Gesture:", gesture)

    if gesture == "Open Palm":
        speak("Hello! How can I help you?")

    elif gesture == "Two Fingers":
        speak("Opening Calculator.")
        subprocess.Popen("calc.exe")

    elif gesture == "Fist":
        speak("Gesture recognized.")

    elif gesture == "Thumbs Up":
        speak("Great! That's a positive response.")


# Main Program
def main():

    speak("Hello! I am Jarvis. How can I help you?")

    camera_thread = threading.Thread(
        target=camera_recognition,
        daemon=True
    )

    camera_thread.start()

    speak("Jarvis is ready. You can ask me anything.")

    try:

        while True:

            command = listen()

            while not gesture_queue.empty():
                gesture = gesture_queue.get()
                handle_gesture(gesture)

            if not command:
                continue

            print("Recognized command:", command)

            if any(word in command for word in ["exit", "stop", "goodbye"]):
                speak("Goodbye! Shutting down.")
                break

            # Remove wake word if present
            if "jarvis" in command:
                command = command.replace("jarvis", "").strip()

            if not command:
                speak("Yes, how can I help you?")
                continue

            print("Processing question:", command)

            # Web Search
            if "search" in command or "google" in command:

                query = command.replace("search for", "")
                query = query.replace("search", "")
                query = query.replace("google", "")
                query = query.strip()

                if query:
                    search_web(query)
                else:
                    speak("What would you like me to search for?")

                continue

            # Open Applications
            if open_application(command):
                continue

            # AI Response
            speak("Let me think.")

            answer = ask_jarvis(command)

            speak(answer)

    except KeyboardInterrupt:
        print("Jarvis stopped.")

    finally:
        stop_camera.set()

        if camera_thread.is_alive():
            camera_thread.join(timeout=3)

        print("Jarvis shutdown complete.")


if __name__ == "__main__":
    main()