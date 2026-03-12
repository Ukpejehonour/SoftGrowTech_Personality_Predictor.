from flask import Flask, render_template, request, jsonify
import re
import json
import os

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ─────────────────────────────────────────────────────────────────────────────
# THE PERSONALITY KEYWORD DICTIONARY
# This is the heart of the project.
# Each Big Five trait has a list of keywords commonly found in CVs.
# When we find these words in a CV, we increase that trait's score.
# ─────────────────────────────────────────────────────────────────────────────
PERSONALITY_KEYWORDS = {
    "Openness": {
        "description": "Creativity, curiosity, love of learning and new experiences",
        "emoji": "🔵",
        "color": "#4f8ef7",
        "keywords": [
            "creative", "innovative", "design", "research", "explore", "curious",
            "artistic", "imaginative", "inventive", "visionary", "diverse",
            "experiment", "novel", "original", "unique", "conceptual", "idea",
            "philosophy", "literature", "music", "art", "culture", "travel",
            "learn", "study", "knowledge", "discovery", "insight", "analytical",
            "strategic", "develop", "architect", "engineer", "solve", "invent",
            "prototype", "brainstorm", "concept", "theory", "model", "framework"
        ]
    },
    "Conscientiousness": {
        "description": "Organization, dependability, discipline and goal-orientation",
        "emoji": "🟢",
        "color": "#00d4aa",
        "keywords": [
            "organized", "efficient", "detail", "accurate", "responsible",
            "reliable", "thorough", "systematic", "structured", "disciplined",
            "punctual", "deadline", "plan", "schedule", "goal", "achieve",
            "accomplish", "complete", "deliver", "execute", "manage", "track",
            "monitor", "quality", "standard", "process", "procedure", "audit",
            "review", "report", "document", "record", "maintain", "improve",
            "optimize", "performance", "metric", "target", "result", "outcome",
            "certified", "compliance", "policy", "protocol", "methodology"
        ]
    },
    "Extraversion": {
        "description": "Sociability, assertiveness, leadership and energy",
        "emoji": "🟡",
        "color": "#ffd166",
        "keywords": [
            "lead", "leadership", "team", "collaborate", "communicate",
            "present", "public", "speaking", "networking", "social", "engage",
            "motivate", "inspire", "mentor", "coach", "train", "facilitate",
            "coordinate", "organize", "event", "conference", "workshop",
            "community", "volunteer", "president", "chair", "head", "director",
            "manage", "supervise", "delegate", "negotiat", "persuad", "influence",
            "relationship", "partnership", "stakeholder", "client", "customer",
            "sales", "outreach", "ambassador", "advocate", "spokesperson"
        ]
    },
    "Agreeableness": {
        "description": "Cooperation, empathy, helpfulness and trust",
        "emoji": "🟠",
        "color": "#ff9f43",
        "keywords": [
            "support", "help", "assist", "care", "empathy", "compassion",
            "patient", "kind", "friendly", "cooperative", "collaborative",
            "team player", "flexible", "adapt", "understand", "listen",
            "counsel", "advise", "guide", "mentor", "nurture", "encourage",
            "feedback", "inclusive", "diverse", "equity", "welfare", "wellbeing",
            "community", "charity", "volunteer", "nonprofit", "humanitarian",
            "teach", "educate", "tutor", "social work", "healthcare", "nursing",
            "trust", "honest", "integrity", "ethical", "transparent", "respect"
        ]
    },
    "Emotional Stability": {
        "description": "Calmness, resilience, confidence under pressure",
        "emoji": "🔴",
        "color": "#ff4d6d",
        "keywords": [
            "resilient", "calm", "pressure", "stress", "challenge", "overcome",
            "adapt", "recover", "consistent", "steady", "confident", "stable",
            "composed", "focus", "prioritize", "balance", "handle", "crisis",
            "emergency", "deadline", "multitask", "fast-paced", "dynamic",
            "difficult", "complex", "ambiguous", "uncertain", "problem-solve",
            "troubleshoot", "debug", "fix", "resolve", "mitigate", "risk",
            "decision", "judgment", "assess", "evaluate", "critical thinking",
            "independent", "self-motivated", "proactive", "initiative", "drive"
        ]
    }
}


# ─────────────────────────────────────────────────────────────────────────────
# EXTRACT TEXT FROM UPLOADED FILE
# Supports plain text (.txt) and PDF (.pdf)
# ─────────────────────────────────────────────────────────────────────────────
def extract_text(file):
    filename = file.filename.lower()

    if filename.endswith(".txt"):
        # Simple text file — just read it directly
        return file.read().decode("utf-8", errors="ignore")

    elif filename.endswith(".pdf"):
        # PDF file — use PyPDF2 to extract text page by page
        try:
            import PyPDF2
            import io
            file_bytes = io.BytesIO(file.read())
            reader = PyPDF2.PdfReader(file_bytes)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
        except ImportError:
            return "PDF_LIBRARY_MISSING"
        except Exception as e:
            return ""

    return ""


# ─────────────────────────────────────────────────────────────────────────────
# ANALYZE PERSONALITY
# This is the core function — the equivalent of analyze_sentiment() in Project 3
#
# HOW IT WORKS:
# 1. Convert CV text to lowercase
# 2. For each of the 5 personality traits, count how many keywords appear
# 3. Normalize scores to a 0–100 scale
# 4. Add a baseline so no trait scores 0 (everyone has some of each trait)
# 5. Return scores + dominant trait + personality summary
# ─────────────────────────────────────────────────────────────────────────────
def analyze_personality(text):
    text_lower = text.lower()
    scores = {}
    keyword_matches = {}

    # Count keyword hits for each trait
    for trait, data in PERSONALITY_KEYWORDS.items():
        count = 0
        matched = []
        for keyword in data["keywords"]:
            # Count how many times this keyword appears
            occurrences = len(re.findall(r'\b' + re.escape(keyword) + r'\b', text_lower))
            if occurrences > 0:
                count += occurrences
                matched.append(keyword)
        scores[trait] = count
        keyword_matches[trait] = matched

    # Normalize to 0–100 scale with a baseline of 30
    # (everyone has a base level of each trait)
    max_score = max(scores.values()) if max(scores.values()) > 0 else 1
    normalized = {}
    for trait, score in scores.items():
        # Formula: baseline(30) + scaled score up to 70
        normalized[trait] = round(30 + (score / max_score) * 70)

    # Find the dominant trait (highest score)
    dominant_trait = max(normalized, key=normalized.get)

    # Build a human-readable personality summary
    summary = build_summary(normalized, dominant_trait, keyword_matches)

    # Build result list for the frontend
    results = []
    for trait, score in normalized.items():
        data = PERSONALITY_KEYWORDS[trait]
        results.append({
            "trait": trait,
            "score": score,
            "description": data["description"],
            "emoji": data["emoji"],
            "color": data["color"],
            "keywords_found": keyword_matches[trait][:8],  # show top 8 matches
            "keyword_count": len(keyword_matches[trait])
        })

    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)

    return {
        "results": results,
        "dominant_trait": dominant_trait,
        "summary": summary,
        "word_count": len(text.split()),
        "traits_detected": sum(1 for s in scores.values() if s > 0)
    }


