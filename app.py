from flask import Flask, render_template, request, redirect, url_for, session,send_from_directory
import sqlite3
import io
import base64
import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt
import os
from werkzeug.utils import secure_filename
from openpyxl import Workbook
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB


app = Flask(__name__)
app.secret_key = "face_verification_key"

# ---------------- INIT DB ----------------
def init_db():
    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            regno TEXT,
            year INTEGER,
            subject TEXT,
            q1 TEXT,
            q2 TEXT,
            q3 TEXT,
            q4 TEXT,
            q5 TEXT,
            q6 TEXT,
            q7 TEXT,
            q8 TEXT,
            q9 TEXT,
            q10 TEXT,
            q11 TEXT,
            q12 TEXT,
            q13 TEXT,
            q14 TEXT,
            q15 TEXT,
            q16 TEXT,
            q17 TEXT,
            q18 TEXT,
            q19 TEXT,
            q20 TEXT,
            suggestion TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            regno TEXT PRIMARY KEY,
            year INTEGER
        )
    """)

    cursor.execute("INSERT OR IGNORE INTO students VALUES ('23BGE2374', 3)")
    cursor.execute("INSERT OR IGNORE INTO students VALUES ('23BG1588', 3)")
    cursor.execute("INSERT OR IGNORE INTO students VALUES ('23BG1583', 3)")
    cursor.execute("INSERT OR IGNORE INTO students VALUES ('23BG1562', 3)")
    cursor.execute("INSERT OR IGNORE INTO students VALUES ('23BG1571', 3)")
    cursor.execute("INSERT OR IGNORE INTO students VALUES ('25BG123', 1)")
    cursor.execute("INSERT OR IGNORE INTO students VALUES ('24BG123', 2)")


    conn.commit()
    conn.close()


init_db()

# Upload folder config
app.config['UPLOAD_FOLDER'] = "uploads"
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Max 16MB upload

# ---------------- STEP 1: LOGIN SELECTION ----------------
@app.route("/")
def index():
    return render_template("index.html")  # Student/Admin selection page

# ---------------- STEP 2: ADMIN LOGIN ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == "admin" and password == "admin123":
            return redirect(url_for("admin_dashboard"))
        else:
            return "<h3>Invalid credentials</h3>"
    return render_template("admin_login.html")

# ---------------- STEP 3: STUDENT LOGIN ----------------
@app.route("/student", methods=["GET", "POST"])
def student_login():
    error = None

    if request.method == "POST":
        regno = request.form["regno"]
        year = request.form["year"]

        conn = sqlite3.connect("feedback.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM students WHERE regno = ? AND year = ?",
            (regno, year)
        )

        student = cursor.fetchone()
        conn.close()

        if student:
            session["regno"] = regno
            session["year"] = year
            return redirect(url_for("face_verify"))
        else:
            error = "Invalid Register Number or Year"

    return render_template("student_login.html", error=error)


# ---------------- FACE VERIFICATION ----------------
@app.route("/face_verify")
def face_verify():
    if "regno" not in session or "year" not in session:
        return redirect(url_for("student_login"))
    return render_template("face_verify.html")


# ---------------- SUBJECTS SELECTION ----------------
@app.route("/subjects/<year>", methods=["GET", "POST"])
def subjects(year):

    subjects_dict = {
        "1": ["C & C++", "Digital and Computer Architecture", "Data Structure", "Discrete Mathematics"],
        "2": ["Python & DBMS", "Operational Research", "Operating System", "Security in IT"],
        "3": ["Java", "Computer Networks", "Software Engineering", "Data Science", "PHP", "Cloud Computing", "Big Data"]
    }

    subjects_list = subjects_dict.get(year, [])

    if request.method == "POST":
        # ✅ MUST MATCH HTML name="subject"
        selected_subjects = request.form.getlist("subject")

        # store as comma separated string
        session["subject"] = ",".join(selected_subjects)

        return redirect(url_for("feedback"))

    return render_template("subjects.html", subjects=subjects_list, year=year)


# ---------------- FEEDBACK FORM ----------------
# ---------------- FEEDBACK FORM ----------------
@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":

        # Get student info from session
        regno = session.get("regno")
        year = session.get("year")

        # Get selected subjects from session
        # Example stored value: "Java,Python"
        subjects = session.get("subject", "").split(",")

        # Get answers from form
        q1 = request.form.get("q1")
        q2 = request.form.get("q2")
        q3 = request.form.get("q3")
        q4 = request.form.get("q4")
        q5 = request.form.get("q5")
        q6 = request.form.get("q6")
        q7 = request.form.get("q7")
        q8 = request.form.get("q8")
        q9 = request.form.get("q9")
        q10 = request.form.get("q10")
        q11 = request.form.get("q11")
        q12 = request.form.get("q12")
        q13 = request.form.get("q13")
        q14 = request.form.get("q14")
        q15 = request.form.get("q15")
        q16 = request.form.get("q16")
        q17 = request.form.get("q17")
        q18 = request.form.get("q18")
        q19 = request.form.get("q19")
        q20 = request.form.get("q20")

        suggestion = request.form.get("suggestion", "")

        # Connect DB
        conn = sqlite3.connect("feedback.db")
        cursor = conn.cursor()

        # Insert ONE ROW for EACH subject
        for subject in subjects:
            cursor.execute("""
                INSERT INTO feedback
                (regno, year, subject, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, q13, q14, q15, q16, q17, q18, q19, q20, suggestion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                regno,
                year,
                subject.strip(),
                q1,
                q2,
                q3,
                q4,
                q5,
                q6,
                q7,
                q8,
                q9,
                q10,
                q11,
                q12,
                q13,
                q14,
                q15,
                q16,
                q17,
                q18,
                q19,
                q20,
                suggestion
            ))

        conn.commit()
        conn.close()

        return redirect(url_for("success"))

    return render_template("feedback.html")



