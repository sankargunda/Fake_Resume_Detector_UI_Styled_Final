
import streamlit as st
import pandas as pd
import docx
import os
import PyPDF2
import re
import base64
from io import BytesIO

# Load CSS
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Load fake company list
def load_fake_companies():
    df = pd.read_excel("fake_companies.xlsx", usecols=[0])
    return df.iloc[:, 0].dropna().astype(str).str.lower().tolist()

def extract_text_from_docx(file):
    doc = docx.Document(file)
    return "\n".join([p.text for p in doc.paragraphs])

def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    return "\n".join([page.extract_text() or "" for page in reader.pages])

def normalize(text):
    return re.sub(r"[^\w\s]", "", text).lower().strip()

def detect_fake_resume(text, fake_companies):
    lines = text.splitlines()
    normalized_fakes = [normalize(fc) for fc in fake_companies]
    for line in lines:
        for fake in normalized_fakes:
            if fake in normalize(line):
                return True, fake, line
    return False, "", ""

def create_download_button(dataframe, filename):
    towrite = BytesIO()
    dataframe.to_excel(towrite, index=False)
    towrite.seek(0)
    b64 = base64.b64encode(towrite.read()).decode()
    href = f'<a href="data:application/octet-stream;base64,{b64}" download="{filename}"><button class="download-button">Download {filename}</button></a>'
    st.markdown(href, unsafe_allow_html=True)

# UI Layout
st.markdown("<h1>⭐ TAO DIGITAL</h1>", unsafe_allow_html=True)
st.markdown("<h2>Fake Resume Detector</h2>")
st.markdown("<h4>Upload resumes and a fake company list to detect fake entries</h4>")

uploaded_files = st.file_uploader("Upload Resumes", type=["pdf", "docx"], accept_multiple_files=True)
run = st.button("Run Detection ✅")

if run and uploaded_files:
    fake_companies = load_fake_companies()
    fake_rows = []
    genuine_rows = []

    for file in uploaded_files:
        filename = file.name
        ext = os.path.splitext(filename)[1].lower()

        if ext == ".pdf":
            text = extract_text_from_pdf(file)
        elif ext == ".docx":
            text = extract_text_from_docx(file)
        else:
            st.warning(f"Unsupported file: {filename}")
            continue

        is_fake, company, line = detect_fake_resume(text, fake_companies)

        if is_fake:
            fake_rows.append({"Resume": filename, "Matched Fake Company": company, "Line": line})
        else:
            genuine_rows.append({"Resume": filename, "Result": "GENUINE"})

    st.markdown("<hr>", unsafe_allow_html=True)
    col1, col2 = st.columns(2) if fake_rows and genuine_rows else (st.columns(1)[0], None)

    if fake_rows:
        with col1:
            st.markdown("<div class='result-card'><h3>❌ Fake Resumes</h3>", unsafe_allow_html=True)
            df_fake = pd.DataFrame(fake_rows)
            st.dataframe(df_fake)
            create_download_button(df_fake, "Fake_Results.xlsx")
            st.markdown("</div>", unsafe_allow_html=True)

    if genuine_rows:
        with col2 if col2 else col1:
            st.markdown("<div class='result-card'><h3>✅ Genuine Resumes</h3>", unsafe_allow_html=True)
            df_genuine = pd.DataFrame(genuine_rows)
            st.dataframe(df_genuine)
            create_download_button(df_genuine, "Genuine_Results.xlsx")
            st.markdown("</div>", unsafe_allow_html=True)
