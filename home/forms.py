"""
    forms.py

    Provides home related forms.
    This module provides forms for creating and editing habits.
"""


# pylint: disable=too-few-public-methods

from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, HiddenField, SelectField
from wtforms.validators import DataRequired


class HabitCreatorForm(FlaskForm):
    """
    This class represents a form for creating a habit.

    parameter FlaskForm containing habit name, habit icon
    returns none
    """
    # Declaring the form's fields
    name = StringField(validators=[DataRequired()])
    image_filename = SelectField("Emoji",choices=[
       ("🍎", "🍎"),
       ("🏋️‍♂️", "🏋️‍♂️"),
       ("🧘‍♀️", "🧘‍♀️"),
       ("🏃‍♂️", "🏃‍♂️"),
       ("💧", "💧"),
    ],validators=[DataRequired()])
    # Declaring the submit field to submit the data
    submit = SubmitField()




class HabitEditorForm(FlaskForm):
    """
    This class represents a form for editing a habit.

    parameter FlaskForm containing habit name, habit icon
    returns none
    """
    # Declaring the form's fields
    habits = HiddenField('Habit ID', validators=[DataRequired()])
    name = StringField(validators=[DataRequired()])
    image_filename = SelectField("Emoji",choices=[
       ("🍎", "🍎"),
       ("🏋️‍♂️", "🏋️‍♂️"),
       ("🧘‍♀️", "🧘‍♀️"),
       ("🏃‍♂️", "🏃‍♂️"),
       ("💧", "💧"),
    ],validators=[DataRequired()])
    # Declaring the submit field to submit the data
    submit = SubmitField()
