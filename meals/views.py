from flask import Blueprint, render_template

meals_bp = Blueprint('meals', __name__, template_folder='templates')

@meals_bp.route('/meals')
def meals():
    return render_template('meals/meals.html')