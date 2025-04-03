from flask import render_template

from config import app
from flask import render_template


@app.route('/')
def index():
    return render_template('home/index.html')


if __name__ == '__main__':
    app.run(ssl_context=("certificates/cert.pem", "certificates/key.pem"))