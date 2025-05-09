"""
    views.py

    Provides view functions for routes related to workouts.
    This module provides functionality for accessing the workouts page as well as completing
    or deleting a workout.
"""


from flask import Blueprint, render_template, redirect, url_for, flash
from workouts.forms import WorkoutReplaceForm
from flask_login import current_user, login_required

# Declaring the blueprint for the page
workouts_bp = Blueprint('workouts', __name__, template_folder='templates')

# Declaring the route
@login_required
@workouts_bp.route('/workouts', methods=('GET', 'POST'))
def workouts():
    """
    This function is the route for displaying the workouts page.
    Users can record a workout for each day of the week.

    :return: A render of the workouts page.
             A redirect to the updated workouts page when a workout is added.
    """
    # Preventing a cyclic import
    from config import WorkoutPlan, db, Workout

    # Declaring the days
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    # Build a list of the user's plans (possibly completed)
    workout_plans = []
    for d in days:
        plan = WorkoutPlan.query.filter_by(user_id=current_user.id, day=d).first()
        workout_plans.append(plan)
    form = WorkoutReplaceForm()
    all_workouts = Workout.query.all()
    # If no workouts exist then new ones should be added with 3 difficulties for each
    if not all_workouts:
        db.session.add(Workout(name="Sit Ups", difficulties="Beginner",
                               description="Do 10 Sit Ups"))
        db.session.add(Workout(name="Sit Ups", difficulties="Intermediate",
                               description="Do 20 Sit Ups"))
        db.session.add(Workout(name="Sit Ups", difficulties="Hard",
                               description="Do 30 Sit Ups"))

        db.session.add(Workout(name="Plank", difficulties="Beginner",
                               description="Do a 30 second long plank"))
        db.session.add(Workout(name="Plank", difficulties="Intermediate",
                               description="Do a minute long plank"))
        db.session.add(Workout(name="Plank", difficulties="Hard",
                               description="Do a 2 minute long plank"))

        db.session.add(Workout(name="Bench Press", difficulties="Beginner",
                               description="10 reps of 50kg bench press"))
        db.session.add(Workout(name="Bench Press", difficulties="Intermediate",
                               description="10 reps of 80kg bench press"))
        db.session.add(Workout(name="Bench Press", difficulties="Hard",
                               description="10 reps of 100kg bench press"))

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
            flash('That workout doesn’t exist.','warning')
            return redirect(url_for('workouts.workouts'))
        # Finding out if a workout plan for that day already exists
        plan = WorkoutPlan.query.filter_by(day=days[int(day)-1], user_id=current_user.id).first()

        if plan and plan.workout_id == selected_workout.id:
            flash('You already have that exact workout scheduled for this day.','warning')
            return redirect(url_for('workouts.workouts'))

        if plan:
            plan.workout_id = selected_workout.id
        else:
            new_plan = WorkoutPlan(user_id=current_user.id, day=days[int(day)-1],
                                   workout_id=selected_workout.id)
            db.session.add(new_plan)
        db.session.commit()
        return redirect(url_for('workouts.workouts'))


    # Rendering the workouts page
    return render_template('workouts/workouts.html', workout_plans=workout_plans,days=days, form=form)

# Declaring a method for completing a workout
@login_required
@workouts_bp.route('/<string:day>/<int:workout_id>/complete_workout')
def complete_workout(day, workout_id):
    """
    This function is the route for marking a workout as complete.

    :param day:
    :param workout_id:
    :return: A redirect to the updated workouts page.
    """
    # Preventing a cyclic import
    from config import WorkoutPlan, db

    current_user.xp = current_user.xp + 50
    db.session.commit()

    # Instead of deleting, mark it completed
    plan = WorkoutPlan.query.filter_by(user_id=current_user.id, day=day, workout_id=workout_id).first()
    if plan:
        plan.completed = True
        db.session.commit() 
    return redirect(url_for('workouts.workouts'))


# Declaring a method for deleting a workout
@login_required
@workouts_bp.route('/<string:day>/<int:workout_id>/delete_workout')
def delete_workout(day, workout_id):
    """
    This function is the route for deleting a workout.

    :param day:
    :param workout_id:
    :return: A redirect to the updated workouts page.
    """

    # Preventing a cyclic import
    from config import WorkoutPlan, db

    # Deleting the workout from the plan
    WorkoutPlan.query.filter_by(user_id=current_user.id, day=day, workout_id=workout_id).delete()
    db.session.commit()
    return redirect(url_for('workouts.workouts'))


@workouts_bp.route('/<string:day>/<int:workout_id>/undo_workout')
def undo_workout(day, workout_id):
    """Revert a completed workout back to “pending.”"""
    from config import WorkoutPlan, db

    plan = WorkoutPlan.query.filter_by(
        user_id=current_user.id,
        day=day,
        workout_id=workout_id
    ).first()

    if plan:
        plan.completed = False
        db.session.commit()

    return redirect(url_for('workouts.workouts'))
