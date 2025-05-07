"""
    views.py

    Provides view functions for routes related to home.
    This module provides functionality for accessing the home page and
    creating, editing, logging and deleting habits as well as functions
    for encrypting and decrypting habit names.
"""


from datetime import datetime, timedelta
from hashlib import scrypt
import base64
import binascii

from flask import request, jsonify, Blueprint, render_template
from flask_login import current_user, login_required
from sqlalchemy import asc
from cryptography.fernet import Fernet, InvalidToken

from config import UserHabits, db, Habit, HabitLog
from home.forms import HabitCreatorForm, HabitEditorForm

PALETTE = ["#1A7352", "#358C4B", "#3FA64E", "#AED914"]
home_bp = Blueprint('home', __name__, template_folder='home')


@home_bp.route('/home', methods=['GET', 'POST'])
@login_required
def home():
    """
    This function is the route for the home page. Users can create, edit,
    and fill out habit trackers daily.

    returns A redirect to the home page displaying habit trackers.
    """
    # Load forms
    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()

    print(f"User ID: {current_user.get_id()}")

    # Get all user habits and render them
    all_habits = (UserHabits.query.order_by(asc('id')).
                  filter_by(userid=current_user.get_id()).all())
    # This is to pass all the users habits to the edit list for them to be able to be edited
    form_edit.habits.choices = [(habits.habit.id,
                                 decrypt_name(habits.habit)) for habits in all_habits]

    print(f"All Habits: {len(all_habits)}")

    habits_num = len(all_habits)

    # Gets today's date
    today = datetime.today().date()
    # Calculates the monday of "today's" week
    monday = today - timedelta(days=today.weekday())
    # Calculate the dates of the current week to then be printed on the log buttons
    week_dates = [monday + timedelta(days=i) for i in range(7)]

    return render_template('home/home.html',
                           form_create=form_create, form_edit=form_edit,
                           habits=all_habits, habits_num=habits_num, week_dates=week_dates,
                           streak=current_user.current_streak, xp=current_user.xp,
                           decrypt_name=decrypt_name)


@home_bp.route('/create_habit', methods=['POST', 'GET'], strict_slashes=False)
@home_bp.route('/create_habit/', methods=['POST', 'GET'])
@home_bp.route('/create_habit', methods=['POST', 'GET'])
@login_required
def create_habit():
    """
    This function is the route for creating a habit trackers.

    returns A render of the created habit tracker.
    """
    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()

    # Compute current week dates
    today = datetime.today().date()
    monday = today - timedelta(days=today.weekday())
    week_dates = [monday + timedelta(days=i) for i in range(7)]

    # Fetch current user habits for display & edit dropdown
    all_habits = (
        UserHabits.query
        .order_by(asc('id'))
        .filter_by(userid=current_user.get_id())
        .all()
    )
    habits_num = len(all_habits)

    if form_create.validate_on_submit():

        # See if a Habit with this name already exists
        habit = Habit.query.filter_by(name=encrypt_name(form_create.name.data)).first()

        if habit:
            # Link existing habit if not already linked
            link = UserHabits.query.filter_by(
                habitid=habit.id,
                userid=current_user.get_id()
            ).first()
            if not link:
                db.session.add(UserHabits(userid=current_user.get_id(), habitid=habit.id))
                db.session.commit()
        else:
            # Assign next color from the palette
            next_color = PALETTE[habits_num % len(PALETTE)]

            # Create the new Habit
            habit = Habit(
                name=encrypt_name(form_create.name.data),
                color=next_color,
                image_filename=form_create.image_filename.data
            )
            db.session.add(habit)
            db.session.commit()

            # Link it to the user
            db.session.add(UserHabits(userid=current_user.get_id(), habitid=habit.id))
            db.session.commit()

        # Re-fetch updated list
        all_habits = (
            UserHabits.query
            .order_by(asc('id'))
            .filter_by(userid=current_user.get_id())
            .all()
        )
        habits_num = len(all_habits)

        return render_template(
            'partials/habit_list.html',
            form_create=form_create,
            form_edit=form_edit,
            habits=all_habits,
            habits_num=habits_num,
            week_dates=week_dates,
            xp=current_user.xp,
            decrypt_name=decrypt_name
        )

    # On initial GET or validation failure, just render the list
    return render_template(
        'partials/habit_list.html',
        form_create=form_create,
        form_edit=form_edit,
        habits=all_habits,
        habits_num=habits_num,
        week_dates=week_dates,
        xp=current_user.xp,
        decrypt_name=decrypt_name
    )


