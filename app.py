from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Docker Funcionando!!!"

@app.route("/login")
def login():
    return "Tela de login!!!"

if __name__ == "__main__":
    app.run(host= "0.0.0.0", port=5000)