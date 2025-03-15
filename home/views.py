from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user, login_manager
from flask import Blueprint, render_template
from flask_login import login_required, login_user, logout_user, current_user
from sqlalchemy import asc

from config import UserHabits, User, db, Habit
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


    return render_template('home/home.html', form_create=form_create, form_edit=form_edit, habits=all_habits, habits_num=habits_num)


@home_bp.route('/create_habit', methods=['POST', 'GET'])
def create_habit():

    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()


    if form_create.validate_on_submit():
        habit_name = form_create.name.data
        habit_color = form_create.color.data
        habit_image_filename = form_create.image_filename.data

        habit = Habit.query.filter_by(name=habit_name, color=habit_color, image_filename=habit_image_filename).first()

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
                return render_template('partials/habit_list.html', habits=all_habits, form_create=form_create, form_edit=form_edit, habits_num=habits_num)


            all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
            habits_num = len(all_habits)

            # For edit list
            all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
            form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in all_habits]

            # Render partial without habit since user already has it
            return render_template('partials/habit_list.html', habits=all_habits, form_create=form_create, form_edit=form_edit, habits_num=habits_num)

        else:

            # If the habit doesn't exist, create it and add to the user_habits table
            new_habit = Habit(name=habit_name,color=habit_color, image_filename=habit_image_filename)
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
            return render_template('partials/habit_list.html', habits=all_habits, form_create=form_create, form_edit=form_edit, habits_num=habits_num)


    # Get all habits of user to display on habit tracker
    all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()


    habits_num = len(all_habits)


    form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in all_habits]

    # Return the updated habit list as part of the response                 # fix here
    return render_template('partials/habit_list.html', habits=all_habits, form_create=form_create, form_edit=form_edit, habits_num=habits_num)


@home_bp.route('/edit_habit', methods=['POST', 'GET'])
def edit_habit():

    form_create = HabitCreatorForm()
    form_edit = HabitEditorForm()

    user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
    form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in user_habits]


    if form_edit.validate_on_submit():

        # Get the selected habit ID
        habit_id = form_edit.habits.data
        habit_name = form_edit.name.data
        habit_image_filename = form_edit.image_filename.data
        habit_color = form_edit.color.data
        #print({habit_id})
        # Update the selected habit
        habit_to_update = Habit.query.get(habit_id)
        habit_to_update.name = habit_name
        habit_to_update.color = habit_color
        habit_to_update.image_filename = habit_image_filename

        #print({habit_to_update.name, habit_to_update.image_filename})
        db.session.commit()

        user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
        form_edit.habits.choices = [(habits.habit.id, habits.habit.name) for habits in user_habits]

        habits_num = len(user_habits)

        return render_template('partials/habit_list.html', form_create=form_create, form_edit=form_edit, habits=user_habits, habits_num=habits_num)

    else:
        print('jdjwajdaw')
        print(form_edit.errors)
        habit_to_update=None

    user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
    habits_num = len(user_habits)

    return render_template('partials/habit_list.html', form_create=form_create, form_edit=form_edit, habit=user_habits, habits_num=habits_num)
