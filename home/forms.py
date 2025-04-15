from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from sqlalchemy import asc
from wtforms import StringField, SubmitField, HiddenField, SelectField
from wtforms.validators import DataRequired

from config import UserHabits


class HabitCreatorForm(FlaskForm):

   name = StringField(validators=[DataRequired()])
   image_filename = SelectField("Emoji",choices=[
       ("🍎", "🍎"),
       ("🏋️‍♂️", "🏋️‍♂️"),
       ("🧘‍♀️", "🧘‍♀️"),
       ("🏃‍♂️", "🏃‍♂️"),
       ("💧", "💧"),
   ],validators=[DataRequired()])
   submit = SubmitField()




class HabitEditorForm(FlaskForm):


   habits = HiddenField('Habit ID', validators=[DataRequired()])
   name = StringField(validators=[DataRequired()])
   image_filename = SelectField("Emoji",choices=[
       ("🍎", "🍎"),
       ("🏋️‍♂️", "🏋️‍♂️"),
       ("🧘‍♀️", "🧘‍♀️"),
       ("🏃‍♂️", "🏃‍♂️"),
       ("💧", "💧"),
   ],validators=[DataRequired()])
   submit = SubmitField()