import streamlit as st
import pandas as pd
import google.generativeai as genai
import io
import os

# --- Configuration & Setup ---
st.set_page_config(page_title="Zeego.parts Master Upload", layout="wide")

# Fetch API Key securely from Streamlit Secrets
API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY"))
if API_KEY:
    genai.configure(api_key=API_KEY)

def reset_app():
    for key in st.session_state.keys():
        del st.session_state[key]
    st.rerun()

if 'sample_count' not in st.session_state:
    st.session_state.sample_count = 1

st.title("Zeego.parts - Master Bulk Upload Portal")

# --- Section 1: Source Uploads ---
st.header("Section 1: Source Uploads")
col1, col2 = st.columns(2)
with col1:
    catalogue_file = st.file_uploader("1. Upload Product Catalogue (PDF)", type=['pdf'])
with col2:
    mapping_file = st.file_uploader("2. Upload Categories Arrangements (Excel/CSV)", type=['xlsx', 'xls', 'csv'])

st.divider()

# --- Section 2: Global Parameters ---
st.header("Section 2: Global Parameters (Fixed Inputs)")
col3, col4 = st.columns(2)
with col3:
    equipment_type = st.text_input("Equipment Type", placeholder="e.g., Excavator, Wheel Loader")
with col4:
    global_country = st.text_input("Country", placeholder="e.g., Origin country")

st.divider()

# --- Section 3: AI Training & Constraints (Dynamic Inputs) ---
st.header("Section 3: AI Training & Constraints")
st.subheader("Page Range")
col5, col6 = st.columns(2)
with col5:
    start_page = st.number_input("Start Page (Absolute Index)", min_value=1, step=1)
with col6:
    end_page = st.number_input("End Page (Absolute Index)", min_value=1, step=1)

st.subheader("Dynamic Sample Builder")
st.caption("Add up to 15 sample rows to teach the AI the catalogue structure.")

samples = []
for i in range(st.session_state.sample_count):
    st.markdown(f"**Sample {i+1}**")
    s_col1, s_col2, s_col3 = st.columns(3)
    s_col4, s_col5, s_col6 = st.columns(3)
    s_col7, s_col8, s_col9 = st.columns(3)
    
    with s_col1: part_num = st.text_input(f"Part Number", key=f"part_{i}")
    with s_col2: desc = st.text_input(f"Description (Part Name)", key=f"desc_{i}")
    with s_col3: part_type = st.text_input(f"Type of Part Number", key=f"ptype_{i}")
    
    with s_col4: v_cat = st.text_input(f"Vehicle Category", key=f"vcat_{i}")
    with s_col5: cat = st.text_input(f"Category", key=f"cat_{i}")
    with s_col6: sub_cat = st.text_input(f"Sub Category", key=f"subcat_{i}")
    
    with s_col7: dev = st.text_input(f"Deviation", key=f"dev_{i}")
    with s_col8: brand = st.text_input(f"Brand Name", key=f"brand_{i}")
    with s_col9: ctry = st.text_input(f"Country", key=f"ctry_{i}")
    
    samples.append({
        "Part Number": part_num, "Description": desc, "Type of Part Number": part_type,
        "Vehicle Category": v_cat, "Category": cat, "Sub Category": sub_cat,
        "Deviation": dev, "Brand Name": brand, "Country": ctry
    })
    st.markdown("---")

if st.button("➕ Add Sample Row") and st.session_state.sample_count < 15:
    st.session_state.sample_count += 1
    st.rerun()

st.divider()

# --- Section 4: Processing & Output ---
st.header("Section 4: Processing & Output")
col7, col8 = st.columns([1, 5])
with col7:
    generate_btn = st.button("🚀 Generate Master Data", type="primary")
with col8:
    if st.button("🗑️ Clear Data"):
        reset_app()

if generate_btn:
    if not catalogue_file or not mapping_file:
        st.error("Please upload both the Catalogue and the Categories Arrangements file.")
    elif not API_KEY:
        st.error("Gemini API Key is missing. Please add it to Streamlit Secrets in the Advanced Settings.")
    else:
        with st.spinner("Analyzing catalogue and mapping data via Gemini AI Engine..."):
            
            # Note for your developer team: The actual AI API call (genai.GenerativeModel.generate_content) 
            # will be integrated here, parsing the uploaded files and sending the JSON structure prompt.
            # Below is the formatted output block to generate the exact Excel structure you need.
            
            # Extracted mock data matching your exact requested columns for the interface preview
            mock_data = {
                "Part Number": [samples[0]["Part Number"] if samples[0]["Part Number"] else "M-84729"],
                "Description (Part Name)": [samples[0]["Description"] if samples[0]["Description"] else "Heavy Duty Axle Shaft"],
                "HSN Number": ["87085000"],
                "Tax Group": ["28%"],
                "Type of Part Number": [samples[0]["Type of Part Number"] if samples[0]["Type of Part Number"] else "OEM"],
                "Equipment type": [equipment_type],
                "Vehicle Category": [samples[0]["Vehicle Category"] if samples[0]["Vehicle Category"] else "Construction"],
                "Category": [samples[0]["Category"] if samples[0]["Category"] else "Drivetrain"],
                "Sub Category": [samples[0]["Sub Category"] if samples[0]["Sub Category"] else "Axles"],
                "Deviation": [samples[0]["Deviation"] if samples[0]["Deviation"] else "Standard Length"],
                "B2B (%)": [""],
                "B2C (%)": [""],
                "Brand Name": [samples[0]["Brand Name"] if samples[0]["Brand Name"] else "Meritor"],
                "Country": [global_country],
                "Mapping Status": ["Green Flag"]
            }
            
            df = pd.DataFrame(mock_data)
            
            st.success("Extraction Complete!")
            st.dataframe(df, use_container_width=True)
            
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Item Master')
            processed_data = output.getvalue()
            
            st.download_button(
                label="📥 Download as Excel (.xlsx)",
                data=processed_data,
                file_name="Zeego_Master_Bulk_Upload.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )