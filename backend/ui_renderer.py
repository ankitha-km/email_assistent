# backend/ui_renderer.py

import streamlit as st
from backend.summarizer import summarize_email
from backend.draft_generator import generate_reply_draft
from backend.utils import validate_email_address
from backend.email_sender import send_email

def render_email_ui(user_email, app_password):
    """Render the email list UI with reply functionality"""
    
    # Initialize session state
    if 'emails_data' not in st.session_state:
        st.session_state['emails_data'] = []

    if 'draft_cache' not in st.session_state:
        st.session_state['draft_cache'] = {}

    # Show message if no emails
    if not st.session_state['emails_data']:
        st.info("📭 No unread emails fetched. Click 'Fetch Unread Emails' to load.")
        return

    # Render each email
    for mail in st.session_state['emails_data']:
        st.markdown("---")
        
        # Email header
        st.subheader(f"📨 {mail['subject']}")
        st.caption(f"**From:** {mail['from_display']}")
        st.caption(f"**Received:** {mail['date']}")
        
        # AI Summary
        st.markdown("**📝 AI Summary:**")
        st.info(summarize_email(mail['body']))

        # Generate draft if not cached
        draft_key = f"draft_{mail['unique_id']}"
        if draft_key not in st.session_state['draft_cache']:
            st.session_state['draft_cache'][draft_key] = generate_reply_draft(
                mail['body'], mail['subject']
            )

        # Editable reply text area
        edited_draft = st.text_area(
            "✏️ Edit Reply (professional):",
            value=st.session_state['draft_cache'][draft_key],
            height=200,
            key=f"textarea_{mail['unique_id']}"
        )

        # File attachments
        attachments = st.file_uploader(
            "📎 Attach files (optional)",
            type=["pdf", "jpg", "png", "docx", "txt", "xlsx", "pptx"],
            accept_multiple_files=True,
            key=f"files_{mail['unique_id']}"
        )

        # Action buttons
        col1, col2, col3 = st.columns([1.5, 1.5, 6])

        with col1:
            if st.button("✅ Send Reply", key=f"send_{mail['unique_id']}"):
                if not user_email or not app_password:
                    st.error("⚠️ Please enter Gmail address and app password in sidebar.")
                elif not validate_email_address(mail['from_reply']):
                    st.error("⚠️ Invalid recipient email address!")
                else:
                    try:
                        send_email(
                            user_email, 
                            app_password,
                            mail['from_reply'], 
                            mail['subject'],
                            edited_draft, 
                            attachments
                        )
                        st.success("✅ Email sent successfully!")
                        
                        # Remove from list
                        st.session_state['emails_data'] = [
                            m for m in st.session_state['emails_data']
                            if m['unique_id'] != mail['unique_id']
                        ]
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ Error sending email: {e}")

        with col2:
            if st.button("⏭️ Skip", key=f"skip_{mail['unique_id']}"):
                st.info("Skipped. Email remains unread in inbox.")