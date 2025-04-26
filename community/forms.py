from flask import Flask
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired

class CommunityForm(FlaskForm):
    title = StringField(validators=[DataRequired()])
    body = TextAreaField(validators=[DataRequired()])
    submit = SubmitField()


class CommunityCreatorForm(FlaskForm):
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
        ("diet.jpg", "diet"),
        ("gym.jpeg", "gym"),
        ("yoga.jpg", "yoga"),
        ("meditate.png", "meditation"),
        ("default_community_banner.png", "default fix")])
    daily_challenge = TextAreaField()
    submit = SubmitField()


class CommunityFilterForm(FlaskForm):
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
    # Declaring the required fields for the form
    title = StringField(validators=[DataRequired()])
    body = TextAreaField(validators=[DataRequired()])
    submit = SubmitField()