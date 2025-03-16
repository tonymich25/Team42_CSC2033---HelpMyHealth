from datetime import datetime, timedelta

from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user, login_manager
from flask import Blueprint, render_template
from flask_login import login_required, login_user, logout_user, current_user
from sqlalchemy import asc

from config import UserHabits, User, db, Habit, HabitLog
from home.forms import HabitCreatorForm, HabitEditorForm

home_bp = Blueprint('home', __name__, template_folder='home')

@home_bp.route('/home', methods=['GET', 'POST'])
def home():
    # Load form
    form_create=HabitCreatorForm()
    form_edit=HabitEditorForm()

    test_user = User.query.filter_by(firstname='Test').first()
    # Create fake user
    if not test_user:
        test_user = User(
            email='testuser@example.com',
            firstname='Test',
            lastname='User',
            password='password123',
            phone='9951234567',
            height=175,
            weight=70,
            age=20,
            gender='Male'
        )
        db.session.add(test_user)
        db.session.commit()



    """# Create sample habit for current_user
    habit = Habit.query.filter_by(id=30).first()
    if not habit:

        habit = Habit(
            name='Something',
            id=30
        )
        db.session.add(habit)
        user_habit = UserHabits(userid=test_user.id, habits=habit.id)
        db.session.add(user_habit)

    db.session.commit()"""



    login_user(test_user)

    print(f"User ID: {current_user.get_id()}")

    # Get all user habits and render them
    all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
    # This is to pass all the users habits to the edit list for them to be able to be edited
    form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in all_habits]

    print(f"All Habits: {len(all_habits)}")

    habits_num = len(all_habits)

    # Gets today's date
    today = datetime.today().date()
    # Calculates the monday of "today's" week
    monday = today - timedelta(days=today.weekday())
    # Calculate the dates of the current week to then be printed on the log buttons
    week_dates = [monday + timedelta(days=i) for i in range(7)]


    return render_template('home/home.html', form_create=form_create, form_edit=form_edit, habits=all_habits, habits_num=habits_num, week_dates=week_dates)


@home_bp.route('/create_habit', methods=['POST', 'GET'])
def create_habit():

    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()

    # Gets today's date
    today = datetime.today().date()
    # Calculates the monday of "today's" week
    monday = today - timedelta(days=today.weekday())
    # Calculate the dates of the current week to then be printed on the log buttons
    week_dates = [monday + timedelta(days=i) for i in range(7)]


    if form_create.validate_on_submit():

        habit = Habit.query.filter_by(name=form_create.name.data, color=form_create.color.data, image_filename=form_create.image_filename.data).first()

        if habit:
            existing_user_habit = UserHabits.query.order_by(asc('id')).filter_by(habitid=habit.id, userid=current_user.get_id()).first()

            # Adds only if the user doesn't already have this habit / already exists but isn't associated with user
            if not existing_user_habit:
                user_habit = UserHabits(userid=current_user.get_id(), habitid=habit.id)
                db.session.add(user_habit)
                db.session.commit()

                all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()

                habits_num = len(all_habits)

                # For edit list

                form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in all_habits]

                # Render partial with new habit
                return render_template('partials/habit_list.html', habits=all_habits, form_create=form_create, form_edit=form_edit, habits_num=habits_num, week_dates=week_dates)




            all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
            habits_num = len(all_habits)

            # For edit list
            all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
            form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in all_habits]

            # Render partial without habit since user already has it
            return render_template('partials/habit_list.html', habits=all_habits, form_create=form_create, form_edit=form_edit, habits_num=habits_num, week_dates=week_dates)




        else:

            # If the habit doesn't exist, create it and add to the user_habits table
            new_habit = Habit(name=form_create.name.data,color=form_create.color.data, image_filename=form_create.image_filename.data)
            db.session.add(new_habit)
            db.session.commit()
            # Add habit to user
            user_habit = UserHabits(userid=current_user.get_id(), habitid=new_habit.id)
            db.session.add(user_habit)
            db.session.commit()

            all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()


            habits_num = len(all_habits)


            form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in all_habits]

            # Render partial with all habits
            return render_template('partials/habit_list.html', habits=all_habits, form_create=form_create, form_edit=form_edit, habits_num=habits_num, week_dates=week_dates)




    # Get all habits of user to display on habit tracker
    all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()


    habits_num = len(all_habits)


    form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in all_habits]

    # Return the updated habit list as part of the response                 # fix here
    return render_template('partials/habit_list.html', habits=all_habits, form_create=form_create, form_edit=form_edit, habits_num=habits_num, week_dates=week_dates)





