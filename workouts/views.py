from flask import Blueprint, render_template, redirect, url_for, flash
from workouts.forms import WorkoutReplaceForm
from config import WorkoutPlan, db, Workout
from sqlalchemy import desc
from flask_login import current_user


workouts_bp = Blueprint('workouts', __name__, template_folder='templates')

@workouts_bp.route('/workouts')
def workouts():
    # Retrieving workout plan
    workout_plan = WorkoutPlan.query.filter_by(user_id=current_user.id).first()
    if (workout_plan):
         # Retrieving the workouts stored in the plan
         user_workouts = [workout_plan.mon, workout_plan.tue, workout_plan.wed, workout_plan.thur, workout_plan.fri,
                        workout_plan.sat, workout_plan.sun]
    else:
        user_workouts = None
    # Declaring the days
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    form = WorkoutReplaceForm()
    all_workouts = Workout.query.all()
    form.workout.choices = [(workout.id, workout.name) for workout in all_workouts]

    if form.validate_on_submit():
        # Retrieving the selected workout
        selected_workout = form.workout.id
        day = form.day
        if day == 1:
            workout_plan.mon = selected_workout
        if day == 2:
            workout_plan.tue = selected_workout
        if day == 3:
            workout_plan.wed = selected_workout
        if day == 4:
            workout_plan.thur = selected_workout
        if day == 5:
            workout_plan.fri = selected_workout
        if day == 6:
            workout_plan.sat = selected_workout
        if day == 7:
            workout_plan.sun = selected_workout
        # Saving the changes
        db.session.commit()

        flash('Plan updated', category='success')
        return redirect(url_for('workouts.workouts'))


    # Rendering the workouts page
    return render_template('workouts/workouts.html', workouts=user_workouts, days=days, form=form)










