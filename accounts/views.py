from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user

from accounts.forms import RegistrationForm
#from accounts.forms import LoginForm

accounts_bp = Blueprint('accounts', __name__, template_folder='templates')

@accounts_bp.route('/register')
def register():
    return render_template('accounts/register.html')

@accounts_bp.route('/login')
def login():
    return render_template('accounts/login.html')

@accounts_bp.route('/account')
def account():
    return render_template('accounts/account.html')



#def logout():



#def unlock():