@home_bp.route('/edit_habit', methods=['POST', 'GET'])
def edit_habit():

    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()

    # Gets today's date
    today = datetime.today().date()
    # Calculates the monday of "today's" week
    monday = today - timedelta(days=today.weekday())
    # Calculate the dates of the current week to then be printed on the log buttons
    week_dates = [monday + timedelta(days=i) for i in range(7)]


    user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
    form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in user_habits]




    if form_edit.validate_on_submit():

        habit = Habit.query.filter_by(name=form_edit.name.data,color=form_edit.color.data,image_filename=form_edit.image_filename.data).first()


        if habit :
            habits_num = len(user_habits)
            return render_template('partials/habit_list.html', form_create=form_create, form_edit=form_edit, habits=user_habits, habits_num=habits_num, week_dates=week_dates)


        habit_to_update = Habit.query.get(form_edit.habits.data)
        habit_to_update.name = form_edit.name.data
        habit_to_update.color = form_edit.color.data
        habit_to_update.image_filename = form_edit.image_filename.data

        #print({habit_to_update.name, habit_to_update.image_filename})
        db.session.commit()

        user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
        form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in user_habits]

        habits_num = len(user_habits)

        return render_template('partials/habit_list.html', form_create=form_create, form_edit=form_edit, habits=user_habits, habits_num=habits_num, week_dates=week_dates)


    user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
    habits_num = len(user_habits)

    return render_template('partials/habit_list.html', form_create=form_create, form_edit=form_edit, habit=user_habits, habits_num=habits_num, week_dates=week_dates)




@home_bp.route('/delete_habit', methods=['POST'])
def delete_habit():

    habit_id = request.form.get('habits')

    UserHabits.query.filter_by(habitid=habit_id, userid=current_user.get_id()).delete()

    # Gets today's date
    today = datetime.today().date()
    # Calculates the monday of "today's" week
    monday = today - timedelta(days=today.weekday())
    # Calculate the dates of the current week to then be printed on the log buttons
    week_dates = [monday + timedelta(days=i) for i in range(7)]


    # Delete habit only if is assigned to one user
    # Maybe don't do this because some basic shouldn't be deleted
    other_users = UserHabits.query.filter_by(habitid=habit_id).count()
    if other_users == 0:
        Habit.query.filter_by(id=habit_id).delete()

    db.session.commit()


    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()

    user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
    habits_num = len(user_habits)

    form_edit.habits.choices = [(h.habit.id, h.habit.name) for h in user_habits]

    return render_template('partials/habit_list.html',form_create=form_create, form_edit=form_edit, habits=user_habits, habits_num=habits_num, week_dates=week_dates)




@home_bp.route('/log_habit', methods=['POST'])
def log_habit():
    print("DWKAONOIDWA")


    habitid = request.form.get('habitid')


    # String value of date
    date = request.form.get('date')
    # Turn string into datetime object
    log_date = datetime.strptime(date, '%Y-%m-%d').date()


    # Error message here
    if habitid == None:
        print("Habit Log Failed")
        completed=None
        return  render_template('partials/habit_logger.html', habitid=habitid, date=log_date, completed=completed)

    # Check if a log already exists for this habit and date
    existing_log = HabitLog.query.filter_by(habitid=habitid, userid=current_user.get_id(), date=log_date).first()

    if existing_log:
        if existing_log.completed:
            existing_log.completed = False
            completed = False

        else:
            existing_log.completed = True
            completed = True

    else:
        # Create a new log if it doesn't exist
        new_log = HabitLog(habitid=habitid, userid=current_user.get_id(), date=log_date, completed=True)
        completed = True
        db.session.add(new_log)

    db.session.commit()

    return render_template('partials/habit_logger.html', habitid=habitid, date=log_date, completed=completed)

