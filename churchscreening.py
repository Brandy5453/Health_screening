
import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Vitals Data Collection", layout="wide")

st.title("Vitals Data Collection App")
st.caption("Enter client vitals and see the live database below. Download as CSV anytime.")

# Initialize session state storage
if "records" not in st.session_state:
    st.session_state.records = []  # list of dicts

# --- Form ---
with st.form("vitals_form", clear_on_submit=True):
    st.subheader("Patient / Client Info")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        name = st.text_input("Name")
    with c2:
        age = st.number_input("Age", min_value=0, max_value=120, step=1, format="%d")
    with c3:
        sex = st.selectbox("Sex", ["", "M", "F"])
    with c4:
        tel = st.text_input("Tel No")

    from_loc = st.text_input("From (Location/Facility)")

    st.markdown("---")
    st.subheader("Vitals")

    c5, c6, c7 = st.columns(3)
    with c5:
        bp = st.text_input("BP (e.g., 120/80)")
        fbs = st.number_input("FBS (mg/dL)", min_value=0.0, step=0.1, format="%.1f")
        ekg = st.text_input("EKG")
    with c6:
        hr = st.number_input("HR (bpm)", min_value=0, step=1, format="%d")
        rbs = st.number_input("RBS (mg/dL)", min_value=0.0, step=0.1, format="%.1f")
        spo2 = st.number_input("SpO2 (%)", min_value=0, max_value=100, step=1, format="%d")
    with c7:
        temp = st.number_input("Temp (°C)", min_value=0.0, step=0.1, format="%.1f")
        height_cm = st.number_input("Height (cm)", min_value=0.0, step=0.1, format="%.1f")
        weight_kg = st.number_input("Weight (kg)", min_value=0.0, step=0.1, format="%.1f")

    bmi_manual = st.text_input("BMI (optional)")

    remarks = st.text_area("Remarks", height=80)

    submitted = st.form_submit_button("Add Record")

# On submit: compute BMI if possible
if submitted:
    # Try compute BMI if not provided
    bmi_value = None
    if bmi_manual.strip():
        try:
            bmi_value = float(bmi_manual)
        except Exception:
            bmi_value = None

    if bmi_value is None and height_cm and weight_kg:
        try:
            h_m = height_cm / 100.0
            if h_m > 0:
                bmi_value = round(weight_kg / (h_m**2), 2)
        except Exception:
            bmi_value = None

    record = {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Name": name,
        "Age": int(age) if age else None,
        "Sex": sex,
        "Tel": tel,
        "From": from_loc,
        "BP": bp,
        "HR": int(hr) if hr else None,
        "Temp": temp if temp else None,
        "FBS": fbs if fbs else None,
        "RBS": rbs if rbs else None,
        "SpO2": int(spo2) if spo2 else None,
        "EKG": ekg,
        "Height_cm": height_cm if height_cm else None,
        "Weight_kg": weight_kg if weight_kg else None,
        "BMI": bmi_value,
        "Remarks": remarks,
    }

    # Basic validation: require at least name or tel
    if (record["Name"] or record["Tel"]) and any([record[k] for k in ["BP","HR","Temp","FBS","RBS","SpO2","EKG","Height_cm","Weight_kg","BMI","Remarks"]]):
        st.session_state.records.append(record)
        st.success("Record added.")
    else:
        st.warning("Please provide at least a Name or Tel, and one vital field.")

# --- Database table ---
st.markdown("## Live Database")
if st.session_state.records:
    df = pd.DataFrame(st.session_state.records)
    # Keep a stable column order
    preferred_cols = ["Timestamp","Name","Age","Sex","Tel","From","BP","HR","Temp","FBS","RBS","SpO2","EKG","Height_cm","Weight_kg","BMI","Remarks"]
    cols = [c for c in preferred_cols if c in df.columns] + [c for c in df.columns if c not in preferred_cols]
    df = df[cols]
    st.dataframe(df, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", csv, file_name="vitals_database.csv", mime="text/csv")

    with st.expander("Manage Records"):
        if st.button("Clear All Records"):
            st.session_state.records = []
            st.experimental_rerun()
else:
    st.info("No records yet. Use the form above to add a new entry.")
