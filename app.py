import os
import streamlit as st
from bokeh.models.widgets import Button
from bokeh.models import CustomJS
from streamlit_bokeh_events import streamlit_bokeh_events
from PIL import Image
import time
import glob
import paho.mqtt.client as paho
import json
from gtts import gTTS
from googletrans import Translator

st.set_page_config(
    page_title="Pet Feeder Voice Control",
    page_icon="🐾",
    layout="centered"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #FFF7E8 0%, #FFE6C7 50%, #FFD6A5 100%);
}

.main-card {
    background: rgba(255, 255, 255, 0.85);
    padding: 35px;
    border-radius: 28px;
    box-shadow: 0px 8px 30px rgba(120, 70, 20, 0.18);
    text-align: center;
    margin-top: 20px;
}

.title {
    font-size: 42px;
    font-weight: 800;
    color: #5A3E2B;
    margin-bottom: 5px;
}

.subtitle {
    font-size: 20px;
    color: #8A5A36;
    margin-bottom: 20px;
}

.instruction {
    background: #FFF1D6;
    padding: 18px;
    border-radius: 18px;
    color: #5A3E2B;
    font-size: 18px;
    margin-top: 20px;
    border: 2px dashed #D99B5F;
}

.food-word {
    color: #C46A2B;
    font-weight: 800;
}

.footer {
    text-align: center;
    color: #7B573C;
    font-size: 14px;
    margin-top: 25px;
}

.bk-btn {
    background-color: #D97735 !important;
    color: white !important;
    border-radius: 18px !important;
    border: none !important;
    font-size: 18px !important;
    font-weight: bold !important;
}
</style>
""", unsafe_allow_html=True)


def on_publish(client, userdata, result):
    print("el dato ha sido publicado \n")
    pass


def on_message(client, userdata, message):
    global message_received
    time.sleep(2)
    message_received = str(message.payload.decode("utf-8"))
    st.write(message_received)


broker = "broker.mqttdashboard.com"
port = 1883
client1 = paho.Client("GIT-HUBC")
client1.on_message = on_message


st.markdown('<div class="main-card">', unsafe_allow_html=True)

st.markdown('<div class="title">🐶 PetBuddy Feeder</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Alimentador de mascotas con control por voz</div>', unsafe_allow_html=True)

image = Image.open('voice_ctrl.jpg')
st.image(image, width=220)

st.markdown("""
<div class="instruction">
    Toca el botón y di la palabra 
    <span class="food-word">"food"</span> 
    para darle alimento a tu mascota 🐾 y di la palabra 
    <span class="stop-word">"stop"</span> 
    para detenerlo 🐾
</div>
""", unsafe_allow_html=True)

st.write("")

stt_button = Button(label="🎙️ Inicio", width=220)

stt_button.js_on_event("button_click", CustomJS(code="""
    var recognition = new webkitSpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
 
    recognition.onresult = function (e) {
        var value = "";
        for (var i = e.resultIndex; i < e.results.length; ++i) {
            if (e.results[i].isFinal) {
                value += e.results[i][0].transcript;
            }
        }
        if ( value != "") {
            document.dispatchEvent(new CustomEvent("GET_TEXT", {detail: value}));
        }
    }
    recognition.start();
    """))

result = streamlit_bokeh_events(
    stt_button,
    events="GET_TEXT",
    key="listen",
    refresh_on_update=False,
    override_height=75,
    debounce_time=0
)

if result:
    if "GET_TEXT" in result:
        st.markdown("### 🗣️ Comando detectado:")
        st.success(result.get("GET_TEXT"))

        client1.on_publish = on_publish
        client1.connect(broker, port)

        message = json.dumps({"Act1": result.get("GET_TEXT").strip()})
        ret = client1.publish("voice_ctrl", message)

        if "food" in result.get("GET_TEXT").lower():
            st.balloons()
            st.markdown("### 🍽️ ¡Alimentando a tu mascota!")

    try:
        os.mkdir("temp")
    except:
        pass

st.markdown("""
<div class="footer">
    Hecho con amor para cuidar a tu mascota 🐕🐈
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)
