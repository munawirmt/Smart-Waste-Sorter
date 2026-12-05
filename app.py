import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

import time
import cv2
import numpy as np
from PIL import Image
import streamlit as st
import tf_keras as keras

# പേജ് സെറ്റിംഗ്സ്
st.set_page_config(page_title="AI Smart Waste Sorter", page_icon="♻️", layout="centered")

# തലക്കെട്ട് (Header)
st.title("♻️ AI-Powered Smart Waste Sorter")
st.markdown("മാലിന്യങ്ങളെ AI ഉപയോഗിച്ച് തരംതിരിക്കുന്ന സംവിധാനം **(Plastic, Paper, Biowaste)**")

# AI മോഡൽ ലോഡ് ചെയ്യുന്നു (വേഗത്തിൽ പ്രവർത്തിക്കാൻ Cache ചെയ്യുന്നു)
@st.cache_resource
def load_ai_model():
    model = keras.models.load_model("keras_model.h5", compile=False)
    class_names = [line.strip() for line in open("labels.txt", "r").readlines()]
    return model, class_names

model, class_names = load_ai_model()

# ഹാർഡ്‌വെയർ (Arduino) കണക്ഷൻ പരിശോധിക്കുന്നു
@st.cache_resource
def connect_arduino():
    try:
        import serial
        arduino = serial.Serial('COM3', 9600, timeout=1)
        time.sleep(2)
        return arduino, True
    except Exception:
        return None, False

arduino, arduino_connected = connect_arduino()

# സൈഡ്ബാറിൽ സിസ്റ്റം സ്റ്റാറ്റസ് കാണിക്കുന്നു
st.sidebar.header("⚙️ System Status")
st.sidebar.success("✅ AI Model Loaded")
if arduino_connected:
    st.sidebar.success("🔌 Hardware: Arduino Connected")
else:
    st.sidebar.info("💻 Mode: Software Testing Only")

# ചിത്രം വിശകലനം ചെയ്യുന്ന ഫംഗ്ഷൻ
def predict_waste(pil_image):
    image = np.array(pil_image.convert("RGB"))
    resized_image = cv2.resize(image, (224, 224), interpolation=cv2.INTER_AREA)
    image_array = np.asarray(resized_image, dtype=np.float32).reshape(1, 224, 224, 3)
    image_array = (image_array / 127.5) - 1

    prediction = model.predict(image_array, verbose=0)
    index = np.argmax(prediction)
    class_name = class_names[index]
    confidence_score = float(prediction[0][index])

    clean_name = class_name[2:]
    percentage = int(np.round(confidence_score * 100))
    return clean_name, percentage, confidence_score

# രണ്ട് ടാബുകൾ ഉണ്ടാക്കുന്നു: Upload & Camera
tab1, tab2 = st.tabs(["📁 Upload Photo (ഫോട്ടോ അപ്‌ലോഡ്)", "📷 Camera Test (ക്യാമറ)"])

# ടാബ് 1: ഫോട്ടോ അപ്‌ലോഡ്
with tab1:
    uploaded_file = st.file_uploader("ടെസ്റ്റ് ചെയ്യേണ്ട മാലിന്യത്തിന്റെ ഫോട്ടോ തിരഞ്ഞെടുക്കുക...", type=["jpg", "jpeg", "png", "webp"])
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="അപ്‌ലോഡ് ചെയ്ത ചിത്രം", use_container_width=True)
        
        with st.spinner("AI പരിശോധിക്കുന്നു..."):
            clean_name, percentage, score = predict_waste(image)
        
        st.subheader(f"കണ്ടെത്തിയ വിഭാഗം: **{clean_name}**")
        st.progress(score)
        st.write(f"കൃത്യത (Confidence Score): **{percentage}%**")

        # Arduino കണക്ട് ചെയ്തിട്ടുണ്ടെങ്കിൽ മോട്ടോർ പ്രവർത്തിപ്പിക്കുന്നു
        if arduino_connected and percentage > 80 and clean_name.lower() != "empty":
            if clean_name.lower() == "plastic":
                arduino.write(b'P')
            elif clean_name.lower() == "paper":
                arduino.write(b'A')
            elif clean_name.lower() == "biowaste":
                arduino.write(b'B')
            st.toast(f"Sent '{clean_name}' signal to Hardware!", icon="🤖")

# ടാബ് 2: ക്യാമറ ടെസ്റ്റ്
with tab2:
    st.write("ക്യാമറയ്ക്ക് മുന്നിൽ മാലിന്യം കാണിച്ച ശേഷം **Take Photo** ക്ലിക്ക് ചെയ്യുക.")
    camera_photo = st.camera_input("ക്യാമറ ഓൺ ചെയ്യുക")
    
    if camera_photo is not None:
        image = Image.open(camera_photo)
        clean_name, percentage, score = predict_waste(image)
        
        st.subheader(f"കണ്ടെത്തിയ വിഭാഗം: **{clean_name}**")
        st.progress(score)
        st.write(f"കൃത്യത (Confidence Score): **{percentage}%**")
