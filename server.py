from flask import Flask, render_template, request, Response
import ollama

app = Flask(__name__)

# HOMEPAGE ROUTE (Fixes the "Not Found" error)
@app.route("/")
def home():
    return render_template("index.html")

# AI CHAT ROUTE (Handles the JavaScript data)
@app.route("/chat", methods=["POST"])
def chat():
    user_data = request.json
    user_message = user_data.get("message", "")

    def generate_chunks():
        stream = ollama.chat(
            model="llama3",
            messages=[{"role": "user", "content": user_message}],
            stream=True,
        )
        for chunk in stream:
            yield chunk["message"]["content"]

    return Response(generate_chunks(), mimetype="text/plain")

if __name__ == "__main__":
    app.run(debug=True, port=5000)