import requests
from backend.config import GEMINI_API_KEY, GEMINI_API_URL

def generate_reply_draft(email_text, subject=""):
    """Generate reply draft using Gemini API"""
    
    # Check API key
    if not GEMINI_API_KEY or GEMINI_API_KEY == "YOUR-GEMINI-API-KEY":
        return """Dear [Sender],

Thank you for your email regarding [subject]. I will review this and get back to you shortly.

Best regards,
[Your Name]

⚠️ Note: Configure Gemini API key in backend/config.py for AI-generated drafts."""

    # Clean and prepare email text
    email_text = email_text.strip() if email_text else ""
    subject = subject.strip() if subject else "your message"
    
    if not email_text:
        return "Thank you for your email. I will review and respond shortly."

    # Prepare prompt
    prompt_text = f"""Write a professional email reply to the following:

Subject: {subject}

Original Email:
{email_text[:1500]}

Write a concise, professional reply (2-3 sentences). Be polite and acknowledge their message."""

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt_text
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 400,
            "topP": 0.8,
            "topK": 40
        }
    }

    try:
        response = requests.post(
            f"{GEMINI_API_URL}?key={GEMINI_API_KEY}",
            json=payload,
            timeout=30
        )
        
        # Check HTTP status
        if response.status_code == 401:
            return "⚠️ Invalid Gemini API key. Please check your API key in backend/config.py"
        elif response.status_code == 429:
            return "⚠️ API rate limit exceeded. Please try again in a few moments."
        elif response.status_code != 200:
            return f"⚠️ API Error (Status {response.status_code}). Using fallback draft:\n\nThank you for your email. I will review this carefully and respond shortly.\n\nBest regards"
        
        # Parse response
        data = response.json()
        
        # Extract generated text
        if 'candidates' in data and len(data['candidates']) > 0:
            candidate = data['candidates'][0]
            if 'content' in candidate and 'parts' in candidate['content']:
                parts = candidate['content']['parts']
                if len(parts) > 0 and 'text' in parts[0]:
                    generated_text = parts[0]['text'].strip()
                    if generated_text:
                        return generated_text
        
        # Fallback if response structure is unexpected
        return """Thank you for your email. I appreciate you reaching out.

I will review your message carefully and provide a detailed response shortly.

Best regards"""
        
    except requests.exceptions.Timeout:
        return "⚠️ API request timed out. Using fallback:\n\nThank you for your email. I will respond shortly."
    except requests.exceptions.ConnectionError:
        return "⚠️ Connection error. Check your internet connection.\n\nFallback: Thank you for your email. I will respond shortly."
    except requests.exceptions.RequestException as e:
        return f"⚠️ API Error: {str(e)[:100]}\n\nFallback: Thank you for your email. I will review and respond shortly."
    except Exception as e:
        print(f"Draft generation error: {e}")
        return f"⚠️ Error: {str(e)[:100]}\n\nFallback: Thank you for your email. I will respond shortly."