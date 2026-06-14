from flask import Flask, render_template, request, send_from_directory
from werkzeug.utils import secure_filename
from utils.gemini_service import ask_gemini, analyze_image
from utils.pdf_reader import extract_text
from utils.whisper_service import transcribe_audio
import html
import os
import re
import uuid

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev_secret_key_12345")

UPLOAD_FOLDER = os.path.join(app.root_path, "uploads")
AUDIO_FOLDER = os.path.join(UPLOAD_FOLDER, "audio")
IMAGE_FOLDER = os.path.join(UPLOAD_FOLDER, "images")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["AUDIO_FOLDER"] = AUDIO_FOLDER
app.config["IMAGE_FOLDER"] = IMAGE_FOLDER

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["AUDIO_FOLDER"], exist_ok=True)
os.makedirs(app.config["IMAGE_FOLDER"], exist_ok=True)

notes_text = ""
question_history = []


def service_error_message(action, error):
    message = str(error)
    if "API_KEY_INVALID" in message or "API key not valid" in message:
        return (
            f"{action} failed because the Gemini API key is invalid. "
            "Add a valid GEMINI_API_KEY in your .env file and restart Flask."
        )
    if "HF_TOKEN" in message:
        return (
            f"{action} failed because HF_TOKEN is missing. "
            "Add your Hugging Face token in .env and restart Flask."
        )
    return f"{action} failed. Check the terminal logs for details."


def parse_plan_items(plan_text):
    lines = [line.strip() for line in plan_text.splitlines() if line.strip()]
    items = [line for line in lines if re.match(r'^(Day\s*\d+|\d+\.|[\-•])', line, re.I)]
    if not items:
        items = lines[:min(len(lines), 8)]
    return items


def parse_flashcards(flashcards_text):
    items = []
    blocks = [block.strip() for block in re.split(r'\n\s*\n', flashcards_text.strip()) if block.strip()]

    for block in blocks:
        front = ""
        back = ""
        for line in block.splitlines():
            line = line.strip()
            if line.lower().startswith('front:'):
                front = line.split(':', 1)[1].strip()
            elif line.lower().startswith('back:'):
                back = line.split(':', 1)[1].strip()
        if front or back:
            items.append({'front': front, 'back': back})

    if not items:
        for block in blocks:
            lines = [line.strip() for line in block.splitlines() if line.strip()]
            if len(lines) >= 2:
                items.append({'front': lines[0], 'back': ' '.join(lines[1:])})

    return items

