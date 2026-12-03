from flask import Flask, request

app = Flask(__name__)


@app.route("/")
def index():
    return "App vulnerable de ejemplo - DevSecOps"


@app.route("/hello")
def hello():
    # VULNERABLE: la entrada del usuario se devuelve sin escapar (XSS reflejado)
    name = request.args.get("name", "Mundo")
    return f"<h1>Hola, {name}!</h1>"


if __name__ == "__main__":
    # VULNERABLE: debug=True expone el depurador de Werkzeug
    app.run(host="0.0.0.0", port=5000, debug=True)
