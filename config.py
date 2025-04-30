from email.policy import default

from argon2.exceptions import HashingError
from flask import Flask
import base64
import secrets

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import MetaData
from datetime import datetime
from flask_login import UserMixin, LoginManager
from dotenv import load_dotenv
import pyotp
import os

from sqlalchemy.orm import foreign

# Loading the env file
load_dotenv()
app = Flask(__name__)

app.url_map.strict_slashes = False

# SECRET KEY FOR FLASK FORMS
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['RECAPTCHA_PRIVATE_KEY'] = os.getenv('RECAPTCHA_PRIVATE_KEY')
app.config['RECAPTCHA_PUBLIC_KEY'] = os.getenv('RECAPTCHA_PUBLIC_KEY')

# Initialising Login Manager
login_manager = LoginManager()
login_manager.init_app(app)


# Rate Limiter
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[limit.strip() for limit in os.getenv("DEFAULT_LIMITS").split(";")]
)



# DATABASE CONFIGURATION
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URI')
app.config['SQLALCHEMY_ECHO'] = True if os.getenv('SQLALCHEMY_ECHO') == 'True' else False
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = bool(os.getenv('SQLALCHEMY_TRACK_MODIFICATIONS'))

metadata = MetaData(
    naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_names)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s"
    }
)

# Declaring the database
db = SQLAlchemy(app, metadata=metadata)
migrate = Migrate(app, db)

# Database tables

class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)

    # User authentication information.
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(100), nullable=False)

    # User information
    firstname = db.Column(db.String(100), nullable=False)
    lastname = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(100), nullable=False)

    # Role information
    role = db.Column(db.String(100), nullable=False)

    # Log information
    log = db.relationship("Log", uselist=False, back_populates="user")

    # MFA information
    multifactorkey = db.Column(db.String(100), nullable=False)
    multifactorenabled = db.Column(db.Boolean, nullable=False)

    # Salt for runtime encryption key
    salt = db.Column(db.String(100), nullable=False)

    # Login manager properties
    active = db.Column(db.Boolean, nullable=False, default=True)

    # List of the user's communities
    user_communities = db.relationship('UserCommunity', back_populates='user')

    xp = db.Column(db.Integer, nullable=False)
    current_water = db.Column(db.Integer, nullable=False)
    current_streak = db.Column(db.Integer, nullable=False)
    height = db.Column(db.Integer, nullable=True)
    weight = db.Column(db.Integer, nullable=True)
    start_weight = db.Column(db.Integer, nullable=True)
    weight_goal = db.Column(db.Integer, nullable=True)
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(100), nullable=True)
    avatar = db.Column(db.Integer, nullable=True)
    calorie_goal = db.Column(db.Integer, nullable=True)
    meal_plans = db.relationship("MealPlan", back_populates="user", foreign_keys="MealPlan.user_id")
    workout_plans = db.relationship("WorkoutPlan", back_populates="user")

    # User posts
    posts = db.relationship("Post", back_populates="user")

    # Declaring a constructor
    def __init__(self, email, firstname, lastname, phone, password):
        self.email = email
        self.firstname = firstname
        self.lastname = lastname
        self.phone = phone
        self.password = password
        self.role = "end_user"
        self.multifactorkey = pyotp.random_base32()
        self.multifactorenabled = False
        self.salt = base64.b64encode(secrets.token_bytes(32)).decode()
        self.xp = 0
        self.current_water = 0
        self.current_streak = 0
        self.active = False
        self.current_water = 3000

    @login_manager.user_loader
    def load_user(id):
        return User.query.get(int(id))

    def get_id(self):
        return int(self.id)

    def check_password(self, password):
        # An incorrect password hash will return an error
        try:
            correctPassword = passwordHasher.verify(self.password, password)
        except:
            correctPassword = False
        return correctPassword

    # Declaring a method for generating a log
    def generate_log(self):
        user_log = Log(self.id)
        self.log = user_log
        db.session.commit()

class Log(db.Model):
    __tablename__ = 'logs'

    # Declaring the fields for the log table
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'))
    registration = db.Column(db.DateTime, nullable=False)
    latestlogin = db.Column(db.DateTime, nullable=True)
    previouslogin = db.Column(db.DateTime, nullable=True)
    latestIP = db.Column(db.String(100), nullable=True)
    previousIP = db.Column(db.String(100), nullable=True)
    user = db.relationship("User", back_populates="log")

    # Declaring the constructor
    def __init__(self, userid):
        self.userid = userid
        self.registration = datetime.now()


class SecurityLog(db.Model):
    __tablename__ = 'security_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(100), nullable=False)
    ip_address = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now, nullable=False)
    type =  db.Column(db.String(20), nullable=False, default='INFO')
    user = db.relationship("User", backref="security_logs")


class Post(db.Model):
    __tablename__ = 'posts'
    # Declaring the fields for the posts table
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'))
    communityid = db.Column(db.Integer, db.ForeignKey('communities.id'))
    created = db.Column(db.DateTime, nullable=False)
    title = db.Column(db.Text, nullable=False)
    body = db.Column(db.Text, nullable=False)
    user = db.relationship("User", back_populates="posts")
    community = db.relationship("Community", back_populates="posts")

    # Declaring the constructor
    def __init__(self, userid, communityid, title, body):
        self.userid = userid
        self.communityid = communityid
        self.created = datetime.now()
        self.title = title
        self.body = body

