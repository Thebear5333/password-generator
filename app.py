from flask import Flask, render_template_string, request
import random
import string
import json
import os

app = Flask(__name__)

# File to save generated passwords
HISTORY_FILE = "passwords.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return []

def save_password(password):
    history = load_history()
    history.append(password)
    # Keep only last 20 passwords
    history = history[-20:]
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f)

PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Password Generator</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #1a1a2e, #16213e);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .card {
            background: white;
            border-radius: 20px;
            padding: 40px;
            width: 90%;
            max-width: 450px;
            text-align: center;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 { color: #1a1a2e; margin-bottom: 10px; font-size: 24px; }
        p.subtitle { color: #888; margin-bottom: 20px; font-size: 14px; }
        .password-box {
            background: #f5f5f5;
            border-radius: 10px;
            padding: 20px;
            font-size: 18px;
            font-weight: bold;
            color: #1a1a2e;
            word-break: break-all;
            margin-bottom: 20px;
            min-height: 60px;
        }
        .options {
            text-align: left;
            margin-bottom: 15px;
            background: #f9f9f9;
            padding: 15px;
            border-radius: 10px;
        }
        .options label {
            display: flex;
            align-items: center;
            gap: 10px;
            margin: 8px 0;
            color: #444;
            font-size: 14px;
            cursor: pointer;
        }
        input[type=checkbox] { width: 16px; height: 16px; accent-color: #4CAF50; }
        input[type=range] { width: 100%; margin: 10px 0; accent-color: #4CAF50; }
        .length-display { color: #4CAF50; font-weight: bold; font-size: 18px; }
        button {
            background: linear-gradient(135deg, #4CAF50, #2e7d32);
            color: white;
            border: none;
            padding: 15px 40px;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            width: 100%;
            margin-top: 10px;
        }
        button:hover { opacity: 0.9; }
        .history {
            margin-top: 20px;
            text-align: left;
        }
        .history h3 { color: #1a1a2e; margin-bottom: 10px; font-size: 16px; }
        .history-item {
            background: #f5f5f5;
            padding: 8px 12px;
            border-radius: 8px;
            margin: 5px 0;
            font-size: 13px;
            color: #333;
            word-break: break-all;
        }
    </style>
</head>
<body>
    <div class="card">
        <h1>🔐 Password Generator</h1>
        <p class="subtitle">Generate strong & secure passwords instantly</p>
        <div class="password-box">{{ password }}</div>

        <div class="options">
            <label><input type="checkbox" id="useLetters" checked> Uppercase & Lowercase Letters (A-Z)</label>
            <label><input type="checkbox" id="useNumbers" checked> Numbers (0-9)</label>
            <label><input type="checkbox" id="useSymbols" checked> Symbols (!@#$...)</label>
        </div>

        <label>Password Length: <span class="length-display" id="lengthVal">12</span></label>
        <input type="range" id="length" min="6" max="32" value="12"
               oninput="document.getElementById('lengthVal').innerText=this.value">

        <button onclick="generate()">⚡ Generate New Password</button>

        {% if history %}
        <div class="history">
            <h3>📋 Last Generated Passwords:</h3>
            {% for p in history %}
            <div class="history-item">{{ p }}</div>
            {% endfor %}
        </div>
        {% endif %}
    </div>
    <script>
        function generate() {
            let length = document.getElementById("length").value;
            let letters = document.getElementById("useLetters").checked ? 1 : 0;
            let numbers = document.getElementById("useNumbers").checked ? 1 : 0;
            let symbols = document.getElementById("useSymbols").checked ? 1 : 0;
            window.location.href = "/?length=" + length +
                "&letters=" + letters +
                "&numbers=" + numbers +
                "&symbols=" + symbols;
        }
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    length = request.args.get("length", 12, type=int)
    use_letters = request.args.get("letters", 1, type=int)
    use_numbers = request.args.get("numbers", 1, type=int)
    use_symbols = request.args.get("symbols", 1, type=int)

    # Build character set based on user choices
    characters = ""
    if use_letters:
        characters += string.ascii_letters
    if use_numbers:
        characters += string.digits
    if use_symbols:
        characters += string.punctuation

    # Default to letters if nothing selected
    if not characters:
        characters = string.ascii_letters

    password = "".join(random.choice(characters) for _ in range(length))

    # Save to history
    save_password(password)
    history = load_history()[-5:]

    return render_template_string(PAGE, password=password, history=history)

if __name__ == "__main__":
    app.run(debug=True)