# ─────────────────────────────────────────────────────────────────────────────
# BUILD PERSONALITY SUMMARY
# Generates a natural language description of the person's personality
# based on their top scoring traits
# ─────────────────────────────────────────────────────────────────────────────
def build_summary(scores, dominant, keyword_matches):
    # Get top 2 traits
    sorted_traits = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top1 = sorted_traits[0][0]
    top2 = sorted_traits[1][0]

    summaries = {
        "Openness": "a creative and curious thinker who thrives on new ideas and learning",
        "Conscientiousness": "a highly organized and goal-driven professional who delivers results",
        "Extraversion": "a natural leader and communicator who energizes those around them",
        "Agreeableness": "a collaborative team player with strong empathy and interpersonal skills",
        "Emotional Stability": "a calm and resilient professional who performs well under pressure",
    }

    combo_insights = {
        ("Openness", "Conscientiousness"): "combining creativity with strong execution ability",
        ("Openness", "Extraversion"): "bringing innovative ideas with the charisma to champion them",
        ("Openness", "Agreeableness"): "pairing creative thinking with genuine care for others",
        ("Conscientiousness", "Extraversion"): "delivering results while inspiring and leading teams",
        ("Conscientiousness", "Emotional Stability"): "executing with precision even in high-pressure situations",
        ("Extraversion", "Agreeableness"): "building strong relationships through leadership and empathy",
    }

    combo_key = (top1, top2) if (top1, top2) in combo_insights else (top2, top1)
    combo = combo_insights.get(combo_key, "with a well-rounded professional profile")

    return f"This candidate appears to be {summaries[top1]}, {combo}. Their CV suggests strong {top1.lower()} tendencies, making them well-suited for roles that reward {PERSONALITY_KEYWORDS[top1]['description'].lower()}."


# ─────────────────────────────────────────────────────────────────────────────
# FLASK ROUTES
# Same concept as Project 3 — routes are URL endpoints
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main dashboard page"""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Receives the uploaded CV file from the browser,
    extracts text, runs personality analysis,
    returns results as JSON to the frontend
    """
    if "cv_file" not in request.files and "cv_text" not in request.form:
        return jsonify({"error": "No file or text provided"}), 400

    text = ""

    # Option 1: User uploaded a file
    if "cv_file" in request.files:
        file = request.files["cv_file"]
        if file.filename:
            text = extract_text(file)
            if text == "PDF_LIBRARY_MISSING":
                return jsonify({"error": "pdf_missing"}), 400

    # Option 2: User pasted text directly
    if not text and "cv_text" in request.form:
        text = request.form["cv_text"].strip()

    if not text or len(text.strip()) < 50:
        return jsonify({"error": "Text too short. Please provide a proper CV."}), 400

    # Run the personality analysis
    analysis = analyze_personality(text)
    return jsonify(analysis)


@app.route("/demo")
def demo():
    """
    Demo endpoint — analyzes a built-in sample CV
    so users can see the app working immediately
    """
    sample_cv = """
    John Smith - Software Engineer

    Professional Summary:
    Creative and innovative software engineer with 5 years of experience building
    scalable web applications. Passionate about learning new technologies and
    solving complex problems. Strong analytical and critical thinking skills.

    Experience:
    Senior Software Engineer - TechCorp (2021-Present)
    - Led a team of 6 developers to deliver a microservices architecture
    - Collaborated with cross-functional teams to design innovative solutions
    - Mentored junior developers and conducted code reviews
    - Managed project deadlines and delivered results consistently
    - Organized weekly team workshops and facilitated knowledge sharing

    Software Engineer - StartupXYZ (2019-2021)
    - Developed creative UI/UX solutions increasing user engagement by 40%
    - Implemented efficient algorithms reducing processing time by 60%
    - Supported team members and assisted in troubleshooting complex issues
    - Adapted quickly to changing requirements in a fast-paced environment

    Skills:
    Python, JavaScript, React, Flask, Machine Learning, Data Analysis,
    Team Leadership, Public Speaking, Problem Solving, Research,
    Agile Methodology, Project Management, Communication

    Education:
    BSc Computer Science - University of Technology (2019)
    Certified Scrum Master, AWS Solutions Architect

    Volunteer Work:
    Community coding instructor, teaching Python to underprivileged youth
    Organized hackathons and tech events for local developer community
    """
    analysis = analyze_personality(sample_cv)
    return jsonify(analysis)


if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True, port=5001)  # Note: port 5001 so it doesn't clash with Project 3i