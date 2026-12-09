from flask import Flask, render_template, request
import subprocess
import sys
import os
import json

app = Flask(__name__)

BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))

@app.route("/")
def home():
    return render_template("website.html", message=None, error=None)

@app.route("/run-app", methods=["POST"])
def run_app():
    # Get the information entered on the website
    event_data = request.form.to_dict()
    # Check that the required information has been entered
    if not event_data.get("city"):
        return render_template("website.html", error="Please enter a city.", message=None)
    if not event_data.get("eventDate"):
        return render_template("website.html", error="Please enter an event date.", message=None)
    if not event_data.get("eventTime"):
        return render_template("website.html", error="Please enter an event time.", message=None)
    if not event_data.get("eventType"):
        return render_template("website.html", error="Please enter an event type.", message=None)
    try:
        # Open the desktop weather application
        subprocess.Popen([sys.executable, os.path.join(BASE_FOLDER, "main.py"), json.dumps(event_data)], cwd=BASE_FOLDER)
        return render_template("website.html", message="Success! Your weather application has opened.", error=None)
    except Exception as error:
        return render_template("website.html", error="The application could not open: " + str(error), message=None)

if __name__ == "__main__":
    app.run(debug=False)
