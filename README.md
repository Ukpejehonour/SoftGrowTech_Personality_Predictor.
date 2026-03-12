# 🧠 PersonaLens — CV Personality Analyzer

> Predicts Big Five personality traits from a CV/Resume using NLP keyword analysis.
> **SoftGrowTech AI Internship — Project 2**

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-green?style=flat-square&logo=flask)
![NLP](https://img.shields.io/badge/NLP-Keyword_Analysis-orange?style=flat-square)

---

## 📌 Overview

PersonaLens analyzes a CV/resume and predicts the candidate's **Big Five personality traits** (OCEAN model) using NLP keyword extraction and scoring.

---

## 🧬 The Big Five (OCEAN) Model

| Trait | What It Measures |
|---|---|
| 🔵 **Openness** | Creativity, curiosity, love of learning |
| 🟢 **Conscientiousness** | Organization, discipline, goal-orientation |
| 🟡 **Extraversion** | Sociability, leadership, assertiveness |
| 🟠 **Agreeableness** | Empathy, cooperation, helpfulness |
| 🔴 **Emotional Stability** | Resilience, calmness under pressure |

---

## ✨ Features

- 📄 Upload PDF or TXT resume
- ✏️ Paste CV text directly
- 📊 Animated Big Five trait score bars
- 🏆 Dominant personality trait detection
- 💬 Auto-generated personality summary
- 🔍 Keywords detected per trait displayed
- 🎯 Demo mode with sample CV

---

## 🧠 How It Works

```
CV Text Input
     ↓
Text Preprocessing (lowercase, tokenize)
     ↓
Keyword Matching against Big Five dictionaries
     ↓
Score counting per trait
     ↓
Normalization to 0–100 scale (baseline: 30)
     ↓
Dominant trait identified
     ↓
Personality summary generated
     ↓
Dashboard visualization
```

---

## 🚀 Setup

```bash
# Install dependencies
pip install flask PyPDF2

# Run the app
python app.py

# Open in browser
http://localhost:5001
```

---

## 📁 Project Structure

```
SoftGrowTech_Personality_Predictor/
├── app.py              # Flask backend + NLP logic
├── requirements.txt    # Dependencies
├── README.md           # Documentation
└── templates/
    └── index.html      # Web dashboard
```

---

## 👨‍💻 Author

Ukpeje Honour | SoftGrowTech AI Internship

---

## ⚠️ Limitations & Future Improvements

- Currently uses keyword matching — future version could use transformer models (BERT)
- Could integrate with LinkedIn API for live profile analysis
- Could add multi-language support