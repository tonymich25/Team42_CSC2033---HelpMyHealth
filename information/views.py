from flask import Blueprint, render_template

information_bp = Blueprint('information', __name__, template_folder='templates')

@information_bp.route('/information')
def information():
    return render_template('information/info.html')