import cv2
import numpy as np
import os
import HandTrackingModule as htm
import keyboard
import pygame
import time
import google.generativeai as genai
from PIL import Image
import pyautogui

recognized_text = ""
canvas_history = []

# Configure Gemini API
GEMINI_API_KEY = "AIzaSyDqX1f-rpLOBRLbWKlw-s3VQ7sPEenlKCw"
genai.configure(api_key=GEMINI_API_KEY)
model_gemini = genai.GenerativeModel('models/gemini-2.5-flash')

last_request_time = 0
MIN_REQUEST_INTERVAL = 4

def recognize_with_gemini(image_array, recognition_mode="alphabet"):
    """Use Gemini Vision with different modes"""
    global last_request_time
    
    try:
        time_since_last = time.time() - last_request_time
        if time_since_last < MIN_REQUEST_INTERVAL:
            wait_time = MIN_REQUEST_INTERVAL - time_since_last
            print(f"⏳ Waiting {wait_time:.1f}s...")
            time.sleep(wait_time)
        
        pil_img = Image.fromarray(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))
        
        if recognition_mode == "alphabet":
            prompt = "Recognize this handwritten character. Reply with ONE letter only."
        elif recognition_mode == "number":
            prompt = "Recognize this handwritten number. Reply with the full number."
        else:
            prompt = "Recognize this handwritten word. Reply ONLY the word."

        response = model_gemini.generate_content([prompt, pil_img])
        last_request_time = time.time()
        
        result = response.text.strip().lower()
        return result if result else "?"
        
    except Exception as e:
        print(f"❌ Gemini Error: {str(e)[:80]}")
        return "?"

def type_to_notepad(text):
    try:
        pyautogui.write(text, interval=0.05)
    except:
        pass

