from nicegui import ui, app, events
import tempfile, os, base64, random, requests, json, csv
from datetime import datetime
from functools import wraps

users = {"admin": "1234"}
courses = ["Math", "Physics"]
sessions = {}


# To require a login when accessing an endpoint, taken from nicegui documentation
def require_login(func):
    @wraps(func)
    def wrapper(*a, **kw):
        if not app.storage.user.get("username"):
            ui.navigate.to("/")
            return
        return func(*a, **kw)
    return wrapper

# AI and pdf processing stuff
def encode_pdf_to_base64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def generate_quiz(api_key: str, pdf_path: str):
    assert api_key
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    messages = [
        {"role": "system", "content": "You are a quiz generator."},
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "Read the attached PDF and make 3 multiple choice questions "
                        "(3 options each). Return strictly JSON array (no markdown): "
                        "[{\"question\": str, \"options\": [str,str,str], \"answer\": str}]"
                    ),
                },
                {
                    "type": "file",
                    "file": {
                        "filename": os.path.basename(pdf_path),
                        "file_data": f"data:application/pdf;base64,{encode_pdf_to_base64(pdf_path)}",
                    },
                },
            ],
        },
    ]
    payload = {"model": "google/gemini-2.0-flash-001", "messages": messages}

    send = requests.post("https://openrouter.ai/api/v1/chat/completions",
                         headers=headers, json=payload)
    raw = send.json()["choices"][0]["message"]["content"]
    cleaned = raw.strip("` \n").replace("json", "").strip()
    return json.loads(cleaned)


# admin page
@ui.page("/")
def admin_page():
    ui.label("Teacher Login").classes("text-2xl mb-4")
    u = ui.input("Username")
    p = ui.input("Password", password=True)

    def login():
        if users.get(u.value) == p.value:
            app.storage.user["username"] = u.value
            ui.navigate.to("/dashboard")
        else:
            ui.notify("Invalid credentials", color="negative")
    ui.button("Login", on_click=login, color="primary")
    ui.button("Student Login", on_click=lambda: ui.navigate.to("/student"), color="accent").classes("mt-4")


@ui.page("/dashboard")
@require_login
def dashboard():
    new_name = ui.input("New Course Name")
    ui.button("Add Course",
              on_click=lambda: courses.append(new_name.value.strip()) or ui.navigate.to(f"/course/{new_name.value.strip()}"),
              color="primary")
    ui.separator()
    for c in courses:
        ui.button(f"Enter {c}", on_click=lambda c=c: ui.navigate.to(f"/course/{c}"),
                  color="accent").classes("m-1")


@ui.page("/course/{course_name}")
@require_login
def course_page(course_name: str):
    # generate classcode, 6 digits
    code = f"{random.randint(0, 999999):06d}"
    # create session
    sessions[code] = {"course": course_name, "questions": [], "answers": [],
                      "submissions": {}, "files": []}

    ui.label(f"Course: {course_name} | Code: {code}").classes("text-2xl mb-4")

    uploaded_files = []
    # upload files, taken from nicegui documentation
    async def on_upload(e: events.UploadEventArguments):
        temp_path = os.path.join(tempfile.gettempdir(), e.file.name)
        await e.file.save(temp_path)
        uploaded_files.append(temp_path)
        sessions[code]["files"].append(temp_path)
        ui.notify(f"Uploaded {e.file.name}", color="positive")

    ui.upload(label="Upload Lecture PDF(s)", multiple=True,
              auto_upload=True, on_upload=on_upload)

    status = ui.label("")

    async def on_generate():
        if not uploaded_files:
            ui.notify("Please upload a PDF first.", color="negative")
            return

        status.set_text("Generating quiz... please wait")
        try:
            q = generate_quiz(os.environ.get("OR_KEY"), uploaded_files[-1])
            sessions[code]["questions"] = q
            sessions[code]["answers"] = [x["answer"] for x in q]
            status.set_text("Quiz ready")
            ui.notify(f"{len(q)} questions created", color="positive")
            refresh_table()
        except Exception as e:
            status.set_text(f"❌ Error: {e}")
            ui.notify(str(e), color="negative")

    ui.button("Generate Quiz", on_click=on_generate, color="primary").classes("mt-2")
    ui.separator()

    ui.label("Student Submissions").classes("text-lg mt-2")

    def get_rows():
        subs = sessions[code]["submissions"]
        return [
            {"Name": n, "Score": d["score"], "Attempts": d["attempts"], "Timestamp": d["timestamp"]}
            for n, d in subs.items()
        ]

    table = ui.table(
        columns=[
            {"name": "Name", "label": "Student", "field": "Name"},
            {"name": "Score", "label": "Score", "field": "Score"},
            {"name": "Attempts", "label": "Attempts", "field": "Attempts"},
            {"name": "Timestamp", "label": "Submitted", "field": "Timestamp"},
        ],
        rows=get_rows(),
        row_key="Name",
    )

    def refresh_table():
        table.rows = get_rows()

    ui.button("Export CSV", color="secondary")
    ui.button("Refresh Table", on_click=refresh_table, color="accent")
    ui.button("Back", on_click=lambda: ui.navigate.to("/dashboard"))

@ui.page("/student")
def student_login_page():
    ui.label("Student Login").classes("text-2xl mb-4")
    name = ui.input("Your Name")
    code_in = ui.input("Class Code")
    ui.button("Join Quiz", on_click=lambda: join_class(code_in.value, name.value), color="primary")

def join_class(code, name):
    code = code.strip()
    name = name.strip()

    if not name:
        ui.notify("Enter your name.", color="warning")
        return
    if code not in sessions or not sessions[code]["questions"]:
        ui.notify("Invalid or inactive code.", color="warning")
        return
    ui.navigate.to(f"/quiz/{code}/{name}")

@ui.page("/quiz/{code}/{name}")
def student_quiz(code: str, name: str):
    if code not in sessions:
        ui.label("Invalid or expired class code").classes("text-red-600")
        return

    # get all info from session up
    session = sessions[code]
    subs = session["submissions"]
    qs = session["questions"]
    answers = session["answers"]

    ui.label(f"{session['course']} – {name}").classes("text-xl mb-4")
    picks = {}
    for i, q in enumerate(qs):
        ui.label(q["question"])
        picks[i] = ui.select(q["options"], label="Select your answer")

    def submit():
        score = sum(picks[i].value == answers[i] for i in range(len(qs)))
        subs.setdefault(name, {"attempts": 0, "score": 0, "timestamp": ""})
        s = subs[name]
        s["attempts"] += 1
        s["score"] = max(s["score"], score)
        s["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ui.notify(f"Attempt {s['attempts']}: {score}/{len(qs)} correct", color="info")
        if score == len(qs):
            ui.notify("Full mark!", color="positive")
        elif s["attempts"] >= 3:
            ui.notify("No more tries!", color="negative")

    ui.button("Submit Answers", on_click=submit, color="primary")

ui.run(storage_secret="wow", port=8089, title="AttendTest - Quiz Gen", dark=False)