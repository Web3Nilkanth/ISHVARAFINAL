# ईश्वर वाच (Ishvara Vacha) - Voice of the Divine

AI-powered spiritual wisdom from Hindu scriptures with web search.

## 🚀 Deploy on Render

1. Upload these files to GitHub root
2. Go to [render.com](https://render.com)
3. New Web Service → Connect this repo
4. Settings:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. Add Environment Variable:
   - **Key**: `ANTHROPIC_API_KEY`
   - **Value**: Your API key from console.anthropic.com
6. Deploy!

## 📁 Files

- `app.py` - Backend with web search
- `requirements.txt` - Python dependencies
- `static/index.html` - Frontend interface

## 🔑 Get API Key

1. Go to https://console.anthropic.com/
2. Sign up (free $5 credits)
3. Create API key
4. Add to Render environment variables

## ✨ Features

- Web search for authentic verses
- Bhagavad Gita, Upanishads, Vedas
- Sanskrit verses with translations
- Beautiful sacred design

---

तत् त्वम् असि - That Thou Art 🕉️
