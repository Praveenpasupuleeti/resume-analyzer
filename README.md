# 🤖 AI Resume Analyzer

> Analyze your resume against any job description in seconds — powered by **Groq LLaMA-3 70B**, **pypdf**, and **Streamlit**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 PDF Upload | Upload your resume as a PDF; text is extracted via `pypdf` |
| 💼 JD Input | Paste any job description for targeted analysis |
| 🎯 Skill Match Score | Percentage match with breakdown (skills, experience, keywords) |
| ✅ Matched Skills | Skills in your resume that align with the JD |
| ❌ Missing Skills | Skills you should add to close the gap |
| 💪 Strengths | What your resume does well |
| 🔧 Improvements | Actionable suggestions to improve your resume |
| ✍️ Suggested Bullets | AI-generated bullet points with action verbs & quantification |
| 🤖 ATS Tips | Tips to pass Applicant Tracking System filters |
| ⬇️ JSON Export | Download the full analysis as structured JSON |

---

## 🛠️ Tech Stack

- **Frontend/UI:** [Streamlit](https://streamlit.io) — zero-config Python web app
- **LLM:** [Groq](https://groq.com) — ultra-fast inference with LLaMA-3 70B (free tier available)
- **PDF Parsing:** [pypdf](https://pypi.org/project/pypdf/) — pure-Python PDF text extraction
- **Language:** Python 3.10+

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/yourname/ai-resume-analyzer.git
cd ai-resume-analyzer
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set your Groq API key
Get a **free** API key at [console.groq.com](https://console.groq.com).

Option A — `.env` file:
```bash
cp .env.example .env
# Edit .env and paste your key
```

Option B — Enter it directly in the sidebar when the app opens.

### 5. Run the app
```bash
streamlit run app.py
```

The app opens at **http://localhost:8501** 🎉

---

## ☁️ Deployment

### Streamlit Community Cloud (Free)

1. Push your code to a **public GitHub repo**
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**
3. Select your repo → `app.py`
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "gsk_your_key_here"
   ```
5. Click **Deploy** — your app gets a live URL like:
   ```
   https://your-app.streamlit.app
   ```

> ⚠️ For Streamlit Cloud, the API key sidebar input also works — users enter their own key.

### Other Deployment Options

| Platform | Steps |
|---|---|
| **Railway** | Connect GitHub repo → add `GROQ_API_KEY` env var → deploy |
| **Render** | New Web Service → Python → `streamlit run app.py --server.port $PORT` |
| **Hugging Face Spaces** | Select Streamlit SDK → upload files → add secret `GROQ_API_KEY` |
| **Docker** | See Dockerfile section below |

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
```

```bash
docker build -t resume-analyzer .
docker run -p 8501:8501 -e GROQ_API_KEY=your_key resume-analyzer
```

---

## 📁 Project Structure

```
ai_resume_analyzer/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .streamlit/
│   └── config.toml         # Streamlit theme & server config
└── README.md               # This file
```

---

## 🔑 Getting a Free Groq API Key

1. Visit [console.groq.com](https://console.groq.com)
2. Sign up (GitHub/Google login available)
3. Go to **API Keys** → **Create API Key**
4. Copy the key (starts with `gsk_`)

Groq's free tier includes **generous rate limits** — more than enough for development and personal use.

---

## 📸 App Preview

```
┌─────────────────────────────────────────────────────────┐
│  AI Resume Analyzer                                      │
│  Match your resume to any job description               │
├──────────────────────┬──────────────────────────────────┤
│  📄 Upload Resume    │  💼 Job Description              │
│  [Drop PDF here]     │  [Paste JD here...]              │
├──────────────────────┴──────────────────────────────────┤
│         [ 🔍 Analyze Resume ]                           │
├─────────┬────────────┬───────────────┬──────────────────┤
│ 82%     │  Skills    │  Experience   │  Keywords        │
│ Overall │  90%       │  75%          │  80%             │
├─────────┴────────────┴───────────────┴──────────────────┤
│ ✅ Matched Skills      │ ❌ Missing Skills               │
│ Python  SQL  AWS  ...  │ Kubernetes  Terraform  ...     │
├────────────────────────┴────────────────────────────────┤
│ 💪 Strengths           │ 🔧 Improvements                │
├────────────────────────┴────────────────────────────────┤
│ ✍️ Suggested Resume Bullet Points                       │
│ 🤖 ATS Optimization Tips                               │
└─────────────────────────────────────────────────────────┘
```

---

## 📄 License

MIT — free to use, modify, and deploy.
