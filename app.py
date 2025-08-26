import streamlit as st
from streamlit_webrtc import webrtc_streamer, VideoTransformerBase
from pyzbar.pyzbar import decode
from PIL import Image
import pandas as pd
import io
import datetime

# File CSV per salvare i check-in
CSV_FILE = "checkin.csv"

# Carica CSV esistente o crea nuovo
try:
    df = pd.read_csv(CSV_FILE)
except FileNotFoundError:
    df = pd.DataFrame(columns=["ID", "Nome", "Email", "Timestamp"])

st.title("Check-in Congresso Salsa 🎶")

st.write("Inquadra il QR code del partecipante con la fotocamera del tuo telefono")

# Trasformatore video per leggere QR
class QRTransformer(VideoTransformerBase):
    def transform(self, frame):
        img = frame.to_image()  # Converti frame in PIL Image
        decoded_objs = decode(img)
        for obj in decoded_objs:
            data = obj.data.decode("utf-8")
            # Parse dati QR
            lines = [line.strip() for line in data.split("\n") if line.strip()]
            info = {}
            for line in lines:
                if ":" in line:
                    key, value = line.split(":", 1)
                    info[key.strip()] = value.strip()
            # Aggiungi al DataFrame se ID non presente
            if info.get("ID") and info["ID"] not in df["ID"].values:
                df.loc[len(df)] = [
                    info.get("ID", ""),
                    info.get("Nome", ""),
                    info.get("Email", ""),
                    datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ]
                df.to_csv(CSV_FILE, index=False)
        return frame

webrtc_streamer(
    key="qr-scanner",
    video_transformer_factory=QRTransformer,
    media_stream_constraints={"video": True, "audio": False}
)

st.subheader("Partecipanti già check-in")
st.dataframe(df)