@home_bp.route('/edit_habit', methods=['POST', 'GET'])
@login_required
def edit_habit():
    """
    This function is the route for editing a habit trackers.

    returns A render of the edited habit tracker.
    """
    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()

    if not form_edit.validate_on_submit():
        return ("", 400)

    habit_id = int(form_edit.habits.data)
    habit = Habit.query.get_or_404(habit_id)

    habit.name = encrypt_name(form_edit.name.data)
    habit.image_filename = form_edit.image_filename.data

    HabitLog.query \
        .filter_by(habitid=habit.id, userid=current_user.id) \
        .delete()

    db.session.commit()

    # re‑build everything needed by HTMX partial
    # Gets today's date
    today = datetime.today().date()
    # Calculates the monday of "today's" week
    monday = today - timedelta(days=today.weekday())
    # Calculate the dates of the current week to then be printed on the log buttons
    week_dates = [monday + timedelta(days=i) for i in range(7)]

    user_habits = (
        UserHabits.query
        .filter_by(userid=current_user.id)
        .order_by(asc('id'))
        .all()
    )
    habits_num = len(user_habits)

    return render_template(
        'partials/habit_list.html',
        form_create=form_create,
        form_edit=form_edit,
        habits=user_habits,
        habits_num=habits_num,
        week_dates=week_dates,
        xp = current_user.xp,
        decrypt_name=decrypt_name
    )
    # form_edit.habits.choices = [(habits.habit.id, decrypt_name(habit)) for habits in user_habits]

    # habits_num = len(user_habits)

    # if form_edit.validate_on_submit():
    #     habit = Habit.query.filter_by(name=form_edit.name.data,color=form_edit.color.data,
    #                                   image_filename=form_edit.image_filename.data).first()

    #     if habit :

    #         return render_template('partials/habit_list.html', form_create=form_create,
    #                                form_edit=form_edit,
    #                                habits=user_habits, habits_num=habits_num,
    #                                week_dates=week_dates)

    #     habit_to_update = Habit.query.get(form_edit.habits.data)
    #     habit_to_update.name = form_edit.name.data
    #     # habit_to_update.color = form_edit.color.data
    #     habit_to_update.image_filename = form_edit.image_filename.data

    #     HabitLog.query.filter_by(habitid=habit_to_update.id,
    #     userid=current_user.get_id()).delete()

    #     #print({habit_to_update.name, habit_to_update.image_filename})
    #     db.session.commit()

    #     user_habits = UserHabits.query.order_by(asc('id')).
    #     filter_by(userid=current_user.get_id()).all()
    #               form_edit.habits.choices = [(habits.habit.id, decrypt_name(habit))
    #               for habits in user_habits]

    #     habits_num = len(user_habits)
    #     return render_template('partials/habit_list.html',
    #     form_create=form_create, form_edit=form_edit,
    #                              habits=user_habits, habits_num=habits_num, week_dates=week_dates)

    # return render_template('partials/habit_list.html',
    #                       form_create=form_create, form_edit=form_edit,
    #                        habit=user_habits, habits_num=habits_num, week_dates=week_dates)


