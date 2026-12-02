from flask import Flask, render_template, jsonify
import subprocess
import sys
import os

app = Flask(__name__)

@app.route('/')
def Home():
    return render_template('website.html')

@app.route('/run-app', methods=['POST'])
def run_app():
    try:
        subprocess.Popen([sys.executable, 'main.py'])
        return jsonify({'message': 'Applicatio launched!'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
