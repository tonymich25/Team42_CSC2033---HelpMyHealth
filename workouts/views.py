from flask import Blueprint, render_template
from workouts.forms import WorkoutPlanForm
from config import WorkoutPlan, db
from sqlalchemy import desc
from flask_login import current_user


workouts_bp = Blueprint('workouts', __name__, template_folder='templates')

@workouts_bp.route('/workouts', methods=['GET', 'POST'])
def workouts():
    # Declaring the form
    form = WorkoutPlanForm()

    # Retrieving workout plan
    workout_plan = WorkoutPlan.query.filter_by(user_id=current_user.id).first()
    # Retrieving the workouts stored in the plan
    user_workouts = [workout_plan.mon, workout_plan.tue, workout_plan.wed, workout_plan.thur, workout_plan.fri,
                    workout_plan.sat, workout_plan.sun]

    # Declaring the days
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    # Rendering the workouts page
    return render_template('workouts/workouts.html', workouts=user_workouts, days=days)




