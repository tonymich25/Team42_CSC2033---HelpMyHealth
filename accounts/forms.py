"""
    forms.py

    Provides account related forms.
    This module provides forms for registration, login, logout, updating a password,
    deleting an account and forms for the progress and fitness calculators.
    There are also custom validators for password strength and valid phone numbers.
"""

# pylint: disable=too-few-public-methods, unused-argument

import re
from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField, EmailField, IntegerField, SelectField
from wtforms.validators import DataRequired, EqualTo, ValidationError

def strong_password(form, field):
    """
    This function is a custom validator for checking the strength of a password.
    Passwords must meet the following criteria: 8 - 15 characters in length,
    contain at least one lowercase
    letter, one uppercase letter, one numerical digit, and one special character.
    A validation error is raised
    if criteria are not met.

    :parameter field: The field containing the password value
    :returns none
    """
    if len(field.data) < 8 or len(field.data) > 15:
        raise ValidationError('Password must be 8-15 characters long')
    if not re.search(r"[a-z]", field.data):
        raise ValidationError('Password must contain at least 1 lowercase letter')
    if not re.search(r"[A-Z]", field.data):
        raise ValidationError('Password must contain at least 1 uppercase character')
    if not re.search(r"[0-9]", field.data):
        raise ValidationError('Password must contain at least 1 digit')
    if not re.search(r"[^A-Za-z0-9]", field.data):
        raise ValidationError('Password must contain at least 1 special character')

def letters_or_hyphen(form, field):
    """
    This function checks that a field contains only letters or hyphens. A validation error is raised
    if criteria are not met.

    :parameter field: The field containing the string
    :returns: none
    """
    if not re.search(r"^[a-zA-Z-]+$", field.data):
        raise ValidationError('String must contain only Letters or Hyphens')

def uk_mobile(form, field):
    """
    This function checks that a field contains a valid UK phone number.
    A validation error is raised if not.

    :parameter field: The field containing the phone number
    :returns none
    """
    if not re.match(r"^07\d{9}$", field.data):
        raise ValidationError('Phone number must be a valid UK mobile number')



class RegistrationForm(FlaskForm):
    """
    This class represents a form for user account registration.

    parameter FlaskForm containing email, first name, last name, phone number,
    password, confirmation of password
    returns none
    """
    email = EmailField(validators=[DataRequired()])
    firstname = StringField(validators=[DataRequired(), letters_or_hyphen])
    lastname = StringField(validators=[DataRequired(), letters_or_hyphen])
    phone = StringField(validators=[DataRequired(),uk_mobile])
    password = PasswordField(validators=[DataRequired(), strong_password])
    confirm_password = PasswordField(validators=[DataRequired(), EqualTo('password',
                                    message='Both password fields must be equal!')])
    submit = SubmitField()


class LoginForm(FlaskForm):
    """
    This class represents a form for user login.

    parameter FlaskForm containing email, password, recaptcha
    returns none
    """
    email = EmailField(validators=[DataRequired()])
    password = PasswordField(validators=[DataRequired()])
    recaptcha = RecaptchaField()
    submit = SubmitField()


class UpdatePasswordForm(FlaskForm):
    """
    This class represents a form for updating account password.

    parameter FlaskForm containing new password, new password confirmation, current password,
    current password confirmation
    returns none
    """
    new_password = PasswordField(validators=[DataRequired(), strong_password])
    confirm_new_password = PasswordField(validators=[DataRequired(),
                                        EqualTo('new_password',
                                        message='Both new passwords must be equal!')])
    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(validators=[DataRequired(),
                                    EqualTo('password',
                                    message='Both password fields must be equal!')])
    submit = SubmitField()


class DeleteAccountForm(FlaskForm):
    """
    This class represents a form for deleting an account.

    parameter FlaskForm containing current password, current password confirmation
    returns none
    """
    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(validators=[DataRequired(),
                                    EqualTo('password',
                                    message='Both password fields must be equal!')])
    submit = SubmitField()


class CalculatorForm(FlaskForm):
    """
    This class represents a form for calculating the user's fitness metrics.

    parameter FlaskForm containing age, height, weight, gender, activity level, goal
    returns none
    """
    age = IntegerField('Age', validators=[DataRequired()])
    height = IntegerField('Height (cm)', validators=[DataRequired()])
    weight = IntegerField('Weight (kg)', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[('male', 'Male'), ('female', 'Female')],
                         validators=[DataRequired()])
    activity = SelectField('Activity Level', choices=[(1, 'Sedentary'),
                            (2, 'Light'), (3, 'Moderate'),
                            (4, 'Active'), (5, 'Very Active')],
                            coerce=int, validators=[DataRequired()])
    goal = SelectField('Goal', choices=[('lose', 'Lose Weight'),
                        ('maintain', 'Maintain Weight'), ('gain', 'Gain Weight')],
                       validators=[DataRequired()])


class UserProgressForm(FlaskForm):
    """
    This class represents a form for calculating the user's fitness progress.

    parameter FlaskForm containing weight and workouts
    returns none
    """
    weight = IntegerField('Weight (kg)', validators=[])
    workouts = StringField('Workouts', validators=[])
    submit = SubmitField('Log Entry')
