from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from flask_login import login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, SubmitField
from wtforms.validators import DataRequired


class HabitCreatorForm(FlaskForm):

    name = StringField(validators=[DataRequired()])
    submit = SubmitField()