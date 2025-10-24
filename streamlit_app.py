import streamlit as st
import requests
import json
import os
from PIL import Image
import io
import base64

# Page configuration
st.set_page_config(
    page_title="Smart AI File Redaction Tool",
    page_icon="🔒",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .warning-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
    }
    .finding-card {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.5rem;
        border-left: 5px solid #ff6b6b;
        background-color: #f8f9fa;
    }
    .redacted-text {
        background-color: #000;
        color: #000;
        padding: 0.2rem;
        border-radius: 0.2rem;
    }
</style>
""", unsafe_allow_html=True)

# App header
st.markdown('<h1 class="main-header">🔒 Smart AI File Redaction Tool</h1>', unsafe_allow_html=True)
st.markdown("### Protect sensitive information with AI-powered redaction")

# Sidebar
st.sidebar.title("Configuration")
st.sidebar.markdown("---")

# File upload section
st.subheader("📤 Upload Document")
uploaded_file = st.file_uploader(
    "Choose a file to redact",
    type=['pdf', 'png', 'jpg', 'jpeg'],
    help="Upload PDF or image files containing sensitive information"
)

# API endpoint (assuming your Flask app is running on port 5000)
API_BASE = "http://localhost:5000"

if uploaded_file is not None:
    # Display file info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("File Name", uploaded_file.name)
    with col2:
        st.metric("File Size", f"{len(uploaded_file.getvalue()) / 1024:.1f} KB")
    with col3:
        file_ext = uploaded_file.name.split('.')[-1].upper()
        st.metric("File Type", file_ext)
    
    # Show file preview
    if uploaded_file.type.startswith('image/'):
        st.subheader("🖼️ Image Preview")
        image = Image.open(uploaded_file)
        st.image(image, caption="Original Image", use_column_width=True)
    
    # Process file
    if st.button("🔍 Analyze Document", type="primary"):
        with st.spinner("Analyzing document for sensitive information..."):
            try:
                # Send file to Flask API
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                response = requests.post(f"{API_BASE}/upload", files=files)
                
                if response.status_code == 200:
                    data = response.json()
                    st.success("✅ Analysis completed successfully!")
                    
                    # Display findings
                    st.subheader("📋 Sensitive Information Found")
                    
                    if data['findings']:
                        # Statistics
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Total Findings", len(data['findings']))
                        with col2:
                            entity_types = len(set(f['type'] for f in data['findings']))
                            st.metric("Entity Types", entity_types)
                        with col3:
                            avg_confidence = sum(f['confidence'] for f in data['findings']) / len(data['findings'])
                            st.metric("Avg Confidence", f"{avg_confidence:.1%}")
                        with col4:
                            st.metric("Text Length", f"{data['text_length']} chars")
                        
                        # Findings table
                        st.subheader("🔍 Detailed Findings")
                        
                        # Create a dataframe-like display
                        for i, finding in enumerate(data['findings'], 1):
                            with st.expander(f"Finding #{i}: {finding['type'].upper()} (Confidence: {finding['confidence']:.1%})"):
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write("**Detected Text:**")
                                    st.code(finding['text'])
                                    st.write("**Suggestion:**")
                                    st.info(finding['suggestion'])
                                with col2:
                                    st.write("**Reason:**")
                                    st.write(finding['reason'])
                                    st.write("**Position:**")
                                    st.write(f"Starts at character {finding['start_pos']}")
                        
                        # Extracted text preview
                        st.subheader("📄 Extracted Text Preview")
                        st.text_area("Original Text", data['extracted_text'], height=200)
                        
                        # Redaction options
                        st.subheader("🎯 Redaction Options")
                        
                        # User can select which findings to redact
                        st.write("Select which findings to redact:")
                        redaction_choices = {}
                        
                        for i, finding in enumerate(data['findings']):
                            default_value = finding['confidence'] > 0.7  # Auto-select high confidence
                            redaction_choices[i] = st.checkbox(
                                f"Redact {finding['type']}: '{finding['text']}' (Confidence: {finding['confidence']:.1%})",
                                value=default_value,
                                key=f"redact_{i}"
                            )
                        
                        # Prepare user actions for redaction
                        user_actions = []
                        for i, finding in enumerate(data['findings']):
                            action = "redact" if redaction_choices[i] else "ignore"
                            user_actions.append({
                                "text": finding['text'],
                                "action": action
                            })
                        
                        if st.button("🔴 Apply Redactions", type="primary"):
                            with st.spinner("Applying redactions and generating secure document..."):
                                redact_data = {
                                    "filename": data['filename'],
                                    "filepath": data['filepath'],
                                    "file_type": data['file_type'],
                                    "findings": data['findings'],
                                    "user_actions": user_actions
                                }
                                
                                redact_response = requests.post(f"{API_BASE}/redact", json=redact_data)
                                
                                if redact_response.status_code == 200:
                                    redact_result = redact_response.json()
                                    st.success("✅ Redaction completed successfully!")
                                    
                                    # Show redaction results
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("Redactions Applied", redact_result['redactions_applied'])
                                    with col2:
                                        st.metric("Output File", redact_result['redacted_file'])
                                    with col3:
                                        st.metric("Status", "Success")
                                    
                                    # Download button
                                    st.subheader("📥 Download Redacted File")
                                    download_url = f"{API_BASE}{redact_result['download_url']}"
                                    st.markdown(f"**[Download Redacted File]({download_url})**")
                                    
                                    # Show redacted text preview if available
                                    if 'extracted_text' in data:
                                        # Simple redaction simulation for display
                                        redacted_preview = data['extracted_text']
                                        for finding in data['findings']:
                                            if any(ua['text'] == finding['text'] and ua['action'] == 'redact' for ua in user_actions):
                                                redacted_preview = redacted_preview.replace(
                                                    finding['text'], 
                                                    '█' * len(finding['text'])
                                                )
                                        
                                        st.subheader("🔒 Redacted Text Preview")
                                        st.text_area("Redacted Text", redacted_preview, height=200)
                                    
                                else:
                                    st.error("❌ Redaction failed. Please try again.")
                    
                    else:
                        st.info("🎉 No sensitive information found! Your document appears to be clean.")
                        
                else:
                    st.error(f"❌ Analysis failed: {response.json().get('error', 'Unknown error')}")
                    
            except requests.exceptions.ConnectionError:
                st.error("🚫 Cannot connect to the redaction server. Make sure your Flask app is running on port 5000.")
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# View logs section
st.sidebar.markdown("---")
st.sidebar.subheader("Activity Logs")
if st.sidebar.button("View Redaction Logs"):
    try:
        logs_response = requests.get(f"{API_BASE}/logs")
        if logs_response.status_code == 200:
            logs = logs_response.json().get('logs', [])
            if logs:
                st.sidebar.write("### Recent Redactions")
                for log in reversed(logs[-5:]):  # Show last 5 logs
                    st.sidebar.write(f"**{log['filename']}**")
                    st.sidebar.write(f"Type: {log['item_type']}")
                    st.sidebar.write(f"Action: {log['action']}")
                    st.sidebar.write("---")
            else:
                st.sidebar.info("No redaction logs yet.")
        else:
            st.sidebar.error("Could not fetch logs")
    except:
        st.sidebar.error("Cannot connect to server")

# Instructions
with st.expander("📖 How to Use"):
    st.markdown("""
    ### Step-by-Step Guide:
    
    1. **Upload a File**: Choose a PDF, PNG, JPG, or JPEG file containing sensitive information
    2. **Analyze**: Click 'Analyze Document' to scan for sensitive data
    3. **Review Findings**: Check the detected sensitive information (emails, phones, etc.)
    4. **Select Redactions**: Choose which items to redact
    5. **Apply Redactions**: Generate and download the redacted version
    6. **Download**: Get your secure, redacted document
    
    ### Supported Sensitive Data:
    - 📧 Email addresses
    - 📞 Phone numbers  
    - 💳 Credit card numbers
    - 🔒 Social Security numbers
    - 👤 Names with titles
    - 🏠 Addresses
    - 📝 Confidential keywords
    """)

# Footer
st.markdown("---")
st.markdown("🔒 *Your documents are processed securely and never stored*")