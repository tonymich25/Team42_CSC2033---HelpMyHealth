"""
    views.py

    Provides view functions for routes related to accounts.
    This module provides functionality for registration, login, logout, unlocking an account,
    updating a password, deleting an account and the account page.
"""

# pylint: disable=too-many-locals, too-many-statements

import base64
from io import BytesIO
import matplotlib.pyplot as plt
from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user
from argon2 import PasswordHasher
from security.views import log_security_event
from accounts.forms import RegistrationForm, UpdatePasswordForm, DeleteAccountForm, CalculatorForm
from accounts.forms import LoginForm
from config import (User, db, Log, Post, UserProgress, UserCommunity, MealPlan,
                    WorkoutPlan, UserHabits, HabitLog, WaterLog, SecurityLog)
from datetime import datetime, timedelta

accounts_bp = Blueprint('accounts', __name__, template_folder='templates')

# Declaring the password hasher
passwordHasher = PasswordHasher()

@accounts_bp.route('/register', methods=['GET', 'POST'])
def registration():
    """
    This function is the route for registering a new user.

    returns A redirect to the login page upon successful registration.
            A flash message if registration is unsuccessful.
    """
    form = RegistrationForm()

    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already exists', category="danger")
            return redirect(url_for('accounts.registration'))

        password = form.password.data
        password_hash = passwordHasher.hash(password)
        new_user = User(
            email=form.email.data,
            firstname=form.firstname.data,
            lastname=form.lastname.data,
            phone=form.phone.data,
            password=password_hash
        )

        db.session.add(new_user)
        db.session.commit()

        new_user.generate_log()

        log_security_event(new_user, "REGISTER",
                           "Successful Registration", "INFO")

        flash('Account Created Successfully', category='success')

        return redirect(url_for('accounts.login'))

    return render_template('accounts/register.html', form=form)


