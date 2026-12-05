import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

import time
import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog
import tf_keras as keras

# --- [1. HARDWARE SETUP] Arduino കണക്ട് ചെയ്യാനുള്ള ഭാഗം ---
try:
    import serial
    # നിങ്ങളുടെ Arduino കണക്ട് ചെയ്തിരിക്കുന്ന പോർട്ട് നൽകുക (ഉദാ: 'COM3' അല്ലെങ്കിൽ 'COM4')
    arduino = serial.Serial('COM3', 9600, timeout=1)
    time.sleep(2)
    arduino_connected = True
    print("Hardware Connected: Arduino തയ്യാറാണ്!")
except Exception:
    arduino_connected = False
    print("Info: Arduino കണക്ട് ചെയ്തിട്ടില്ല (Software Testing Mode മാത്രം പ്രവർത്തിക്കും).")
# -------------------------------------------------------------

# AI മോഡലും ലേബലുകളും ലോഡ് ചെയ്യുന്നു
print("Loading AI Model... ദയവായി കാത്തിരിക്കുക...")
model = keras.models.load_model("keras_model.h5", compile=False)
class_names = [line.strip() for line in open("labels.txt", "r").readlines()]

def predict_waste(image):
    resized_image = cv2.resize(image, (224, 224), interpolation=cv2.INTER_AREA)
    image_array = np.asarray(resized_image, dtype=np.float32).reshape(1, 224, 224, 3)
    image_array = (image_array / 127.5) - 1

    prediction = model.predict(image_array, verbose=0)
    index = np.argmax(prediction)
    class_name = class_names[index]
    confidence_score = prediction[0][index]

    clean_name = class_name[2:]
    percentage = int(np.round(confidence_score * 100))
    return clean_name, percentage

def test_with_image():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    file_path = filedialog.askopenfilename(
        parent=root,
        title="ടെസ്റ്റ് ചെയ്യേണ്ട ഫോട്ടോ തിരഞ്ഞെടുക്കുക",
        filetypes=[("Image Files", "*.jpg *.jpeg *.png *.webp")]
    )
    root.destroy()

    if not file_path:
        print("ഫോട്ടോ ഒന്നും തിരഞ്ഞെടുത്തില്ല.")
        return

    image = cv2.imread(file_path)
    if image is None:
        print("ഫോട്ടോ തുറക്കാൻ സാധിക്കുന്നില്ല!")
        return

    clean_name, percentage = predict_waste(image)
    print(f"\n--- പരിശോധനാ ഫലം ---")
    print(f"കണ്ടെത്തിയ മാലിന്യം: {clean_name}")
    print(f"കൃത്യത (Confidence): {percentage}%\n")

    display_img = cv2.resize(image, (600, 500))
    cv2.putText(display_img, f"{clean_name}: {percentage}%", (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
    
    cv2.imshow("Image Test Result (Press any key to close)", display_img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def test_with_webcam():
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("വെബ്‌ക്യാം കണ്ടെത്താനായില്ല!")
        return

    print("വെബ്‌ക്യാം ആരംഭിച്ചു... നിർത്താൻ കീബോർഡിൽ 'q' അമർത്തുക.")
    while True:
        ret, image = camera.read()
        if not ret:
            break

        clean_name, percentage = predict_waste(image)

        if percentage > 85 and clean_name.lower() != "empty":
            text = f"{clean_name}: {percentage}%"
            color = (0, 255, 0)

            # --- [2. HARDWARE SIGNAL] Arduino-യിലേക്ക് സിഗ്നൽ അയക്കുന്ന ഭാഗം ---
            if arduino_connected:
                if clean_name.lower() == "plastic":
                    arduino.write(b'P')  # Plastic സിഗ്നൽ
                elif clean_name.lower() == "paper":
                    arduino.write(b'A')  # Paper സിഗ്നൽ
                elif clean_name.lower() == "biowaste":
                    arduino.write(b'B')  # Biowaste സിഗ്നൽ
                time.sleep(2)  # മോട്ടോർ കറങ്ങി തിരികെ വരാൻ 2 സെക്കൻഡ് ഇടവേള
            # ------------------------------------------------------------------
        else:
            text = "Waiting for waste..."
            color = (0, 165, 255)

        cv2.putText(image, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.imshow("Webcam Live Test (Press 'q' to quit)", image)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()

while True:
    print("\n==========================================")
    print("   AI SMART WASTE SORTER - TESTING MENU   ")
    print("==========================================")
    print("1. ഫോട്ടോ അപ്‌ലോഡ് ചെയ്ത് ടെസ്റ്റ് ചെയ്യുക (Upload Photo)")
    print("2. വെബ്‌ക്യാം ഉപയോഗിച്ച് ടെസ്റ്റ് ചെയ്യുക (Use Webcam)")
    print("3. പുറത്തുകടക്കുക (Exit)")
    
    choice = input("\nനിങ്ങളുടെ ഓപ്ഷൻ തിരഞ്ഞെടുക്കുക (1/2/3): ")

    if choice == '1':
        test_with_image()
    elif choice == '2':
        test_with_webcam()
    elif choice == '3':
        if arduino_connected:
            arduino.close()
        print("പ്രോഗ്രാം അവസാനിപ്പിക്കുന്നു...")
        break
    else:
        print("തെറ്റായ ഓപ്ഷൻ! ദയവായി 1, 2, അല്ലെങ്കിൽ 3 നൽകുക.")
