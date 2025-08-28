from flask import Flask, request, jsonify

app = Flask(__name__)

# Example data store
messages = []

@app.route("/")
def index():
    return "Hello from Flask!"

@app.route("/api/echo", methods=["GET"])
def echo():
    msg = request.args.get("msg", "")
    return jsonify({"you_sent": msg})

@app.route("/api/messages", methods=["POST"])
def add_message():
    content = request.json
    messages.append(content)
    return jsonify({"status": "ok", "count": len(messages)})

@app.route("/api/messages", methods=["GET"])
def get_messages():
    return jsonify(messages)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)