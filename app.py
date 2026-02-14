from flask import Flask, render_template, request
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import os

app = Flask(__name__)

# Store quiz answers and progress
current_answers = []
progress_scores = []


# ---------------------------------------------------
# HOME
# ---------------------------------------------------
@app.route("/")
def home():
    return render_template("dashboard.html")


# ---------------------------------------------------
# TIME-BASED STUDY PLAN GENERATOR
# ---------------------------------------------------
@app.route("/generate", methods=["POST"])
def generate():
    syllabus = request.form.get("syllabus")
    hours_per_day = int(request.form.get("time"))

    topics = syllabus.split("\n")
    topics = [t.strip() for t in topics if t.strip() != ""]

    start_time = datetime.strptime("09:00", "%H:%M")

    plan = "📅 Personalized Time-Based Study Plan\n\n"

    day = 1
    topic_index = 0

    while topic_index < len(topics):
        plan += f"Day {day}:\n"

        current_time = start_time
        hours_used = 0

        while hours_used < hours_per_day and topic_index < len(topics):

            end_time = current_time + timedelta(hours=1)

            plan += f"{current_time.strftime('%I:%M %p')} - {end_time.strftime('%I:%M %p')} → {topics[topic_index]}\n"

            current_time = end_time + timedelta(minutes=15)  # 15 min break
            hours_used += 1
            topic_index += 1

        plan += "\n"
        day += 1

    plan += "Final Day: Revision + Practice Tests"

    return render_template("dashboard.html", plan=plan)


# ---------------------------------------------------
# QUIZ GENERATOR (MCQ BASED)
# ---------------------------------------------------
@app.route("/quiz", methods=["POST"])
def quiz():
    global current_answers

    topic = request.form.get("topic")

    questions = [
        {
            "q": f"What is the main goal of {topic}?",
            "options": ["A) Decoration", "B) Problem Solving", "C) Painting", "D) Sleeping"],
            "answer": "B"
        },
        {
            "q": f"Which is a core concept in {topic}?",
            "options": ["A) Algorithm", "B) Singing", "C) Drawing", "D) Dancing"],
            "answer": "A"
        },
        {
            "q": f"Why is {topic} important?",
            "options": ["A) Efficiency", "B) Noise", "C) Color", "D) Size"],
            "answer": "A"
        }
    ]

    current_answers = [q["answer"] for q in questions]

    quiz_text = "📝 Quiz Questions\n\n"

    for i, q in enumerate(questions, 1):
        quiz_text += f"{i}. {q['q']}\n"
        for option in q["options"]:
            quiz_text += option + "\n"
        quiz_text += "\n"

    return render_template("dashboard.html", plan=quiz_text)


# ---------------------------------------------------
# QUIZ SCORING LOGIC
# ---------------------------------------------------
@app.route("/submit-quiz", methods=["POST"])
def submit_quiz():
    global progress_scores

    user_input = request.form.get("answers").upper().replace(" ", "")
    user_answers = user_input.split(",")

    score = 0

    for i in range(len(current_answers)):
        if i < len(user_answers) and user_answers[i] == current_answers[i]:
            score += 1

    progress_scores.append(score)

    result = f"""
✅ Quiz Result

Correct Answers: {current_answers}
Your Answers: {user_answers}

Your Score: {score}/3

Keep Practicing 👍
"""

    return render_template("dashboard.html", plan=result)


# ---------------------------------------------------
# PROGRESS CHART
# ---------------------------------------------------
@app.route("/progress")
def progress():

    if not progress_scores:
        return render_template("dashboard.html", plan="No quiz attempts yet.")

    if not os.path.exists("static"):
        os.makedirs("static")

    plt.figure()
    plt.plot(progress_scores)
    plt.title("Quiz Progress Over Attempts")
    plt.xlabel("Attempt Number")
    plt.ylabel("Score")
    plt.savefig("static/progress.png")
    plt.close()

    return render_template("progress.html")


# ---------------------------------------------------
# RUN APP
# ---------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
