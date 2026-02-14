from flask import Flask, render_template, request, redirect
from models import db, User
import openai
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///studygenie.db'
app.config['SECRET_KEY'] = 'secretkey'
db.init_app(app)

openai.api_key = os.getenv("OPENAI_API_KEY")

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    syllabus = request.form["syllabus"]
    time = request.form["time"]

    prompt = f"Create a daily study plan for {syllabus} with {time} hours per day."

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    plan = response.choices[0].message.content

    return render_template("dashboard.html", plan=plan)

if __name__ == "__main__":
    app.run(debug=True)

@app.route("/quiz", methods=["POST"])
def quiz():
    topic = request.form["topic"]

    prompt = f"Generate 5 MCQ questions with answers for {topic}"

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    quiz = response.choices[0].message.content

    return render_template("dashboard.html", plan=quiz)

