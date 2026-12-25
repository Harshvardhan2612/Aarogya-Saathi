import streamlit as st
import pandas as pd
from io import BytesIO
from PIL import Image
from gtts import gTTS
from prescription_ai import read_prescription, translate, to_int
from reminders import followup_ics, course_ics
from warnings_db import warnings_for

st.set_page_config(page_title="Aarogya Saathi", page_icon="🏥", layout="wide")
st.title("🏥 Aarogya Saathi")
st.caption("Prototype. Always verify prescriptions with a doctor or pharmacist.")

api_key = st.sidebar.text_input("Gemini API key", type="password").strip()
language = st.sidebar.selectbox("Instruction language", ["English", "Marathi", "Hindi"])

if not api_key:
    st.info("Paste your Gemini API key in the sidebar to begin.")
    st.stop()

file = st.file_uploader("Upload a handwritten prescription", type=["jpg", "jpeg", "png"])
if not file:
    st.stop()

image = Image.open(file)
left, right = st.columns(2)
with left:
    st.image(image, use_container_width=True)

if st.button("Read prescription", type="primary"):
    with st.spinner("Reading prescription..."):
        try:
            st.session_state["rx"] = read_prescription(api_key, image)
            st.session_state.pop("translated", None)
        except Exception as e:
            st.error(f"Could not read the prescription: {e}")

rx = st.session_state.get("rx")
if not rx:
    st.stop()

with right:
    st.subheader("Review and correct")
    st.caption("Fix anything that looks wrong before creating reminders.")
    doctor = st.text_input("Doctor", rx.get("doctor_name") or "")
    meds = pd.DataFrame(rx.get("medicines", []),
                        columns=["name", "dosage", "timing", "duration_days"])
    edited = st.data_editor(meds, num_rows="dynamic")
    followup_days = st.number_input("Follow-up in days", 0, 365,
                                    value=to_int(rx.get("follow_up_days"), 7) or 7)

    st.subheader("Precautions")
    shown = False
    for name in edited["name"].dropna():
        for note in warnings_for(name):
            st.warning(f"**{name}:** {note}")
            shown = True
    if not shown:
        st.write("No precautions on file for these medicines.")

    st.subheader("Instructions")
    lines = []
    for _, row in edited.iterrows():
        if str(row.get("name", "")).strip():
            lines.append(f"{row['name']}: {row.get('dosage', '')}, timing {row.get('timing', '')}, "
                         f"for {row.get('duration_days', '')} days.")
    english_text = "\n".join(lines) or "No medicines listed."
    st.write(english_text)

    if language != "English":
        if st.button(f"Translate to {language}"):
            with st.spinner("Translating..."):
                st.session_state["translated"] = translate(api_key, english_text, language)
        translated = st.session_state.get("translated")
        if translated:
            st.write(translated)
            tts = gTTS(translated, lang={"Marathi": "mr", "Hindi": "hi"}[language])
            buf = BytesIO()
            tts.write_to_fp(buf)
            st.audio(buf.getvalue(), format="audio/mp3")

    st.subheader("Calendar")
    st.download_button("📥 Follow-up visit (.ics)",
                       followup_ics(doctor, int(followup_days)),
                       file_name="followup.ics", mime="text/calendar")
    st.download_button("📥 Medicine schedule (.ics)",
                       course_ics(edited),
                       file_name="medicine_schedule.ics", mime="text/calendar")