def run_painter_loop():
    global recognized_text, canvas_history

    # Colors
    WHITE = (255,255,255)
    BLACK = (0,0,0)
    RED = (0,0,255)
    BLUE = (255,0,0)
    YELLOW = (0,255,255)
    GREEN = (0,255,0)

    drawColor = RED

    # *** GET ACTUAL SCREEN RESOLUTION ***
    screen_info = pyautogui.size()
    DISPLAY_WIDTH = screen_info.width
    DISPLAY_HEIGHT = screen_info.height
    print(f"🖥️ Display: {DISPLAY_WIDTH}x{DISPLAY_HEIGHT}")

    # Camera setup
    cap = cv2.VideoCapture(0)
    cap.set(3, 1280)
    cap.set(4, 720)

    ret, test_frame = cap.read()
    if ret:
        cam_height, cam_width = test_frame.shape[:2]
        print(f"📸 Camera: {cam_width}x{cam_height}")
    else:
        cam_width, cam_height = 640, 480

    # Canvas matching screen size
    imgCanvas = np.zeros((DISPLAY_HEIGHT, DISPLAY_WIDTH, 3), np.uint8)

    # Pygame (hidden)
    pygame.init()
    DISPLAYSURF = pygame.display.set_mode((DISPLAY_WIDTH, DISPLAY_HEIGHT), flags=pygame.HIDDEN)

    # Variables
    number_xcord = []
    number_ycord = []
    detector = htm.handDetector(detectionCon=0.65, trackCon=0.5)
    xp, yp = 0, 0
    brushThickness = 25
    recognition_mode = "alphabet"
    MOVEMENT_THRESHOLD = 10

    # *** BORDERLESS FULLSCREEN WINDOW ***
    cv2.namedWindow('Air Writing', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('Air Writing', DISPLAY_WIDTH, DISPLAY_HEIGHT)
    cv2.setWindowProperty('Air Writing', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    cv2.moveWindow('Air Writing', 0, 0)

    print("🚀 Ready | ✍️ Draw & SHIFT to recognize | Q to quit")

    while True:
        success, img = cap.read()
        if not success: 
            break

        img = cv2.flip(img, 1)
        img = detector.findHands(img)
        lmList = detector.findPosition(img, draw=False)

        # *** STRETCH IMAGE TO FILL ENTIRE SCREEN (no grey bars) ***
        img = cv2.resize(img, (DISPLAY_WIDTH, DISPLAY_HEIGHT), interpolation=cv2.INTER_LINEAR)

        # *** Scale hand landmarks to screen coordinates ***
        if lmList:
            scale_x = DISPLAY_WIDTH / cam_width
            scale_y = DISPLAY_HEIGHT / cam_height
            lmList = [[idx, int(x * scale_x), int(y * scale_y)] for idx, x, y in lmList]

        # ---------------- UI ----------------
        cv2.rectangle(img, (10, 10), (400, 200), (40, 40, 40), -1)
        cv2.putText(img, "AIR WRITING + GESTURES", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.putText(img, f"Mode: {recognition_mode.upper()}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, GREEN, 2)
        cv2.putText(img, f"Gestures: OFF", (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        cv2.putText(img, f"Scroll: MEDIUM", (20, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.5, YELLOW, 2)
        cv2.putText(img, f"Undo: {len(canvas_history)}", (20, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.putText(img, "Index UP=Draw | DOWN=Move", (20, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.4, WHITE, 1)

        # -------- RECOGNIZED TEXT BOX --------
        cv2.rectangle(img, (DISPLAY_WIDTH - 450, 10), (DISPLAY_WIDTH - 10, 120), (40, 40, 40), -1)
        cv2.rectangle(img, (DISPLAY_WIDTH - 450, 10), (DISPLAY_WIDTH - 10, 120), GREEN, 2)
        cv2.putText(img, "RECOGNIZED TEXT:", (DISPLAY_WIDTH - 440, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        text_display = recognized_text[-30:] if len(recognized_text) > 30 else recognized_text
        cv2.putText(img, f"{text_display}", (DISPLAY_WIDTH - 440, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, WHITE, 2)
        cv2.putText(img, f"Chars: {len(recognized_text)}", (DISPLAY_WIDTH - 440, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        # Bottom instructions
        cv2.rectangle(img, (10, DISPLAY_HEIGHT - 80), (DISPLAY_WIDTH - 10, DISPLAY_HEIGHT - 10), (40, 40, 40), -1)
        cv2.putText(img, "A=Alphabet | N=Number | W=Word | SHIFT=Recognize | CTRL=Undo | 5=Clear", 
                    (20, DISPLAY_HEIGHT - 55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, YELLOW, 1)
        cv2.putText(img, "G=Gestures | 1=SlowScroll | 2=MediumScroll | 3=FastScroll | SPACE=Space | BACKSPACE=Del", 
                    (20, DISPLAY_HEIGHT - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

        # ---------------- KEYBOARD SHORTCUTS ----------------
        if keyboard.is_pressed('a'): 
            recognition_mode = "alphabet"
            time.sleep(0.2)
        if keyboard.is_pressed('n'): 
            recognition_mode = "number"
            time.sleep(0.2)
        if keyboard.is_pressed('w'): 
            recognition_mode = "word"
            time.sleep(0.2)

        if keyboard.is_pressed('space'):
            recognized_text += " "
            pyautogui.press('space')
            time.sleep(0.2)

        if keyboard.is_pressed('backspace'):
            if recognized_text:
                recognized_text = recognized_text[:-1]
                pyautogui.press('backspace')
            time.sleep(0.2)

        if keyboard.is_pressed('ctrl'):
            if canvas_history:
                imgCanvas = canvas_history.pop().copy()
            time.sleep(0.2)

        if keyboard.is_pressed('5'):
            imgCanvas = np.zeros((DISPLAY_HEIGHT, DISPLAY_WIDTH, 3), np.uint8)
            number_xcord, number_ycord = [], []
            time.sleep(0.2)

        # ---------------- DRAW LOGIC ----------------
        if lmList:
            fingers = detector.fingersUp()
            x1, y1 = lmList[8][1:]

            if fingers[1] == 1 and fingers[2] == 0:
                cv2.circle(img, (x1, y1), 15, drawColor, cv2.FILLED)

                if xp == 0:
                    xp, yp = x1, y1

                movement = np.hypot(x1 - xp, y1 - yp)

                if movement > MOVEMENT_THRESHOLD:
                    number_xcord.append(x1)
                    number_ycord.append(y1)

                    cv2.line(img, (xp, yp), (x1, y1), drawColor, brushThickness)
                    cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, brushThickness)
                    pygame.draw.line(DISPLAYSURF, WHITE, (xp, yp), (x1, y1), brushThickness)

                    xp, yp = x1, y1
            else:
                xp, yp = 0, 0

        # ---------------- RECOGNITION (SHIFT) ----------------
        if keyboard.is_pressed('shift') and len(number_xcord) > 6:
            x_min = max(min(number_xcord) - 15, 0)
            x_max = min(max(number_xcord) + 15, DISPLAY_WIDTH)
            y_min = max(min(number_ycord) - 15, 0)
            y_max = min(max(number_ycord) + 15, DISPLAY_HEIGHT)

            char = imgCanvas[y_min:y_max, x_min:x_max]
            
            if char.size > 0:
                result = recognize_with_gemini(char, recognition_mode)

                if result != "?":
                    recognized_text += result
                    type_to_notepad(result)
                    print(f"✔ Recognized: {result}")
                else:
                    print("❌ Unclear - try again")

            canvas_history.append(imgCanvas.copy())
            imgCanvas = np.zeros((DISPLAY_HEIGHT, DISPLAY_WIDTH, 3), np.uint8)
            pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, DISPLAY_WIDTH, DISPLAY_HEIGHT))
            number_xcord, number_ycord = [], []
            xp, yp = 0, 0
            time.sleep(0.6)

        # ---------------- RENDER ----------------
        imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
        _, inv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
        img = cv2.bitwise_and(img, cv2.cvtColor(inv, cv2.COLOR_GRAY2BGR))
        img = cv2.bitwise_or(img, imgCanvas)

        # *** DISPLAY FULLSCREEN ***
        cv2.imshow('Air Writing', img)
        pygame.display.update()
        
        # *** EXIT ***
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
        yield img, lmList, cap, detector

    # *** CLEANUP ***
    cap.release()
    cv2.destroyAllWindows()
    pygame.quit()
















 