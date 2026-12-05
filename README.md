# AI-Powered Smart Waste Sorter

An intelligent, automated waste classification and sorting system built using **Python, TensorFlow/Keras, OpenCV, and Arduino**. The AI model identifies waste categories (**Plastic, Paper, Biowaste, and Empty**) in real-time and sends serial commands to an Arduino-controlled servo motor to sort the waste into respective bins.

[![Streamlit App](https://streamlit.io)](https://smart-waste-sorter-sxmawagqcpch96kvycznwg.streamlit.app/)
---

## Key Features
* **Dual Testing Modes:** Supports both **Image Upload Testing** (via File Explorer) and **Real-Time Webcam Detection**.
* **High Accuracy Classification:** Powered by a custom-trained Convolutional Neural Network (CNN) model (`keras_model.h5`).
* **Plug-and-Play Hardware Integration:** Automatically detects if an Arduino is connected via USB (`Serial Communication`). If no hardware is connected, it seamlessly runs in Software Testing Mode without errors.
* **Complete Hardware Package:** Includes ready-to-upload Arduino C++ firmware and wiring instructions for physical prototype assembly.

---

## Project Folder Structure
```text
Smart_Waste_Sorter/
├── keras_model.h5          # Trained AI model (TensorFlow/Keras)
├── labels.txt              # Class labels (Plastic, Paper, Biowaste, Empty)
├── main.py                 # Core Python script (AI prediction + Serial communication)
├── arduino_controller.ino  # C++ firmware for Arduino Uno & Servo motor control
├── HARDWARE_GUIDE.txt      # Pin connections, wiring diagram, and setup steps
├── requirements.txt        # Required Python dependencies
└── README.md               # Project documentation
```

---

## How to Run (Software / AI Testing)
1. **Install required Python libraries:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the main application:**
   ```bash
   python main.py
   ```
3. **Select an option from the menu:**
   * Press `1` to upload an image and test the AI prediction.
   * Press `2` to start live webcam detection (and trigger hardware sorting if connected).

---

## How to Connect Physical Hardware (Arduino)
1. Refer to **`HARDWARE_GUIDE.txt`** for wiring the Servo Motor to the Arduino Uno.
2. Open **`arduino_controller.ino`** in Arduino IDE and upload it to the board.
3. Install the serial communication library:
   ```bash
   pip install pyserial
   ```
4. Update the `COM` port in `main.py` (Line 14) and run `python main.py` using Option `2`.