class Community(db.Model):
    __tablename__ = 'communities'
    # Declaring the fields for the communities table
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    user_communities = db.relationship('UserCommunity', back_populates='community')
    posts = db.relationship("Post", order_by=Post.id, back_populates="community")
    daily_challenge = db.Column(db.Text, nullable=True)
    image_filename = db.Column(db.Text, nullable=False, default="default_community_banner.png")
    difficulty = db.Column(db.Text, nullable=False)
    category = db.Column(db.Text, nullable=False)
    creatorid = db.Column(db.Integer, nullable=False)

    def user_is_joined(self, userid, communityid):
        if UserCommunity.query.filter_by(userid=userid, communityid=communityid).first():
            return True
        else:
            return False


    # Declaring the constructor
    def __init__(self, name, description, daily_challenge, image_filename, difficulty, category, creatorid):
        self.name = name
        self.description = description
        self.daily_challenge = daily_challenge
        self.image_filename = image_filename
        self.difficulty = difficulty
        self.category = category
        self.creatorid = creatorid



class UserCommunity(db.Model):
    __tablename__ = 'userCommunity'
    userid = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    communityid = db.Column(db.Integer, db.ForeignKey('communities.id'), primary_key=True)

    # Relationships
    user = db.relationship('User', back_populates='user_communities')
    community = db.relationship('Community', back_populates='user_communities')


class UserProgress(db.Model):
    __tablename__ = "UserProgress"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow().date(), nullable=False)
    weight = db.Column(db.Float)

class Workout(db.Model):
    __tablename__ = 'workouts'
    # Declaring the fields for the workouts table
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, nullable=False)
    difficulties = db.Column(db.Text, nullable=True)
    description = db.Column(db.String(100), nullable=True)

class WorkoutPlan(db.Model):
    __tablename__ = 'workoutPlans'
    # Declaring the fields for the workout plans table
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(10), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    user = db.relationship("User", foreign_keys = user_id)
    workout = db.relationship('Workout', foreign_keys = workout_id)


class Meal(db.Model):
    __tablename__ = 'meals'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    ingredients = db.Column(db.Text, nullable=False)
    meal_plan_id = db.Column(db.Integer, db.ForeignKey('mealPlans.id'), nullable=True)
    meal_plan = db.relationship("MealPlan", back_populates="meals")

    # Declaring the constructor
    def __init__(self, name, calories, ingredients):
        self.name = name
        self.calories = calories
        self.ingredients = ingredients


class MealLog(db.Model):
    __tablename__ = 'meal_logs'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, nullable=False)
    meal_id = db.Column(db.Integer, db.ForeignKey('meals.id'), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, nullable=False)

    meal = db.relationship("Meal", backref="logs")

    def __init__(self, userid, meal_id, calories, date):
        self.userid = userid
        self.meal_id = meal_id
        self.calories = calories
        self.date = date




class MealPlan(db.Model):
    __tablename__ = 'mealPlans'
    id = db.Column(db.Integer, primary_key=True)
    total_calories = db.Column(db.Integer, nullable=False)
    meals = db.relationship("Meal", back_populates="meal_plan")
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    user = db.relationship("User", back_populates="meal_plans")

    def __init__(self, total_calories, meals, user):
        self.total_calories = total_calories
        self.meals = meals
        self.user = user


class Habit(db.Model):
    __tablename__ = 'habits'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, nullable=False)
    image_filename = db.Column(db.Text, nullable=False)
    color = db.Column(db.Text, nullable=False)


class UserHabits(db.Model):
    __tablename__ = 'userHabits'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    habitid = db.Column(db.Integer, db.ForeignKey('habits.id'), nullable=False)
    habit = db.relationship("Habit")

    def is_completed_for_day(self, userid, target_date):
        log = HabitLog.query.filter_by(habitid=self.id, userid=userid, date=target_date).first()
        if log:
            return log.completed
        else:
            return False


class HabitLog(db.Model):
    __tablename__ = 'habitLogs'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    habitid = db.Column(db.Integer, db.ForeignKey('habits.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    completed = db.Column(db.Boolean, nullable=False, default=False)

class WaterLog(db.Model):
    __tablename__ = 'water_logs'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)

    def __init__(self, userid, amount, date):
        self.userid = userid
        self.amount = amount
        self.date = date


# IMPORT BLUEPRINTS
from home.views import home_bp
from accounts.views import accounts_bp, passwordHasher
from workouts.views import workouts_bp
from community.views import community_bp
from meals.views import meals_bp
from information.views import information_bp
from security.views import security_bp

# REGISTER BLUEPRINTS
app.register_blueprint(home_bp)
app.register_blueprint(accounts_bp)
app.register_blueprint(workouts_bp)
app.register_blueprint(community_bp)
app.register_blueprint(meals_bp)
app.register_blueprint(information_bp)
app.register_blueprint(security_bp)