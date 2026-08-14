# Vineet Yadav — Chatbot , https://vineetchatbot-myzrcmse9qgyrqcafndgdh.streamlit.app/

An AI chatbot that speaks as me.

**Stack:** Streamlit + Groq API (`llama-3.3-70b-versatile`)

---

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit UI, session state, Groq API calls |
| `profile.py` | My personal data + system prompt |
| `.streamlit/secrets.toml` | API key |

---

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Add your Groq API key (free at [console.groq.com](https://console.groq.com/keys)) to `.streamlit/secrets.toml`:
```
GROQ_API_KEY = "gsk_your-key-here"
```

---

## Deploy on Streamlit Cloud

1. Push to GitHub *(secrets.toml is gitignored)*
2. Go to [share.streamlit.io](https://share.streamlit.io) → connect repo → select `app.py`
3. Settings → Secrets → add `GROQ_API_KEY = "gsk_your-key-here"`
4. Deploy → share the public URL
