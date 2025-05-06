"""
    forms.py

    Provides meal related forms.
    This module provides forms logging a meal.
"""

from flask_wtf import FlaskForm
from wtforms import SelectField, DateField, SubmitField
from wtforms.validators import DataRequired

class MealLogForm(FlaskForm):
    """
    This class represents a form for logging a meal.

    parameter FlaskForm containing meal, date
    returns none
    """
    meal = SelectField('Meal', coerce=int, validators=[DataRequired()])
    date = DateField('Date', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField('Log Meal')
