import streamlit as st
import pandas as pd
import json
import io
import plotly.express as px
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet

# ------------------------------
# Streamlit Config
# ------------------------------
st.set_page_config(page_title="Healthcare Dashboard", page_icon="🩺", layout="wide")

st.title("🩺 Patient Healthcare Dashboard")
st.markdown("Upload patient data in **JSON** format to analyze, explore, and export.")

# ------------------------------
# File Upload
# ------------------------------
uploaded_file = st.file_uploader("📂 Upload JSON Patient File", type=["json"])

if uploaded_file:
    try:
        patients = json.load(io.StringIO(uploaded_file.read().decode("utf-8")))
    except Exception as e:
        st.error(f"❌ Error reading JSON file: {e}")
        st.stop()

    if isinstance(patients, dict):
        patients = [patients]

    # Convert JSON → DataFrame
    rows = []
    for p in patients:
        rows.append({
            "Patient ID": p.get("patient_id", ""),
            "Name": p.get("name", ""),
            "DOB": p.get("date_of_birth", ""),
            "Sex": p.get("sex", ""),
            "Blood Type": p.get("blood_type", ""),
            "City": p.get("address", {}).get("city", ""),
            "State": p.get("address", {}).get("state", ""),
            "Medications": ", ".join([m.get("name", "") for m in p.get("medications", [])]),
            "Chronic Conditions": ", ".join([c.get("description", "") for c in p.get("chronic_conditions", [])]),
            "Last Updated": p.get("last_updated", "")
        })

    df = pd.DataFrame(rows)

    # ------------------------------
    # Sidebar Options
    # ------------------------------
    st.sidebar.header("⚙️ Options")
    max_rows = st.sidebar.slider("📋 Rows to preview/export", 5, len(df), 10)

    # ------------------------------
    # Summary Stats
    # ------------------------------
    st.subheader("📊 Summary Insights")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Patients", len(df))
    col2.metric("Unique Cities", df["City"].nunique())
    col3.metric("Unique Conditions", df["Chronic Conditions"].nunique())
    col4.metric("Blood Groups", df["Blood Type"].nunique())

    # ------------------------------
    # Charts
    # ------------------------------
    st.subheader("📈 Visualizations")

    chart1, chart2 = st.columns(2)

    with chart1:
        fig = px.histogram(df, x="Sex", title="Patients by Gender", color="Sex")
        st.plotly_chart(fig, use_container_width=True)

    with chart2:
        fig = px.histogram(df, x="Blood Type", title="Blood Type Distribution", color="Blood Type")
        st.plotly_chart(fig, use_container_width=True)

    # ------------------------------
    # Data Preview (Interactive Sorting)
    # ------------------------------
    st.subheader("👀 Patient Data Table (Sortable)")

    # Streamlit's dataframe allows sorting by clicking column headers
    st.dataframe(df.head(max_rows), use_container_width=True)

    # ------------------------------
    # Export Options
    # ------------------------------
    st.subheader("📤 Export Data")

    col1, col2 = st.columns(2)

    # Excel Export
    excel_buffer = io.BytesIO()
    df.to_excel(excel_buffer, index=False, engine="openpyxl")
    excel_buffer.seek(0)
    with col1:
        st.download_button(
            label="📥 Download Excel",
            data=excel_buffer,
            file_name="patients_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    # PDF Export
    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    data = [df.columns.tolist()] + df.head(max_rows).values.tolist()

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#00BFFF")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
    ]))

    elements = [Paragraph("📄 Patient Healthcare Report", styles["Heading2"]), Spacer(1, 12), table]
    doc.build(elements)
    pdf_buffer.seek(0)

    with col2:
        st.download_button(
            label="📄 Download PDF",
            data=pdf_buffer,
            file_name="patients_data.pdf",
            mime="application/pdf",
            use_container_width=True
        )
