import re
import json
import threading
import webbrowser
from flask import Flask, request, jsonify

# ==================================================
# DATA - ONLY THESE QUESTIONS ARE ALLOWED
# ==================================================

data = [
    {'question': 'What is my name?', 'answer': 'Your name is Mohan.'},
    {'question': 'What is my age?', 'answer': 'Your age is 19.'},
    {'question': 'Where do I live?', 'answer': 'You live in Coimbatore, Tamil Nadu.'},
    {'question': 'What is my school name?', 'answer': 'Your school name is Government Higher Secondary School, Anukkur.'},
    {'question': 'What is my college name?', 'answer': 'Your college name is Kathir College of Engineering, Coimbatore.'},
    {'question': 'What is my department?', 'answer': 'Your department is B.E. CSE.'},
    {'question': 'What is my course?', 'answer': 'Your course is Artificial Intelligence and Machine Learning.'},
    {'question': 'What is my email?', 'answer': 'Your email is mohanrajmohanraj23022007@gmail.com.'},
    {'question': 'Where is my college?', 'answer': 'Your college is located in Neelambur, Coimbatore.'},
    {'question': 'What is my aim?', 'answer': 'My aim is to become a Software Engineer.'},
    {'question': 'What is my favourite food?', 'answer': 'My favourite food is biryani.'},
    {'question': 'What are my hobbies?', 'answer': 'My hobbies are craft work, listening to music and dancing.'},
]

print(len(data), "examples")


# ==================================================
# STRICT QUESTION MATCHING
# ==================================================

def normalize(q):
    q = q.lower().strip()
    q = re.sub(r"[^a-z0-9\s]", "", q)
    q = re.sub(r"\s+", " ", q)
    return q


# Create dictionary ONLY from DATA
QMAP = {
    normalize(item["question"]): item["answer"]
    for item in data
}


def ask(question):

    if not isinstance(question, str):
        return "Something went wrong"

    question = normalize(question)

    # Exact matching only
    if question in QMAP:
        return QMAP[question]

    # Reject every other question
    return "Something went wrong"


# ==================================================
# FLASK APPLICATION
# ==================================================

app = Flask(__name__)


HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Mohan AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #F3EBDD;
    color: #10272B;
}

.container {
    max-width: 850px;
    height: 100vh;
    margin: auto;
    padding: 15px;
    display: flex;
    flex-direction: column;
}

header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 15px 5px;
}

.logo {
    width: 48px;
    height: 48px;
    background: #0F2A2E;
    color: #F2A93B;
    border-radius: 50%;
    display: grid;
    place-items: center;
    font-size: 24px;
    font-weight: bold;
}

h2 {
    margin: 0;
}

.status {
    color: #198754;
    font-size: 13px;
    margin-top: 5px;
}

#messages {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 15px 5px;
}

.message {
    max-width: 80%;
    padding: 13px 17px;
    border-radius: 17px;
    line-height: 1.5;
    overflow-wrap: anywhere;
}

.user {
    align-self: flex-end;
    background: #0F2A2E;
    color: white;
}

.bot {
    align-self: flex-start;
    background: #FBF7EF;
    border: 1px solid #E6DCC8;
}

.chips {
    display: flex;
    gap: 8px;
    overflow-x: auto;
    padding: 10px 0;
}

.chips button {
    flex: none;
    border: 1px solid #0F2A2E;
    background: #FBF7EF;
    color: #0F2A2E;
    padding: 11px 15px;
    border-radius: 25px;
    cursor: pointer;
}

form {
    display: flex;
    gap: 10px;
    padding: 10px 0;
}

input {
    flex: 1;
    min-width: 0;
    padding: 15px;
    border: 2px solid #D9CDB4;
    border-radius: 14px;
    font-size: 15px;
}

.send {
    background: #F2A93B;
    border: none;
    border-radius: 14px;
    padding: 0 22px;
    font-weight: bold;
    cursor: pointer;
}

@media(max-width: 500px) {
    .message {
        max-width: 92%;
    }
}
</style>
</head>

<body>

<div class="container">

<header>
    <div class="logo">M</div>
    <div>
        <h2>Mohan AI</h2>
        <div class="status">● Online</div>
    </div>
</header>

<div id="messages" aria-live="polite">
    <div class="message bot">
        Vanakkam! 👋 Ask me anything about Mohan.
    </div>
</div>

<div class="chips" id="chips"></div>

<form id="chatForm">
    <input
        id="question"
        placeholder="Ask anything about Mohan..."
        autocomplete="off"
        required
    >
    <button class="send" type="submit">Ask</button>
</form>

</div>

<script>

const questions = __QUESTIONS__;

const messages = document.getElementById("messages");
const input = document.getElementById("question");
const form = document.getElementById("chatForm");
const chips = document.getElementById("chips");

function addMessage(text, type) {
    const div = document.createElement("div");
    div.className = "message " + type;
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
}

async function sendQuestion(question) {

    question = question.trim();

    if (!question) return;

    addMessage(question, "user");

    try {

        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        const result = await response.json();

        addMessage(result.answer, "bot");

    } catch (error) {

        addMessage("Something went wrong", "bot");

    }
}

questions.forEach(question => {

    const button = document.createElement("button");

    button.type = "button";
    button.textContent = question;

    button.onclick = () => sendQuestion(question);

    chips.appendChild(button);

});

form.addEventListener("submit", function(e) {

    e.preventDefault();

    sendQuestion(input.value);

    input.value = "";
    input.focus();

});

</script>

</body>
</html>
"""


PAGE = HTML.replace(
    "__QUESTIONS__",
    json.dumps([item["question"] for item in data])
)


# ==================================================
# HOME ROUTE
# ==================================================

@app.route("/")
def home():
    return PAGE


# ==================================================
# ASK ROUTE
# ==================================================

@app.route("/ask", methods=["POST"])
def ask_route():

    try:

        req = request.get_json(silent=True) or {}
        question = req.get("question", "")

        answer = ask(question)

        print("Question:", question)
        print("Answer:", answer)

        return jsonify({"answer": answer})

    except Exception:

        return jsonify({
            "answer": "Something went wrong"
        })


# ==================================================
# RUN SERVER
# ==================================================

if __name__ == "__main__":

    URL = "http://127.0.0.1:5000"

    print("================================")
    print("       MOHAN AI STARTED")
    print("================================")
    print("Total Data:", len(data))
    print("Only DATA questions are allowed")
    print("Other questions: Something went wrong")
    print("Website:", URL)

    threading.Timer(
        1.5,
        lambda: webbrowser.open(URL)
    ).start()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )