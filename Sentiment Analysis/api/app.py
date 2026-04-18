import os
from flask import Flask
from api.routes import main

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "ui"),
    static_folder=os.path.join(BASE_DIR, "ui")
)

app.register_blueprint(main)

if __name__ == "__main__":
    print("Open in browser: http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)