from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user, login_manager
from flask import Blueprint, render_template
from flask_login import login_required, login_user, logout_user, current_user
from sqlalchemy import asc

from config import UserHabits, User, db, Habit
from home.forms import HabitCreatorForm

home_bp = Blueprint('home', __name__, template_folder='home')

@home_bp.route('/home', methods=['GET', 'POST'])
def home():
    form = HabitCreatorForm()


    test_user = User.query.filter_by(firstname='Test').first()

    # If the test user doesn't exist, create it
    if not test_user:
        test_user = User(

            # Add a username field
            email='testuser@example.com',  # Set an email address
            firstname='Test',  # Set first name
            lastname='User',  # Set last name
            password='password123',  # Hashed password
            phone='9951234567',  # Set phone number
            height=175,
            # Set height
            weight=70,  # Set weight
            age=20,  # Set age
            gender='Male'  # Set gender
        )
        db.session.add(test_user)
        db.session.commit()

    habit = Habit.query.filter_by(id=30).first()
    if not habit:
        # Create some sample habits if none exist
        habit = Habit(
            name='Something',
            id=30
        )
        db.session.add(habit)
        user_habit = UserHabits(userid=test_user.id, habits=habit.id)
        db.session.add(user_habit)








    db.session.commit()

    login_user(test_user)



    # Get all user habits and render them
    all_habits = UserHabits.query.order_by(asc('id')).filter_by(userid=current_user.id).all()


    return render_template('home/home.html', form=form, habits=all_habits)





@home_bp.route('/create_habit', methods=['POST'])
def create_habit():

    form = HabitCreatorForm()

    if form.validate_on_submit():
        new_habit = Habit(name=form.name.data)
        db.session.add(new_habit)
        db.session.commit()

        user_habit = UserHabits(userid=current_user.id, habits=new_habit.id)
        db.session.add(user_habit)
        db.session.commit()

        return render_template("partials/habit_item.html", habit=new_habit)

    return render_template("partials/habit_form.html", form=form)