@app.route("/", methods=["GET", "POST"])
def home():
    global notes_text, question_history

    answer = ""
    summary = ""
    quiz = ""
    highlights = ""
    key_concepts = ""
    flashcards = ""
    study_plan = ""
    transcript = ""
    transcript_summary = ""
    image_analysis = ""
    image_url = ""
    mindmap = ""
    search_query = ""
    search_results = ""
    search_results_html = ""
    quiz_level = "medium"
    quiz_format = "mcq"
    plan_id = ""
    plan_items = []
    flashcards_items = []
    dashboard_points = 0
    dashboard_streak = 0
    question_history_local = []

    if request.method == "POST":
        if "pdf" in request.files:
            file = request.files["pdf"]
            if file.filename != "":
                path = os.path.join(app.config["UPLOAD_FOLDER"], secure_filename(file.filename))
                file.save(path)
                notes_text = extract_text(path)
                answer = "✅ PDF Uploaded Successfully!"
        elif "audio" in request.files:
            audio_file = request.files["audio"]
            if audio_file.filename != "":
                audio_path = os.path.join(app.config["AUDIO_FOLDER"], secure_filename(audio_file.filename))
                audio_file.save(audio_path)
                try:
                    transcript = transcribe_audio(audio_path)
                    if transcript:
                        prompt = f"""
                        Summarize this lecture transcript in 5 bullet points.

                        Transcript:
                        {transcript}
                        """
                        transcript_summary = ask_gemini(prompt)
                except Exception as error:
                    answer = service_error_message("Audio upload", error)
                    app.logger.warning(answer)
        elif "image" in request.files:
            image_file = request.files["image"]
            if image_file.filename != "":
                filename = secure_filename(image_file.filename)
                base, ext = os.path.splitext(filename)
                unique_filename = f"{base}-{uuid.uuid4().hex}{ext}"
                image_path = os.path.join(app.config["IMAGE_FOLDER"], unique_filename)
                image_file.save(image_path)
                image_url = f"/uploads/images/{unique_filename}"
                prompt = """
                Analyze this study image.

                If it contains notes, a diagram, a page, a board, or a question:
                - Extract the important text
                - Explain the key concepts clearly
                - Add short revision notes
                - Suggest 3 quiz questions
                """
                try:
                    image_analysis = analyze_image(image_path, prompt)
                    answer = "✅ Image uploaded and analyzed successfully."
                except Exception as error:
                    image_analysis = service_error_message("Image upload", error)
                    app.logger.warning(image_analysis)
        elif "question" in request.form:
            question = request.form["question"]
            prompt = f"""
            Use the study notes below to answer the question.

            Notes:
            {notes_text}

            Question:
            {question}

            Give a clear and student-friendly answer.
            """
            answer = ask_gemini(prompt)
        elif "summary" in request.form:
            prompt = f"""
            Summarize the following study notes.

            Notes:
            {notes_text}

            Provide:

            1. Key Points
            2. Important Concepts
            3. Exam Revision Notes
            4. Short Summary
            """
            summary = ask_gemini(prompt)
        elif "quiz" in request.form:
            quiz_level = request.form.get("quiz_level", "medium")
            quiz_format = request.form.get("quiz_format", "mcq")
            format_prompt = {
                "mcq": "Generate 8 multiple-choice questions with four options and the correct answer.",
                "true_false": "Generate 8 true/false questions with a one-line explanation for each answer.",
                "fill_blank": "Generate 8 fill-in-the-blank questions with the correct answer clearly shown.",
            }.get(quiz_format, "Generate 8 multiple-choice questions with four options and the correct answer.")

            prompt = f"""
            {format_prompt}

            Notes:
            {notes_text}

            Difficulty: {quiz_level.capitalize()}
            """
            quiz = ask_gemini(prompt)
        elif "highlights" in request.form:
            prompt = f"""
            Extract the most important highlights from these notes.
            Provide them as concise bullet points for quick review.

            Notes:
            {notes_text}
            """
            highlights = ask_gemini(prompt)
        elif "concepts" in request.form:
            prompt = f"""
            Generate key concept cards from these notes.
            Present 6 short headings with a one-sentence explanation each.

            Notes:
            {notes_text}
            """
            key_concepts = ask_gemini(prompt)
        elif "flashcards" in request.form:
            prompt = f"""
            Create 10 study flashcards from these notes.

            Notes:
            {notes_text}

            Format:

            Front: Question

            Back: Answer

            Keep answers short and easy to memorize.
            """
            flashcards = ask_gemini(prompt)
            flashcards_items = parse_flashcards(flashcards)
        elif "planner" in request.form:
            subjects = request.form.get("subjects", "")
            days = request.form.get("days", "")
            hours = request.form.get("hours", "")
            prompt = f"""
            Create a personalized study plan.

            Subjects:
            {subjects}

            Days Remaining:
            {days}

            Study Hours Per Day:
            {hours}

            Requirements:
            - Create a day-wise schedule
            - Balance all subjects
            - Include revision days
            - Student is a B.Tech student
            - Keep the plan realistic
            """
            study_plan = ask_gemini(prompt)
            plan_id = str(uuid.uuid4())
            plan_items = parse_plan_items(study_plan)
        elif "search_notes" in request.form:
            search_query = request.form.get("search_query", "").strip()
            if notes_text and search_query:
                matching = []
                for line in notes_text.splitlines():
                    if search_query.lower() in line.lower():
                        escaped = html.escape(line)
                        highlighted = re.sub(
                            re.escape(search_query),
                            lambda m: f"<mark>{m.group(0)}</mark>",
                            escaped,
                            flags=re.I,
                        )
                        matching.append(highlighted)
                if matching:
                    search_results_html = "\n".join(matching[:15])
                    search_results = "Found matches in your notes."
                else:
                    search_results = "No matches found."
            else:
                search_results = "Upload notes first to search inside them."
        elif "mindmap" in request.form:
            prompt = f"""
            Generate a clear topic mind map from the study notes below.
            Use a simple outline with main topics and subtopics.

            Notes:
            {notes_text}
            """
            mindmap = ask_gemini(prompt)

    if "question" in request.form and answer:
        question_history.insert(0, {"q": question, "a": answer})
        question_history = question_history[:5]

    if flashcards and not flashcards_items:
        flashcards_items = parse_flashcards(flashcards)
    if study_plan and not plan_items:
        plan_items = parse_plan_items(study_plan)
        plan_id = plan_id or str(uuid.uuid4())

    dashboard_points = min(120, len(plan_items) * 12)
    dashboard_streak = min(7, len(plan_items) // 2 + 1)
    question_history_local = question_history

    return render_template(
        "index.html",
        answer=answer,
        summary=summary,
        quiz=quiz,
        highlights=highlights,
        key_concepts=key_concepts,
        flashcards=flashcards,
        study_plan=study_plan,
        transcript=transcript,
        transcript_summary=transcript_summary,
        image_analysis=image_analysis,
        image_url=image_url,
        mindmap=mindmap,
        search_query=search_query,
        search_results=search_results,
        search_results_html=search_results_html,
        quiz_level=quiz_level,
        quiz_format=quiz_format,
        plan_id=plan_id,
        plan_items=plan_items,
        dashboard_points=dashboard_points,
        dashboard_streak=dashboard_streak,
        question_history=question_history_local,
        flashcards_items=flashcards_items,
        notes_text=notes_text
    )

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    app.run(debug=True)
