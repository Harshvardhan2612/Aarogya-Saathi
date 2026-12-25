import streamlit as st
import google.generativeai as genai
from PIL import Image
import json
from ics import Calendar, Event
from datetime import datetime, timedelta

st.set_page_config(page_title="SwasthyaVani AI", page_icon="🏥", layout="wide")
st.title("🏥 SwasthyaVani AI — Prescription Reader")

st.sidebar.header("🔑 Setup")
api_key = st.sidebar.text_input("Enter Gemini API Key:", type="password").strip()

if not api_key:
    st.warning("👈 Paste your Gemini API key in the sidebar to begin.")
    st.stop()

genai.configure(api_key=api_key)

uploaded = st.file_uploader("Upload a handwritten prescription", type=["jpg", "jpeg", "png"])

if uploaded:
    image = Image.open(uploaded)
    col1, col2 = st.columns(2)

    with col1:
        st.image(image, caption="Uploaded prescription", use_container_width=True)

    with col2:
        if st.button("Parse Prescription", type="primary"):
            with st.spinner("Reading prescription..."):
                try:
                    prompt = """
                    Read this handwritten prescription.
                    Return ONLY raw JSON, no markdown, in this format:
                    {
                      "doctor_name": "string or null",
                      "medicines": [
                        {"name": "string", "dosage": "string", "timing": "string", "duration_days": 5}
                      ],
                      "follow_up_days": 7,
                      "special_instructions": ["string"]
                    }
                    If any part is unreadable, write 'Unclear - Verify with Pharmacist' for that value.
                    """

                    model = genai.GenerativeModel("gemini-3.5-flash-lite")
                    response = model.generate_content([prompt, image])

                    clean = response.text.replace("```json", "").replace("```", "").strip()
                    data = json.loads(clean)

                    st.success("Prescription read successfully.")

                    if data.get("doctor_name"):
                        st.info(f"**Doctor:** {data['doctor_name']}")

                    st.write("### 💊 Medicines")
                    for med in data.get("medicines", []):
                        st.markdown(f"**{med.get('name', 'N/A')}** ({med.get('dosage', 'N/A')})")
                        st.caption(f"Timing: {med.get('timing', 'N/A')} | Duration: {med.get('duration_days', 'N/A')} days")
                        st.divider()

                    if data.get("special_instructions"):
                        st.write("### ⚠️ Special instructions")
                        for item in data["special_instructions"]:
                            st.write(f"- {item}")

                    follow_up = data.get("follow_up_days")
                    if follow_up:
                        target = datetime.now() + timedelta(days=int(follow_up))
                        st.success(f"Follow-up date: **{target.strftime('%d %B %Y')}**")

                        cal = Calendar()
                        ev = Event()
                        ev.name = f"Doctor follow-up: {data.get('doctor_name') or 'Clinic'}"
                        ev.begin = target.strftime("%Y-%m-%d 10:00:00")
                        cal.events.add(ev)

                        st.download_button("📥 Download reminder (.ics)", data=str(cal),
                                           file_name="followup.ics", mime="text/calendar")

                except Exception as err:
                    st.error(f"Error: {err}")

st.markdown("---")
st.caption("Medical disclaimer: this is a prototype. Always verify prescriptions with a doctor or pharmacist.")