# ---------------- FEEDBACK SUCCESS ----------------


@app.route("/success") 
def success():
    return render_template("success.html")


# ---------------- ML ANALYSIS FUNCTION ----------------
def analyze_sentiments_ml(suggestions):

    if not suggestions:
        return [], {}

    # Better training dataset
    train_data = [
        ("very good ", "positive"),
        ("excellent teaching", "positive"),
        ("very satisfied", "positive"),
        ("good explanation", "positive"),
        ("nice subject", "positive"),
        ("bad experience", "negative"),
        ("poor teaching", "negative"),
        ("not superificial", "negative"),
        ("very difficult subject", "negative"),
        ("worst experience", "negative"),
        ("average performance", "neutral"),
        ("okay subject", "neutral"),
        ("normal teaching", "neutral"),
    ]

    df = pd.DataFrame(train_data, columns=["text", "sentiment"])

    # Vectorize
    vectorizer = TfidfVectorizer(stop_words="english")
    X = vectorizer.fit_transform(df["text"])
    y = df["sentiment"]

    # Train model
    model = MultinomialNB()
    model.fit(X, y)

    # Predict
    test_X = vectorizer.transform(suggestions)
    predictions = model.predict(test_X)

    # Count results
    sentiment_count = Counter(predictions)

    analyzed = list(zip(suggestions, predictions))

    return analyzed, sentiment_count



   #ADMINDASHBOARD
@app.route("/admin_dashboard")
def admin_dashboard():
    selected_subject = request.args.get("subject", "All")

    SUBJECTS = [
        "C & C++", "Digital and Computer Architecture", "Data Structure",
        "Discrete Mathematics", "Python & DBMS", "Operational Research",
        "Operating System", "Security in IT", "Java", "Computer Networks",
        "Software Engineering", "Data Science", "PHP",
        "Cloud Computing", "Big Data"
    ]

    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()

    if selected_subject == "All":
        cursor.execute("""
            SELECT q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,suggestion
            FROM feedback
        """)
    else:
        cursor.execute("""
            SELECT q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16,q17,q18,q19,q20,suggestion
            FROM feedback
            WHERE subject = ?
        """, (selected_subject,))

    rows = cursor.fetchall()
    conn.close()

    SCORE_MAP = {
        "Strongly Agree": 5,
        "Agree": 4,
        "Neutral": 3,
        "Disagree": 2,
        "Strongly Disagree": 1
    }

    total_score = 0
    total_answers = 0
    distribution = {k: 0 for k in SCORE_MAP}
    suggestions = []

    for row in rows:
        for ans in row[:20]:
            if ans in SCORE_MAP:
                total_score += SCORE_MAP[ans]
                total_answers += 1
                distribution[ans] += 1

        if row[20] and row[20].strip():
            suggestions.append(row[20])

    average = round((total_score / (total_answers * 5)) * 100, 2) if total_answers else 0

    # ---------------- PIE CHART ----------------
    chart_url = None
    if sum(distribution.values()) > 0:
        labels = []
        sizes = []

        for k, v in distribution.items():
            if v > 0:
                labels.append(k)
                sizes.append(v)

        plt.figure()
        plt.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=90)
        plt.axis("equal")

        img = io.BytesIO()
        plt.savefig(img, format="png")
        img.seek(0)
        chart_url = base64.b64encode(img.getvalue()).decode()
        plt.close()

    # ---------------- ML SENTIMENT ANALYSIS ----------------
    # ---------------- ML SENTIMENT ANALYSIS ----------------
    analyzed_suggestions = []
    sentiment_data = {"positive": 0, "negative": 0, "neutral": 0}

    if suggestions:
        analyzed_suggestions, sentiment_data = analyze_sentiments_ml(suggestions)

    print("RAW suggestions:", suggestions)
    print("ANALYZED:", analyzed_suggestions)
    print("SENTIMENT DATA:", sentiment_data)

    return render_template(
        "admin_dashboard.html",
        subjects=SUBJECTS,
        selected_subject=selected_subject,
        average=average,
        chart_url=chart_url,
        suggestions=analyzed_suggestions,
        sentiment_data=sentiment_data
    )




   
# ---------------- DOWNLOAD FEEDBACK ----------------
@app.route("/download_feedback")
def download_feedback():
    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT regno, year, subject, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, q13, q14, q15, q16, q17, q18, q19, q20, suggestion
        FROM feedback
    """)
    rows = cursor.fetchall()
    conn.close()

    wb = Workbook()
    ws = wb.active
    ws.title = "Student Feedback"
    ws.append([
        "RegNo", "Year", "Subject", "Q1", "Q2", "Q3", "Q4", "Q5",  "Q6", "Q7", "Q8", "Q9", "Q10", "Q11",  "Q12", "Q13", "Q14", "Q15", "Q16", "Q17", "Q18", "Q19", "Q20","Suggestion"    ])
    for row in rows:
        ws.append(row)

    file_path = "feedback.xlsx"
    wb.save(file_path)

    return send_from_directory(directory=".", path=file_path, as_attachment=True)

# ---------------- CLEAR FEEDBACK ----------------
@app.route("/clear_feedback")
def clear_feedback():
    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM feedback")
    conn.commit()
    conn.close()
    return "<h3>✅ All feedback cleared successfully</h3><a href='/admin_dashboard'>Back</a>"



# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)


