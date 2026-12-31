
import os
from flask import Flask, render_template
from config import Config
from models import db
from routes.auth import auth
from routes.main import main
from routes.cv import cv

instance_path = "/tmp/cv-maker-instance" if os.environ.get("VERCEL") else None

app = Flask(__name__, instance_path=instance_path)

os.makedirs(app.instance_path, exist_ok=True)

app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(auth)
app.register_blueprint(main)
app.register_blueprint(cv)

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
