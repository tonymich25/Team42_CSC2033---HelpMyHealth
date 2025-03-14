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
    form=HabitCreatorForm()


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

    print(f"All Habits: {len(all_habits)}")

    if len(all_habits) >= 5:
        max_habits = True

    else:
        max_habits = False

    return render_template('home/home.html', form=form, habits=all_habits, max_habits=max_habits)


@home_bp.route('/create_habit', methods=['POST', 'GET'])
def create_habit():

    form = HabitCreatorForm()


    if form.validate_on_submit():
        habit_name = form.name.data
        habit_color = form.color.data
        habit_image_filename = form.image_filename.data

        habit = Habit.query.filter_by(name=habit_name, color=habit_color, image_filename=habit_image_filename).first()

        if habit:
            existing_user_habit = UserHabits.query.order_by(asc('id')).filter_by(habits=habit.id, userid=current_user.get_id()).first()

            # Adds only if the user doesn't already have this habit / already exists but isn't associated with user
            if not existing_user_habit:
                user_habit = UserHabits(userid=current_user.get_id(), habits=habit.id)
                db.session.add(user_habit)
                db.session.commit()

                all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()

                if len(all_habits) >= 5:
                    max_habits = True

                else:
                    max_habits = False

                # Render partial with new habit
                return render_template('partials/habit_item.html', habit=habit, form=form, max_habits=max_habits)


            max_habits = False

            # Render partial without habit since user already has it
            return render_template('partials/habit_item.html',habit=None, form=form, max_habits=max_habits)

        else:

            # If the habit doesn't exist, create it and add to the user_habits table
            new_habit = Habit(name=habit_name,color=habit_color, image_filename=habit_image_filename)
            db.session.add(new_habit)
            db.session.commit()
            # Add habit to user
            user_habit = UserHabits(userid=current_user.get_id(), habits=new_habit.id)
            db.session.add(user_habit)
            db.session.commit()

            all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()

            if len(all_habits) >= 5:
                max_habits = True

            else:
                max_habits = False


            # Render partial with new habit
            return render_template('partials/habit_item.html', habit=new_habit,form=form, max_habits=max_habits)


    # Get all habits of user to display on habit tracker
    user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()

    if len(user_habits) >= 5:
        max_habits = True

    else:
        max_habits = False

    # Return the updated habit list as part of the response
    return render_template('partials/habit_item.html', habits=user_habits, form=form, max_habits=max_habits)

"""
@home_bp.route('/edit_habit', methods=['POST', 'GET'])
def edit_habit():

    form = HabitEditorForm()

    user_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.get_id()).all()
    form.habits.choices = [(habit.habit.id, habit.habit.name) for habit in user_habits]


    if form.validate_on_submit():

        # Update the habit details
        habit_name = form.name.data
        habit_image_filename = form.image_filename.data
        habit_color = form.color.data
        new_habit = Habit(name=habit_name, color=habit_color, image_filename=habit_image_filename)
        db.session.add(new_habit)
        db.session.commit()

        flash("Habit updated successfully!", "success")
        return redirect(url_for('show_habits'))

    else:
        new_habit=None

    return render_template('partials/habit_item.html', form=form, habit=new_habit)"""
