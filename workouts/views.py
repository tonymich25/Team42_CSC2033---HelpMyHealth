from flask import Blueprint, render_template
from workouts.forms import WorkoutPlanForm
from config import WorkoutPlan, db


workouts_bp = Blueprint('workouts', __name__, template_folder='templates')

@workouts_bp.route('/workouts', methods=['GET', 'POST'])
def workouts():
    # Declaring the form
    form = WorkoutPlanForm()
    # Checking if the form is valid
    if form.validate_on_submit():
        # Creating the plan object to be added
        plan = WorkoutPlan(mon = form.mon.data,
                           tue = form.tue.data,
                           wed = form.wed.data,
                           thur = form.thur.data,
                           fri = form.fri.data,
                           sat = form.sat.data,
                           sun = form.sun.data)
        # Adding the plan to the database
        db.session.add(plan)
        db.session.commit()
        return render_template('workouts/workouts.html', form=form)
    # Rendering the workouts page
    return render_template('workouts/workouts.html', form=form)


