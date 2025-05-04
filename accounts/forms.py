# pylint: disable=too-few-public-methods

import re
from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField, EmailField, IntegerField, SelectField
from wtforms.validators import DataRequired, EqualTo, ValidationError

def strong_password(field):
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

def letters_or_hyphen(field):
    if not re.search(r"^[a-zA-Z-]+$", field.data):
        raise ValidationError('String must contain only Letters or Hyphens')

def uk_mobile(field):
    if not re.match(r"^07\d{9}$", field.data):
        raise ValidationError('Phone number must be a valid UK mobile number')



class RegistrationForm(FlaskForm):
    email = EmailField(validators=[DataRequired()])
    firstname = StringField(validators=[DataRequired(), letters_or_hyphen])
    lastname = StringField(validators=[DataRequired(), letters_or_hyphen])
    phone = StringField(validators=[DataRequired(),uk_mobile])
    password = PasswordField(validators=[DataRequired(), strong_password])
    confirm_password = PasswordField(validators=[DataRequired(), EqualTo('password',
                                    message='Both password fields must be equal!')])
    submit = SubmitField()


class LoginForm(FlaskForm):
    email = EmailField(validators=[DataRequired()])
    password = PasswordField(validators=[DataRequired()])
    recaptcha = RecaptchaField()
    submit = SubmitField()

class UpdatePasswordForm(FlaskForm):
    new_password = PasswordField(validators=[DataRequired()])
    confirm_new_password = PasswordField(validators=[DataRequired(),
                                                 EqualTo('new_password',
                                                         message='Both new passwords must be equal!')])
    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(validators=[DataRequired(),
                                                 EqualTo('password',
                                                         message='Both password fields must be equal!')])
    submit = SubmitField()

class DeleteAccountForm(FlaskForm):
    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(validators=[DataRequired(),
                                                 EqualTo('password',
                                                         message='Both password fields must be equal!')])
    submit = SubmitField()



class CalculatorForm(FlaskForm):
    age = IntegerField('Age', validators=[DataRequired()])
    height = IntegerField('Height (cm)', validators=[DataRequired()])
    weight = IntegerField('Weight (kg)', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[('male', 'Male'), ('female', 'Female')], validators=[DataRequired()])
    activity = SelectField('Activity Level', choices=[(1, 'Sedentary'), (2, 'Light'), (3, 'Moderate'),
                            (4, 'Active'), (5, 'Very Active')],
                            coerce=int, validators=[DataRequired()])
    goal = SelectField('Goal', choices=[('lose', 'Lose Weight'),
                        ('maintain', 'Maintain Weight'), ('gain', 'Gain Weight')],
                       validators=[DataRequired()])

class UserProgressForm(FlaskForm):
    weight = IntegerField('Weight (kg)', validators=[])
    workouts = StringField('Workouts', validators=[])
    submit = SubmitField('Log Entry')
