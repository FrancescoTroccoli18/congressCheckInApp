import streamlit as st
import pandas as pd
import datetime
import os
from streamlit_webrtc import webrtc_streamer, VideoTransformerBase
import cv2

CSV_FILE = "checkin.csv"

# Se il CSV non esiste, crealo
if not os.path.exists(CSV_FILE):
    df = pd.DataFrame(columns=["ID", "Nome", "Email", "Check-in time"])
    df.to_csv(CSV_FILE, index=False)

st.title("🎟️ Salsa Congress Check-in")

# Carica dati già salvati
df = pd.read_csv(CSV_FILE)
st.subheader("📋 Lista check-in")
st.dataframe(df)

# Classe per lo scanner QR
class QRCodeScanner(VideoTransformerBase):
    def __init__(self):
        self.detector = cv2.QRCodeDetector()

    def transform(self, frame):
        img = frame.to_ndarray(format="bgr24")
        data, bbox, _ = self.detector.detectAndDecode(img)
        if data:
            # Parse del QR con ID, Nome, Email
            info = {}
            for line in data.splitlines():
                if ':' in line:
                    key, value = line.split(':', 1)
                    info[key.strip()] = value.strip()

            if "ID" in info:
                id_val = info.get("ID", "")
                nome_val = info.get("Nome", "")
                email_val = info.get("Email", "")
                now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                if id_val not in df["ID"].values:
                    new_entry = {"ID": id_val, "Nome": nome_val, "Email": email_val, "Check-in time": now}
                    df.loc[len(df)] = new_entry
                    df.to_csv(CSV_FILE, index=False)
                    st.success(f"✅ Check-in registrato: {id_val} - {nome_val}")
                else:
                    st.warning(f"⚠️ {id_val} già registrato!")

            # Disegna contorno del QR
            if bbox is not None:
                pts = bbox.astype(int).reshape(-1, 2)
                for j in range(len(pts)):
                    cv2.line(img, tuple(pts[j]), tuple(pts[(j + 1) % len(pts)]), (0, 255, 0), 2)

        return img

# Avvia lo streamer webcam via browser (anche su telefono)
webrtc_streamer(key="qr-checkin", video_transformer_factory=QRCodeScanner)
