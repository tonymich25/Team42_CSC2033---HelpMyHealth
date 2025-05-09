"""
    forms.py

    Provides workout related forms.
    This module provides a form for replacing a workout on given day.
"""

from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired

class WorkoutReplaceForm(FlaskForm):
    """
    This class represents a form for logging a workout.

    parameter FlaskForm containing day of week, workout, difficulty level
    returns none
    """
    # Declaring the form's attributes
    day = SelectField('Day', choices=[(1, "Monday"),
                                      (2, "Tuesday"),
                                      (3, "Wednesday"),
                                      (4, "Thursday"),
                                      (5, "Friday"),
                                      (6, "Saturday"),
                                      (7, "Sunday")],
                                        validators=[DataRequired()])
    workout = SelectField('Workout', choices=[],validators=[DataRequired()])
    difficulty = SelectField('Difficulty', choices=[("Beginner", "Beginner"),
                                                    ("Intermediate", "Intermediate"),
                                                    ("Hard", "Hard")],validators=[DataRequired()])
    # Declaring the submit field to submit the data
    submit = SubmitField()
