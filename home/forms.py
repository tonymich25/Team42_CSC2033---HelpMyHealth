from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from sqlalchemy import asc
from wtforms.fields.choices import SelectField
from wtforms.fields.simple import StringField, SubmitField
from wtforms.validators import DataRequired

from config import UserHabits


class HabitCreatorForm(FlaskForm):

    name = StringField(validators=[DataRequired()])
    image_filename = SelectField(choices=[
        ("food.png", "food1.png"),
        ("gym.png", "gym1.png"),
        ("meditate.png", "meditate1.png"),
        ("running.png", "running1.png"),
        ("water.png", "water1.png"),
    ],validators=[DataRequired()])
    color = SelectField(choices=[
        ("#ff0000", "Red"),
        ("#00ff00", "green"),
        ("#0000ff", "blue"),
        ("#ffff00", "yellow"),
        ("#ff1493", "Pink")],
        validators=[DataRequired()])
    submit = SubmitField()




class HabitEditorForm(FlaskForm):


                        #idk what this is
    habits = SelectField(choices=[],validators=[DataRequired()])
    name = StringField(validators=[DataRequired()])
    image_filename = SelectField(choices=[
        ("food.png", "food1.png"),
        ("gym.png", "gym1.png"),
        ("meditate.png", "meditate1.png"),
        ("running.png", "running1.png"),
        ("water.png", "water1.png"),
    ], validators=[DataRequired()])
    color = SelectField(choices=[
        ("#ff0000", "Red"),
        ("#00ff00", "green"),
        ("#0000ff", "blue"),
        ("#ffff00", "yellow"),
        ("#ff1493", "Pink")],
        validators=[DataRequired()])
    submit = SubmitField()