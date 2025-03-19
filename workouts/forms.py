from flask_wtf import FlaskForm
from sqlalchemy import Integer
from wtforms import StringField, IntegerField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length, regexp, Email

class WorkoutPlanForm(FlaskForm):
    # Declaring the form's attributes
    mon = IntegerField()
    tue = IntegerField()
    wed = IntegerField()
    thur = IntegerField()
    fri = IntegerField()
    sat = IntegerField()
    sun = IntegerField()
    submit = SubmitField()