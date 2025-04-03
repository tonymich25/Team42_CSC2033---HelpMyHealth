from flask import Blueprint, render_template, redirect, url_for, flash
from flask_migrate import current

from workouts.forms import WorkoutReplaceForm
from config import WorkoutPlan, db, Workout
from flask_login import current_user, login_required

# Declaring the blueprint for the page
workouts_bp = Blueprint('workouts', __name__, template_folder='templates')

# Declaring the route
@login_required
@workouts_bp.route('/workouts', methods=('GET', 'POST'))
def workouts():
    # Retrieving workout plan
    workout_plan = WorkoutPlan.query.filter_by(user_id=current_user.id).all()
    # Checking if the user has an existing workout plan
    user_workouts = []
    # Retrieving the workouts stored in the plan
    for plan in workout_plan:
        day_workout = Workout.query.filter_by(id=plan.workout_id).first()
        if day_workout:
            user_workouts.append(day_workout)
        else:
            user_workouts.append(None)

    # Declaring the days
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    # Declaring the form and retrieving the existing workouts
    form = WorkoutReplaceForm()
    all_workouts = Workout.query.all()
    # If no workouts exist then new ones should be added with 3 difficulties for each
    if not all_workouts:
        db.session.add(Workout("Sit Ups", "Beginner", "Do 10 Sit Ups"))
        db.session.add(Workout("Sit Ups", "Intermediate", "Do 20 Sit Ups"))
        db.session.add(Workout("Sit Ups", "Hard", "Do 30 Sit Ups"))

        db.session.add(Workout("Plank", "Beginner", "Do a 30 second long plank"))
        db.session.add(Workout("Plank", "Intermediate", "Do a minute long plank"))
        db.session.add(Workout("Plank", "Hard", "Do a 2 minute long plank"))

        db.session.add(Workout("Bench Press", "Beginner", "10 reps of 50kg bench press"))
        db.session.add(Workout("Bench Press", "Intermediate", "10 reps of 80kg bench press"))
        db.session.add(Workout("Bench Press", "Hard", "10 reps of 100kg bench press"))
        db.session.commit()
        all_workouts = Workout.query.all()
    # Workouts with the same name should only be added to the dropdown menu once
    added_workouts = []
    for workout in all_workouts:
        if workout.name not in added_workouts:
            form.workout.choices.append((workout.name, workout.name))
            added_workouts.append(workout.name)

    if form.validate_on_submit():
        # Retrieving the selected workout, difficulty and day
        selected_workout_name = form.workout.data
        selected_difficulty = form.difficulty.data
        day = form.day.data
        # Finding the workout ID to add to the plan
        selected_workout = Workout.query.filter_by(name=selected_workout_name, difficulties=selected_difficulty).first()
        # Ensuring the selected workout exists
        if not selected_workout:
            print('Workout does not exist.')
            return redirect(url_for('workouts.workouts'))
        # Finding out if a workout plan for that day already exists
        plan = WorkoutPlan.query.filter_by(day = day, user_id=current_user.id).first()
        if plan:
            plan.workout_id = selected_workout.id
            db.session.commit()
        else:
            new_plan = WorkoutPlan(user_id=current_user.id, day = day, workout_id = selected_workout.id)
            db.session.add(new_plan)
            db.session.commit()

        flash('Plan updated', category='success')
        return redirect(url_for('workouts.workouts'))


    # Rendering the workouts page
    return render_template('workouts/workouts.html', workouts=user_workouts, days=days, form=form)