@home_bp.route('/delete_habit', methods=['POST', 'GET'], strict_slashes=False)
@home_bp.route('/delete_habit/', methods=['POST', 'GET'])
@home_bp.route('/delete_habit', methods=['POST'])
@login_required
def delete_habit():
    """
    This function is the route for deleting a habit trackers.

    returns A render of the updateed habit tracker list.
    """
    habitid = request.form.get('habitid')

    UserHabits.query.filter_by(habitid=habitid, userid=current_user.get_id()).delete()

    # Gets today's date
    today = datetime.today().date()
    # Calculates the monday of "today's" week
    monday = today - timedelta(days=today.weekday())
    # Calculate the dates of the current week to then be printed on the log buttons
    week_dates = [monday + timedelta(days=i) for i in range(7)]

    # Remove all logs for deleted Habit of the user
    HabitLog.query.filter_by(habitid=habitid, userid=current_user.get_id()).delete()

    # Delete habit only if is assigned to one user
    # Maybe don't do this because some basic shouldn't be deleted
    other_users = UserHabits.query.filter_by(habitid=habitid).count()
    if other_users == 0:
        Habit.query.filter_by(id=habitid).delete()

    db.session.commit()

    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()

    user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
    habits_num = len(user_habits)

    form_edit.habits.choices = [(h.habit.id, decrypt_name(h.habit)) for h in user_habits]

    return render_template('partials/habit_list.html',
                           form_create=form_create, form_edit=form_edit,
                           habits=user_habits, habits_num=habits_num, week_dates=week_dates,
                           xp=current_user.xp, decrypt_name=decrypt_name)


@home_bp.route('/log_habit', methods=['POST'])
@login_required
def log_habit():
    """
    This function is the route for logging the completion status of a day on a habit tracker.
    If a log for the habit and date already exists,
    it toggles the completion status and updates the user's XP.
    If no log exists, it creates a new log for the habit and marks it as completed.

    returns A render of the updated habit logger template
            with updated habit completion status and XP.
            A JSON response with success status, updated XP,
            and completion status when an existing log is toggled.
    """
    habitid = request.form.get('habitid')

    # String value of date
    date = request.form.get('date')
    # Turn string into datetime object
    log_date = datetime.strptime(date, '%Y-%m-%d').date()

    # Error message here
    if habitid is None:
        print("Habit Log Failed")
        completed = None
        return render_template('partials/habit_logger.html',
                               habitid=habitid, date=log_date,
                               completed=completed, xp=current_user.xp)

    # Check if a log already exists for this habit and date
    existing_log = HabitLog.query.filter_by(habitid=habitid, userid=current_user.get_id(),
                                            date=log_date).first()

    if existing_log:
        if existing_log.completed:
            if current_user.xp != 0:
                current_user.xp = current_user.xp - 10
            existing_log.completed = False
            completed = False

        else:
            current_user.xp = current_user.xp + 10
            existing_log.completed = True
            completed = True

        db.session.commit()

        return jsonify({'success': True, 'xp': current_user.xp, 'completed': completed})

    # Create a new log if it doesn't exist
    new_log = HabitLog(habitid=habitid, userid=current_user.get_id(), date=log_date, completed=True)
    completed = True
    db.session.add(new_log)
    db.session.commit()


    return render_template('partials/habit_logger.html',
                           habitid=habitid, date=log_date,
                           completed=completed, xp=current_user.xp)


def encrypt_name(name):
    """
    This function encrypts a habit name using a key derived from the user's password and salt.

    :param name: The habit name.
    :return: The encrypted habit name.
    """
    # Declaring values used for encrypting the habit name
    key = scrypt(password=str(current_user.password).encode(),
                 salt=str(current_user.salt).encode(), n=2048, r=8,
                 p=1, dklen=32)
    # Declaring the key and cipher for encrypting
    encoded_key = base64.b64encode(key)
    cipher = Fernet(encoded_key)

    # Encrypting the name
    encoded_name = name.encode()
    encrypted_name = cipher.encrypt(encoded_name)
    # The encrypted name needs to be decoded so it can be stored
    encrypted_name_decoded = encrypted_name.decode()
    return encrypted_name_decoded


# Declaring a method to decrypt a habit's name
def decrypt_name(habit):
    """
    This function decrypts a previously encrypted habit name

    :param habit: The habit object.
    :return: The decrypted habit name.
    """
    key = scrypt(password=str(current_user.password).encode(),
                 salt=str(current_user.salt).encode(), n=2048, r=8, p=1,
                 dklen=32)
    encoded_key = base64.b64encode(key)
    cipher = Fernet(encoded_key)
    try:
        # If habit.name is a valid Fernet token, decrypt it
        return cipher.decrypt(habit.name).decode()
    except (InvalidToken, binascii.Error):
        # Otherwise just return the raw name
        return habit.name
