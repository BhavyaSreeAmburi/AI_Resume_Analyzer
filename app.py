from flask import Flask, render_template, request
import os
import re
from PyPDF2 import PdfReader

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =========================
# HOME PAGE
# =========================

@app.route("/")
def home():
    return render_template("index.html")


# =========================
# ANALYZE RESUME
# =========================

@app.route("/analyze", methods=["POST"])
def analyze():

    # Resume check
    if "resume" not in request.files:
        return "No resume uploaded"

    resume = request.files["resume"]

    if resume.filename == "":
        return "Please select a resume"

    # Job Description
    job_description = request.form.get("job_description", "")

    if not job_description.strip():
        return "Please enter a job description"


    # =========================
    # SAVE RESUME
    # =========================

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        resume.filename
    )

    resume.save(file_path)


    # =========================
    # EXTRACT PDF TEXT
    # =========================

    try:

        reader = PdfReader(file_path)

        resume_text = ""

        for page in reader.pages:

            text = page.extract_text()

            if text:
                resume_text += text + " "

    except Exception as e:

        return f"Could not read PDF: {e}"


    # Lowercase
    resume_text = resume_text.lower()
    job_text = job_description.lower()


    # =========================
    # SKILLS DATABASE
    # =========================

    skills = [

        "python",
        "java",
        "c++",
        "c",
        "sql",
        "html",
        "css",
        "javascript",

        "machine learning",
        "artificial intelligence",
        "deep learning",

        "pandas",
        "numpy",
        "scikit-learn",
        "tensorflow",
        "pytorch",

        "flask",
        "django",

        "git",
        "github",

        "power bi",
        "excel",

        "aws",
        "azure",

        "sap",
        "sap abap",

        "data science",
        "data analysis",

        "statistics",
        "nlp",
        "computer vision",

        "mysql",
        "mongodb",

        "rest api",
        "api",

        "linux",

        "communication",
        "problem solving"
    ]


    # =========================
    # DETECT RESUME SKILLS
    # =========================

    resume_skills = []

    for skill in skills:

        # Special handling for symbols
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, resume_text):

            resume_skills.append(skill)


    # =========================
    # DETECT JOB DESCRIPTION SKILLS
    # =========================

    job_skills = []

    for skill in skills:

        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, job_text):

            job_skills.append(skill)


    # =========================
    # MATCHED SKILLS
    # =========================

    matched_skills = []

    for skill in job_skills:

        if skill in resume_skills:

            matched_skills.append(skill)


    # =========================
    # MISSING SKILLS
    # =========================

    missing_skills = []

    for skill in job_skills:

        if skill not in resume_skills:

            missing_skills.append(skill)


    # =========================
    # SCORE
    # =========================

    if len(job_skills) > 0:

        score = round(
            len(matched_skills) / len(job_skills) * 100
        )

    else:

        # If no technical skills are found
        score = 0


    # =========================
    # SUGGESTIONS
    # =========================

    suggestions = []

    if missing_skills:

        suggestions.append(
            "Consider adding these skills: "
            + ", ".join(missing_skills)
        )

    if score < 40:

        suggestions.append(
            "Your resume has a low match with this job description."
        )

    elif score < 70:

        suggestions.append(
            "Your resume has a moderate match. Improve the missing skills."
        )

    elif score < 90:

        suggestions.append(
            "Your resume has a good match. Add the remaining skills for a stronger profile."
        )

    else:

        suggestions.append(
            "Excellent! Your resume strongly matches this job description."
        )


    # =========================
    # RESULT PAGE
    # =========================

    return render_template(
        "result.html",

        filename=resume.filename,

        score=score,

        skills=matched_skills,

        missing_skills=missing_skills,

        suggestions=suggestions
    )


# =========================
# START APPLICATION
# =========================

if __name__ == "__main__":

    app.run(debug=True)