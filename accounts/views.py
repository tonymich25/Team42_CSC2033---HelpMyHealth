import flask_login
from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user
from templates import accounts
from accounts.forms import RegistrationForm, UpdatePasswordForm
from accounts.forms import LoginForm
from config import User, db, login_manager
from datetime import datetime, timedelta

accounts_bp = Blueprint('accounts', __name__, template_folder='templates')


@accounts_bp.route('/register', methods=['GET', 'POST'])
def registration():
    form = RegistrationForm()

    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already exists', category="danger")
            return redirect(url_for('accounts.registration'))

        password = form.password.data

        new_user = User(
            email=form.email.data,
            firstname=form.firstname.data,
            lastname=form.lastname.data,
            phone=form.phone.data,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        new_user.generate_log()


        flash('Account Created Successfully', category='success')

        return redirect(url_for('accounts.login'))

    return render_template('accounts/register.html', form=form)


@accounts_bp.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()


    if 'attempts' not in session:
        session['attempts'] = 0

    max_attempts = 3

    if session['attempts'] >= max_attempts:
        flash('Your account has been locked due to too many failed login attempts. Click the link below to unlock.',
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
            # Saving the log changes.
            db.session.commit()
            # If the user has only logged in once then they won't have a previous login to compare with.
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

            flash('Login successful!', category='success')
            return redirect(url_for('accounts.account'))
        else:
            session['attempts'] += 1  # Increment attempts on failed login
            flash(f'Invalid email or password. Attempt {session["attempts"]} of {max_attempts}.', category='danger')

            if session['attempts'] >= max_attempts:
                flash('Your account has been locked due to too many failed login attempts.', category='danger')
                return render_template('accounts/locked.html')

    return render_template('accounts/login.html', form=form)


@accounts_bp.route('/account', methods=['GET', 'POST'])
def account():
    return render_template('accounts/account.html', user=flask_login.current_user)


@accounts_bp.route('/logout')
def logout():
    if current_user.is_authenticated:
        logout_user()
        flash('You have been logged out.', 'success')
        return redirect(url_for('accounts.login'))
    else:
        flash('You are not logged in', category="danger")
        return redirect(url_for('accounts.login'))


@accounts_bp.route('/unlock', methods=['GET'])
def unlock_account():
    session['attempts'] = 0
    flash('Your account has been unlocked.', category='info')
    return redirect(url_for('accounts.login'))

@login_required
@accounts_bp.route('/update_password', methods=['GET', 'POST'])
def update_password():
    user = User.query.filter_by(id=current_user.id).first()
    form = UpdatePasswordForm()
    if form.validate_on_submit():
        if user.password == form.password.data:
            user.password = form.new_password.data
            db.session.commit()
            flash("Password updated.", category='success')
            return redirect(url_for('accounts.account'))
        else:
            flash("Password incorrect.")
            return redirect(url_for('accounts.update_password'))
    return render_template('accounts/edit.html', form=form, action="Update")