@accounts_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    This function is the route for logging in a registered user.

    returns A redirect to the account page upon successful login.
            A flash message if login is unsuccessful.
    """
    form = LoginForm()

    if 'attempts' not in session:
        session['attempts'] = 0

    max_attempts = 3

    if session['attempts'] >= max_attempts:
        flash('Your account has been locked due to too many failed login attempts. ' +
              'Click the link below to unlock.',
              category='danger')
        return render_template('accounts/locked.html')

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            session['attempts'] = 0  # Reset attempts on successful login
            login_user(user)
            # Editing the user log for login dates and IP addresses.
            user.log.previouslogin = user.log.latestlogin
            user.log.previousIP = user.log.latestIP
            user.log.latestlogin = datetime.now()
            user.log.latestIP = request.remote_addr
            # Making the user's active field equal to true as they have now logged in
            user.active = True
            # Saving the log changes.
            db.session.commit()
            # If the user has only logged in once then they won't have a
            # previous login to compare with.
            if user.log.previouslogin is None:
                user.current_streak = 0
            # Adding 1 to the streak if today is one more day than the last login
            elif user.log.latestlogin.date() == user.log.previouslogin.date() + timedelta(days=1):
                user.current_streak += 1
            # This would mean that the user has missed a day so the streak is reset
            elif user.log.latestlogin != user.log.previouslogin:
                user.current_streak = 0
            # Saving the streak changes.
            db.session.commit()

            log_security_event(current_user, "LOGIN",
                               "Successful Login", "INFO")

            flash('Login successful!', category='success')
            return redirect(url_for('accounts.account'))

        session['attempts'] += 1  # Increment attempts on failed login
        log_security_event(current_user, "LOGIN", "Invalid Login Attempt",
                           "WARNING")
        flash(
            f'Invalid email or password. Attempt {session["attempts"]} of {max_attempts}.',
            category='danger')

        if session['attempts'] >= max_attempts:
            log_security_event(current_user,
                            "LOGIN", "Maximum invalid login attempts reached",
                                "WARNING")
            flash('Your account has been locked due to too many failed login attempts.',
                  category='danger')
            return render_template('accounts/locked.html')

    return render_template('accounts/login.html', form=form)


# @accounts_bp.route('/account', methods=['GET', 'POST'])
# def account():
#     return render_template('accounts/account.html', user=flask_login.current_user)


@accounts_bp.route('/logout')
def logout():
    """
    This function is the route for logging out the current user.

    returns A redirect to the login page upon successful logout.
    """
    if current_user.is_authenticated:
        log_security_event(current_user, "LOGOUT",
                           "Successful Logout", "INFO")
        logout_user()
        flash('You have been logged out.', 'success')
        return redirect(url_for('accounts.login'))
    flash('You are not logged in', category="danger")
    return redirect(url_for('accounts.login'))


@accounts_bp.route('/unlock', methods=['GET'])
def unlock_account():
    """
    This function is the route for unlocking an account after it has been locked due to too many
    failed login attempts.

    returns A redirect to the login page.
    """
    session['attempts'] = 0
    flash('Your account has been unlocked.', category='info')
    return redirect(url_for('accounts.login'))


@login_required
@accounts_bp.route('/update_password', methods=['GET', 'POST'])
def update_password():
    """
    This function is the route for updating account password.

    returns A redirect to the account page upon successful password update.
            A redirect to the update page and a flash message if the current password is incorrect.
    """
    user = User.query.filter_by(id=current_user.id).first()
    form = UpdatePasswordForm()
    if form.validate_on_submit():
        if user.check_password(form.password.data):
            user.password = passwordHasher.hash(form.new_password.data)
            db.session.commit()
            flash("Password updated.", category='success')
            return redirect(url_for('accounts.account'))
        flash("Password incorrect.")
        return redirect(url_for('accounts.update_password'))
    return render_template('accounts/edit.html', form=form, action="Update")


@login_required
@accounts_bp.route('/delete_account', methods=['GET', 'POST'])
def delete_account():
    """
    This function is the route for deleting an account.

    returns A redirect to the login page upon successful account deletion.
            A redirect to the delete page and a flash message if the password is incorrect.
    """
    user = User.query.filter_by(id=current_user.id).first()
    form = DeleteAccountForm()
    if form.validate_on_submit():
        if user.check_password(form.password.data):
            Log.query.filter_by(userid=current_user.id).delete()
            Post.query.filter_by(userid=current_user.id).delete()
            UserCommunity.query.filter_by(userid=current_user.id).delete()
            MealPlan.query.filter_by(user_id=current_user.id).delete()
            UserHabits.query.filter_by(userid=current_user.id).delete()
            HabitLog.query.filter_by(userid=current_user.id).delete()
            WorkoutPlan.query.filter_by(user_id=current_user.id).delete()
            WaterLog.query.filter_by(userid=current_user.id).delete()
            SecurityLog.query.filter_by(user_id=current_user.id).delete()
            UserProgress.query.filter_by(user_id=current_user.id).delete()
            User.query.filter_by(id=current_user.id).delete()

            db.session.commit()
            logout_user()
            return redirect(url_for('accounts.login'))
        flash("Password incorrect.")
        return redirect(url_for('accounts.delete_account'))
    return render_template('accounts/edit.html', form=form, action="Delete")


@accounts_bp.route('/account', methods=['GET', 'POST'])
@login_required
def account():
    """
    This function is the route for the user's account page. Users can calculate their BMI,
    track their weight progress, and receive guidance on daily calorie intake based on a
    fitness goal.

    return Renders the account page with calculated results and the weight progress graph.
    """
    form = CalculatorForm()

    user_progress = UserProgress.query.filter_by(user_id=current_user.id).all()

    dates = [entry.date for entry in user_progress]
    weights = [entry.weight for entry in user_progress]

    fig, ax = plt.subplots()
    ax.plot(dates, weights, marker="o", linestyle ="-", color="g")

    ax.set_xlabel('Date')
    ax.set_ylabel('Weight (kg)')
    ax.set_title('User Weight Progress')

    img = BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    img_b64 = base64.b64encode(img.getvalue()).decode('utf-8')
    img.close()

    # initialize
    bmi = None
    status = None
    calories = None
    goal = None

    if form.validate_on_submit():
        age = form.age.data
        height_cm = form.height.data
        weight = form.weight.data
        gender = form.gender.data
        activity_level = form.activity.data
        goal = form.goal.data

        # BMI
        height_m = height_cm / 100
        bmi = weight / (height_m ** 2)
        if bmi < 18.5:
            status = "Underweight"
        elif bmi < 24.9:
            status = "Normal"
        else:
            status = "Overweight"

        # BMR
        if gender == 'male':
            bmr = 10 * weight + 6.25 * height_cm - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height_cm - 5 * age - 161

        # TDEE
        activity_factors = {1: 1.2, 2: 1.375, 3: 1.55, 4: 1.725, 5: 1.9}
        tdee = bmr * activity_factors.get(activity_level, 1.2)
        if goal == 'lose':
            tdee -= 500
        elif goal == 'gain':
            tdee += 500
        calories = tdee

        # Storing the calorie goal in the database
        user = User.query.filter_by(id=current_user.id).first()
        user.calorie_goal = calories
        db.session.commit()

        # store in session so it sticks when user navigate away
        session['calc'] = {
            'age': age,
            'height_cm': height_cm,
            'weight': weight,
            'gender': gender,
            'activity': activity_level,
            'goal': goal,
            'bmi': bmi,
            'status': status,
            'calories': calories
        }

    elif session.get('calc'):
        data = session['calc']
        form.age.data = data['age']
        form.height.data = data['height_cm']
        form.weight.data = data['weight']
        form.gender.data = data['gender']
        form.activity.data = data['activity']
        form.goal.data = data['goal']
        bmi = data['bmi']
        status = data['status']
        calories = data['calories']
        goal = data['goal']

    # Reuse data for user progress
    current_user_progress = UserProgress.query.filter_by(user_id=current_user.id,
                                                         date=datetime.utcnow().date()).first()
    if current_user_progress:
        current_user_progress.weight = form.weight.data
    else:
        userProgress = UserProgress(
            user_id=current_user.id,
            date=datetime.utcnow().date(),
            weight=form.weight.data
        )
        db.session.add(userProgress)
    db.session.commit()

    return render_template(
        'accounts/account.html',
        form=form,
        bmi=bmi,
        status=status,
        calories=calories,
        goal=goal,
        img_b64=img_b64
    )
