from transformers import pipeline
import streamlit as st

@st.cache_resource
def load_summarizer_cached():
    """Load and cache the summarization model"""
    try:
        return pipeline("summarization", model="sshleifer/distilbart-cnn-6-6")
    except Exception as e:
        print(f"Failed to load summarizer: {e}")
        return None

def summarize_email(text: str):
    """Generate AI summary of email text"""
    summarizer = load_summarizer_cached()
    
    if summarizer is None:
        return "⚠️ Summarizer not loaded."
    
    if not text or len(text.strip()) == 0:
        return "No email content to summarize."
    
    try:
        # Clean the text
        text = text.strip()
        
        # Check minimum length
        if len(text) < 50:
            return text[:200] + "..." if len(text) > 200 else text
        
        # Limit text to reasonable size and add padding if needed
        snippet = text[:1000]  # Reduced from 3000 to avoid token limit issues
        
        # Make sure we have enough content
        word_count = len(snippet.split())
        if word_count < 10:
            return snippet
        
        # Calculate dynamic max_length based on input
        input_length = len(snippet.split())
        max_length = min(130, max(30, input_length // 3))
        min_length = min(20, max_length - 10)
        
        # Run summarization with error handling
        result = summarizer(
            snippet, 
            max_length=max_length,
            min_length=min_length,
            do_sample=False,
            truncation=True
        )
        
        if result and len(result) > 0 and 'summary_text' in result[0]:
            return result[0]['summary_text']
        else:
            return snippet[:200] + "..."
            
    except IndexError as e:
        # Handle "index out of range" error
        return f"Email preview: {text[:200]}..." if len(text) > 200 else text
    except Exception as e:
        print(f"Summarization error: {e}")
        # Return first 200 characters as fallback
        return f"Email preview: {text[:200]}..." if len(text) > 200 else text