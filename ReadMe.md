<div align="center">

# 🤖 AI Job Applier Bot

### *Your AI-Powered Job Search & Auto-Apply Assistant*

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Playwright](https://img.shields.io/badge/Playwright-Automation-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev)
[![Gemini](https://img.shields.io/badge/Google_Gemini-Free_AI-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

**Automatically search, match, and apply to jobs on LinkedIn, Naukri & Indeed — powered by AI.**

*100% Free • No API Costs • Student-Friendly*

[Getting Started](#-getting-started) •
[Features](#-features) •
[Architecture](#-architecture) •
[Configuration](#%EF%B8%8F-configuration) •
[Usage](#-usage) •
[Contributing](#-contributing)

</div>

---

## 📖 About

**AI Job Applier Bot** is an intelligent automation tool that streamlines your job search across multiple portals. It uses AI to match your resume against job descriptions, generates personalized cover letters, and auto-applies to the most relevant positions — all while tracking every application in a beautiful dashboard.

Built for **students and job seekers** with zero budget — every tool and API used is **completely free**.

---

## ✨ Features

| Feature | Description | Status |
|---|---|---|
| 🔍 **Multi-Portal Job Search** | Scrape jobs from LinkedIn, Naukri, and Indeed simultaneously | 🟢 Active |
| 🤖 **AI Resume Matching** | Match your resume to job descriptions using Sentence-Transformers (runs locally, free) | 🟢 Active |
| 📝 **AI Cover Letter Generator** | Generate personalized cover letters per job using Google Gemini (free tier) | 🟢 Active |
| 📬 **Auto-Apply Engine** | Automatically fill and submit job applications via Playwright | 🟢 Active |
| 📊 **Application Tracker** | Track all applications with status management in SQLite | 🟢 Active |
| 📈 **Streamlit Dashboard** | Visual analytics — jobs applied, match scores, portal-wise stats | 🟢 Active |
| 🔔 **Email Notifications** | Get alerts when new matching jobs are found (Gmail SMTP) | 🟢 Active |
| 🛡️ **Anti-Ban Protection** | Random delays, human-like behavior, rate limiting | 🟢 Active |
| 👤 **Human-in-the-Loop** | Review & approve applications before submission | 🟢 Active |
| 🧠 **Skill Gap Analysis** | Identify missing skills compared to job requirements | 🟢 Active |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     AI JOB APPLIER BOT                       │
├──────────────┬──────────────┬──────────────┬────────────────┤
│  🔍 Scraper   │  🤖 AI Engine │  📝 Applier   │  📊 Tracker    │
│  Layer        │  Layer        │  Layer        │  Layer         │
├──────────────┼──────────────┼──────────────┼────────────────┤
│ • LinkedIn   │ • Resume     │ • Auto-fill  │ • SQLite DB    │
│ • Naukri     │   Matcher    │   Forms      │ • Status Mgmt  │
│ • Indeed     │ • Cover      │ • Playwright │ • CSV Export   │
│              │   Letter Gen │ • CAPTCHA    │ • Dashboard    │
│              │ • Skill Gap  │   Detection  │ • Analytics    │
├──────────────┴──────────────┴──────────────┴────────────────┤
│                  🛠️ Core Infrastructure                      │
│     Config │ Scheduler │ Notifications │ Browser Utils      │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
ai-job-applier/
│
├── portals/                    # Job portal scrapers & appliers
│   ├── __init__.py
│   ├── base_portal.py          # Abstract base class for portals
│   ├── linkedin.py             # LinkedIn job search + Easy Apply
│   ├── naukri.py               # Naukri job search + apply
│   └── indeed.py               # Indeed job search + apply
│
├── ai/                         # AI/ML modules (100% free)
│   ├── __init__.py
│   ├── resume_parser.py        # Extract text from PDF/Word resumes
│   ├── resume_matcher.py       # Sentence-Transformers similarity scoring
│   ├── cover_letter.py         # Gemini-based cover letter generator
│   └── skill_analyzer.py       # Skill gap analysis
│
├── core/                       # Core infrastructure
│   ├── __init__.py
│   ├── database.py             # SQLite ORM models & queries
│   ├── scheduler.py            # APScheduler for periodic job runs
│   ├── job_tracker.py          # Application status manager
│   └── deduplicator.py         # Prevent duplicate applications
│
├── config/
│   ├── settings.yaml           # User profile, skills & preferences
│   ├── .env                    # Credentials (⚠️ gitignored)
│   └── prompts.py              # LLM prompt templates
│
├── utils/
│   ├── __init__.py
│   ├── browser.py              # Playwright browser setup & helpers
│   ├── notifications.py        # Email alerts via Gmail SMTP
│   └── logger.py               # Logging configuration
│
├── dashboard/
│   └── app.py                  # Streamlit analytics dashboard
│
├── resumes/                    # Your resume files (gitignored)
│   └── resume.pdf
│
├── data/                       # SQLite DB & exports (gitignored)
│   └── jobs.db
│
├── tests/                      # Unit & integration tests
│   ├── test_resume_matcher.py
│   ├── test_cover_letter.py
│   └── test_scrapers.py
│
├── main.py                     # 🚀 Entry point
├── requirements.txt            # Python dependencies
├── .env.example                # Template for credentials
├── .gitignore                  # Git ignore rules
├── LICENSE                     # MIT License
└── README.md                   # This file
```

---

## 💰 Free Tech Stack (Zero Cost)

| Component | Tool | Cost |
|---|---|---|
| **Language** | Python 3.11+ | Free |
| **Web Automation** | Playwright | Free |
| **AI/LLM** | Google Gemini API (free tier) | Free (15 RPM) |
| **Embeddings** | Sentence-Transformers (local) | Free (runs on CPU) |
| **Resume Parsing** | PyMuPDF + python-docx | Free |
| **Database** | SQLite | Free |
| **Scheduler** | APScheduler | Free |
| **Dashboard** | Streamlit | Free |
| **Notifications** | Gmail SMTP | Free |
| **Version Control** | GitHub | Free |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+** installed ([Download](https://www.python.org/downloads/))
- **Google Gemini API Key** (free) — [Get it here](https://ai.google.dev/)
- **Git** installed

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-job-applier.git
cd ai-job-applier
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers

```bash
playwright install chromium
```

### 5. Configure Environment

```bash
# Copy the example env file
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Google Gemini API (Free)
GEMINI_API_KEY=your_gemini_api_key_here

# LinkedIn Credentials
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password

# Naukri Credentials
NAUKRI_EMAIL=your_email@example.com
NAUKRI_PASSWORD=your_password

# Indeed Credentials (if needed)
INDEED_EMAIL=your_email@example.com
INDEED_PASSWORD=your_password

# Gmail SMTP for Notifications
GMAIL_EMAIL=your_email@gmail.com
GMAIL_APP_PASSWORD=your_app_password
```

### 6. Configure Your Profile

Edit `config/settings.yaml`:

```yaml
profile:
  name: "Your Full Name"
  email: "your.email@example.com"
  phone: "+91-XXXXXXXXXX"
  location: "Hyderabad, India"
  experience_years: 0  # Fresher
  
skills:
  - Python
  - Machine Learning
  - Deep Learning
  - Data Science
  - SQL

job_preferences:
  roles:
    - "AI/ML Engineer"
    - "Data Scientist"
    - "Python Developer"
  locations:
    - "Hyderabad"
    - "Bangalore"
    - "Remote"
  job_type: "Full-time"
  experience_level: "Entry Level"
  
search:
  min_match_score: 70        # Only apply to jobs with 70%+ match
  max_applications_per_day: 25
  portals:
    - linkedin
    - naukri
    - indeed

resume:
  path: "resumes/resume.pdf"
  format: "pdf"              # pdf or docx
```

---

## 💻 Usage

### 🔍 Search & Match Jobs

```bash
# Search for matching jobs across all portals
python main.py search

# Search on a specific portal
python main.py search --portal linkedin
python main.py search --portal naukri
```

### 🤖 Auto-Apply to Matched Jobs

```bash
# Apply to all matched jobs (with review)
python main.py apply --review

# Apply automatically (no review)
python main.py apply --auto

# Apply to specific portal only
python main.py apply --portal naukri --auto
```

### 📝 Generate Cover Letters

```bash
# Generate cover letters for all matched jobs
python main.py cover-letter

# Generate for a specific job
python main.py cover-letter --job-id 42
```

### 📊 Launch Dashboard

```bash
# Start the Streamlit dashboard
streamlit run dashboard/app.py
```

### ⏰ Run Scheduler (Daily Auto-Search)

```bash
# Start the scheduler to auto-search every day
python main.py schedule --interval daily
```

### 📋 View Application Status

```bash
# List all applications
python main.py status

# Export to CSV
python main.py export --format csv
```

---

## 📊 Dashboard Preview

The Streamlit dashboard provides:

- 📈 **Jobs Applied Over Time** — Daily/weekly application trends
- 🎯 **Match Score Distribution** — How well jobs match your profile
- 🌐 **Portal-wise Breakdown** — Applications per platform
- 📋 **Application Status** — Applied → Viewed → Interview → Offer/Rejected
- 🧠 **Skill Gap Analysis** — Most requested skills you're missing

---

## ⚠️ Important Disclaimers

> **⚠️ Terms of Service:** LinkedIn, Naukri, and Indeed may prohibit automated interactions in their Terms of Service. Use this tool responsibly and at your own risk.

### Safety Measures Built-In:

| Protection | Implementation |
|---|---|
| **Rate Limiting** | Random delays (3-10s) between actions |
| **Human-like Behavior** | Random mouse movements, scroll patterns |
| **Daily Limits** | Max 25 applications per day (configurable) |
| **CAPTCHA Detection** | Auto-pauses and alerts you to solve manually |
| **Human Review Mode** | Review each application before submission |
| **Credential Security** | All credentials in `.env` (gitignored) |

---

## 🗺️ Roadmap

- [x] Phase 1: Project Foundation & Setup
- [x] Phase 2: Multi-Portal Job Scraping
- [x] Phase 3: AI Resume Matching Engine
- [x] Phase 4: AI Cover Letter Generator
- [x] Phase 5: Auto-Apply Engine
- [x] Phase 6: Dashboard & Notifications
- [ ] Phase 7: Browser Extension
- [ ] Phase 8: Telegram Bot Integration
- [ ] Phase 9: Interview Prep AI Assistant
- [ ] Phase 10: Salary Negotiation AI

---

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Google Gemini](https://ai.google.dev/) — Free AI API for cover letter generation
- [Sentence-Transformers](https://www.sbert.net/) — Free local embeddings for resume matching
- [Playwright](https://playwright.dev/) — Reliable browser automation
- [Streamlit](https://streamlit.io/) — Beautiful dashboards with zero effort

---

<div align="center">

**Built with ❤️ for job seekers everywhere**

⭐ Star this repo if it helps you land your dream job!

</div>