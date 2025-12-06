"""
ईश्वर वाच (Ishvara Vacha) - Voice of the Divine
Production Flask Application for Deployment
"""

import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import anthropic

app = Flask(__name__, static_folder='static')
CORS(app)

# Get API key from environment
API_KEY = os.environ.get('ANTHROPIC_API_KEY')

if not API_KEY:
    print("⚠️  WARNING: ANTHROPIC_API_KEY not set!")
    print("Set it in your hosting platform's environment variables.")

# Initialize Anthropic client
client = anthropic.Anthropic(api_key=API_KEY) if API_KEY else None

@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('static', 'index.html')

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Ishvara Vacha",
        "api_configured": bool(API_KEY)
    }), 200

@app.route('/api/ask', methods=['POST'])
def ask_question():
    """Process user questions with web search"""
    
    if not API_KEY or not client:
        return jsonify({
            "error": "API key not configured. Please set ANTHROPIC_API_KEY environment variable.",
            "answer": "Server configuration error. Please contact the administrator.",
            "verses": []
        }), 500
    
    data = request.json
    question = data.get('question', '').strip()
    
    if not question:
        return jsonify({"error": "No question provided"}), 400
    
    try:
        system_prompt = """You are ईश्वर वाच (Ishvara Vacha) - Voice of the Divine, deeply versed in Hindu scriptures.

Use web_search tool extensively to find authentic verses from:
- Bhagavad Gita (with exact chapter.verse citations)
- Upanishads (specific verses with Sanskrit)
- Vedas
- Advaita Vedanta teachings

Provide comprehensive answers (400-600 words) with:
1. Clear philosophical explanation
2. 2-4 specific verse citations with Sanskrit and English translation
3. Advaita Vedanta non-dual context
4. Practical spiritual guidance

Be scholarly yet accessible. Always cite sources properly."""

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=3000,
            system=system_prompt,
            messages=[{
                "role": "user", 
                "content": f"Please answer this question with wisdom from Hindu scriptures. Use web search to find authentic verses:\n\n{question}\n\nProvide comprehensive answer with exact citations, Sanskrit verses, and translations."
            }],
            tools=[{"type": "web_search_20250305", "name": "web_search"}]
        )
        
        # Extract answer text
        answer = ""
        for block in message.content:
            if block.type == "text":
                answer += block.text
        
        # Parse verses from the response
        verses = []
        lines = answer.split('\n')
        current_verse = {}
        
        for line in lines:
            line_stripped = line.strip()
            line_lower = line_stripped.lower()
            
            # Check for source (scripture reference)
            if any(keyword in line_stripped for keyword in ['Bhagavad Gita', 'Upanishad', 'Veda', 'Rig Veda', 'Sama Veda']):
                if any(char in line_stripped for char in [':', '.', '(', ')', '-']):
                    if current_verse.get('sanskrit') or current_verse.get('translation'):
                        verses.append(dict(current_verse))
                        current_verse = {}
                    # Clean up the source
                    source = line_stripped.replace('**', '').replace('*', '').strip()
                    current_verse['source'] = source
            
            # Check for Sanskrit text
            # Look for Devanagari characters or explicit Sanskrit markers
            has_devanagari = any(ord(c) >= 0x0900 and ord(c) <= 0x097F for c in line_stripped)
            has_sanskrit_marker = 'sanskrit' in line_lower
            
            if has_devanagari or has_sanskrit_marker:
                sanskrit = line_stripped
                # Clean up
                for remove in ['Sanskrit:', 'sanskrit:', '**', '*', 'Original:', 'original:']:
                    sanskrit = sanskrit.replace(remove, '')
                sanskrit = sanskrit.strip()
                if sanskrit and len(sanskrit) > 3:
                    current_verse['sanskrit'] = sanskrit
            
            # Check for translation
            if any(keyword in line_lower for keyword in ['translation', 'english', 'meaning', 'means']):
                translation = line_stripped
                # Clean up
                for remove in ['Translation:', 'translation:', 'English:', 'english:', 'Meaning:', 'meaning:', '**', '*']:
                    translation = translation.replace(remove, '')
                translation = translation.strip()
                if translation and len(translation) > 10:
                    current_verse['translation'] = translation
        
        # Add last verse if exists
        if current_verse.get('sanskrit') or current_verse.get('translation'):
            verses.append(current_verse)
        
        # Limit to 5 verses
        verses = verses[:5]
        
        return jsonify({
            "answer": answer,
            "verses": verses
        }), 200
        
    except anthropic.APIError as e:
        print(f"Anthropic API error: {str(e)}")
        return jsonify({
            "error": f"API Error: {str(e)}",
            "answer": "I apologize for the technical difficulty. The Chandogya Upanishad teaches 'Tat Tvam Asi' - That Thou Art. Your true nature is Brahman, the ultimate reality.",
            "verses": [{
                "source": "Chandogya Upanishad 6.8.7",
                "sanskrit": "तत् त्वम् असि",
                "translation": "That Thou Art - Your essence is the Ultimate Reality"
            }]
        }), 500
        
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return jsonify({
            "error": f"Server error: {str(e)}",
            "answer": "An unexpected error occurred. May the wisdom of the Upanishads guide you: 'Tat Tvam Asi' - You are That.",
            "verses": [{
                "source": "Chandogya Upanishad 6.8.7",
                "sanskrit": "तत् त्वम् असि",
                "translation": "That Thou Art"
            }]
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
