"""
    forms.py

    Provides community related forms.
    This module provides forms for community, community creator and a community post.
"""

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired

class CommunityForm(FlaskForm):
    """
    This class represents a form for a community.

    parameter FlaskForm containing title, body
    returns none
    """
    # Declaring the form's fields
    title = StringField(validators=[DataRequired()])
    body = TextAreaField(validators=[DataRequired()])
    # Declaring the submit field for submitting the data
    submit = SubmitField()


class CommunityCreatorForm(FlaskForm):
    """
    This class represents a form for creating a community.

    parameter FlaskForm containing name, description, difficulty, category, image file,
              daily challenge
    returns none
    """
    # Declaring the form's fields
    name = StringField(validators=[DataRequired()])
    description = TextAreaField(validators=[DataRequired()])
    difficulty = SelectField(choices=[
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced")
    ], validators=[DataRequired()])
    category = SelectField(choices=[
        ("exercise", "Exercise & Gym"),
        ("diet", "Diet & Nutrition"),
        ("yoga", "Yoga & Flexibility"),
        ("meditation", "Meditation & Mindfulness"),
        ("lifestyle", "Lifestyle & Recovery"),
        ], validators=[DataRequired()])
    image_filename = SelectField(choices=[
        ("gym.jpeg", "Gym"),
        ("diet.jpg", "Diet"),
        ("yoga.jpg", "Yoga"),
        ("meditate.jpg", "Meditation"),
        ("default_community_banner.png", "Default")])
    daily_challenge = TextAreaField()
    # Declaring the submit field for submitting the data
    submit = SubmitField()


class CommunityFilterForm(FlaskForm):
    """
    This class represents a form for filtering a community.

    parameter FlaskForm containing category, difficulty
    returns none
    """
    # Declaring the form's fields
    category = SelectField(choices=[
        ("all", "All"),
        ("exercise", "Exercise & Gym"),
        ("diet", "Diet & Nutrition"),
        ("yoga", "Yoga & Flexibility"),
        ("meditation", "Meditation & Mindfulness"),
        ("lifestyle", "Lifestyle & Recovery"),
    ])
    difficulty = SelectField(choices=[
        ("all", "All"),
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced")
    ])

# Creating a form for the community posts
class PostsForm(FlaskForm):
    """
    This class represents a form for creating a message board post.

    parameter FlaskForm containing title of post, body of post
    returns none
    """
    # Declaring the required fields for the form
    title = StringField('Title', validators=[DataRequired()])
    body = TextAreaField('Body', validators=[DataRequired()])
    # Declaring the submit field for submitting the data
    submit = SubmitField('Submit')
