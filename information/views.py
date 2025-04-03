from flask import Blueprint, render_template
from flask_login import login_required

information_bp = Blueprint('information', __name__, template_folder='templates')


@information_bp.route('/information')
@login_required
def information():
    return render_template('information/info.html')