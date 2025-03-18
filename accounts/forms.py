from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired
import re



class RegistrationForm(FlaskForm):

    def password_strength_check(self, password):
        min_length = 8
        max_length = 15
        uppercase_regex = re.compile(r'[A-Z]')
        lowercase_regex = re.compile(r'[a-z]')
        digit_regex = re.compile(r'\d')
        special_char_regex = re.compile(r'[!@?<>`¬"|#£$%^&*()_+={}[\];:,.~\\/-]')

        if len(password) <= min_length or len(password) >= max_length:
            print('length')
            return "Password doesn't meet criteria. Make sure it is between 8-15 characters long"

        if not uppercase_regex.search(password) or not lowercase_regex.search(password):
            return "Password is too weak. Make sure it has at least one upper and lower case letter"

        if not digit_regex.search(password):
            return "Password is too weak. Make sure it has at least one digit"

        if not special_char_regex.search(password):
            return "Password is too weak. Make sure it has at least one special character"

        return "Password meets strength criteria"

#class LoginForm(FlaskForm):
