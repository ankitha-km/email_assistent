# app.py

import streamlit as st
from backend.config import MAX_EMAILS_TO_FETCH, GEMINI_API_KEY
from backend.email_fetcher import fetch_emails
from backend.ui_renderer import render_email_ui

# Page configuration
st.set_page_config(
    page_title="Smart Email Assistant",
    page_icon="📧",
    layout="wide"
)

# Main title
st.title("📧 Smart Email Assistant")
st.markdown("A professional AI-powered assistant that fetches unread emails, summarizes them, and drafts replies.")

# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    user_email = st.text_input(
        "Gmail Address",
        placeholder="your.email@gmail.com",
        help="Enter your Gmail address"
    )
    
    app_password = st.text_input(
        "App Password",
        type="password",
        placeholder="xxxx xxxx xxxx xxxx",
        help="Use Gmail App Password (not your regular password)"
    )
    
    st.divider()
    
    # System status
    st.header("📊 System Status")
    
    api_status = "✅ Configured" if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR-GEMINI-API-KEY" else "❌ Not Configured"
    st.write(f"**Gemini API:** {api_status}")
    
    st.divider()
    
    # Help section
    st.header("ℹ️ Help")
    st.markdown("""
    **Setup Steps:**
    1. Enable 2FA on Gmail
    2. Generate App Password
    3. Enter credentials above
    4. Click 'Fetch Unread Emails'
    
    **Features:**
    - 📨 Fetch unread emails
    - 🤖 AI-powered summaries
    - ✍️ Auto-generate replies
    - 📎 Attach files
    """)

# Fetch emails button
if st.button("🔄 Fetch Unread Emails", type="primary"):
    if not user_email or not app_password:
        st.error("❌ Please enter both Gmail address and app password in the sidebar!")
    else:
        with st.spinner("Fetching emails..."):
            try:
                emails = fetch_emails(user_email, app_password, MAX_EMAILS_TO_FETCH)
                st.session_state['emails_data'] = emails
                
                if emails:
                    st.success(f"✅ Successfully fetched {len(emails)} unread email(s)!")
                else:
                    st.info("📭 No unread emails found in your inbox.")
                    
            except Exception as e:
                st.error(f"❌ Failed to fetch emails: {str(e)}")
                st.info("💡 Make sure you're using a Gmail App Password, not your regular password.")

# Render email UI
render_email_ui(user_email, app_password)

# Footer
st.markdown("---")
st.caption("🚀 Built with Streamlit, Transformers, and Gemini AI | Supports attachments and professional workflows")