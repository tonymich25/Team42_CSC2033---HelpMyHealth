"""
    config.py

    Declares the database and the classes for its objects to be made from.
    This module provides functionality for each table of the database as well as registering
    the blueprints of the other modules.
"""

# pylint: disable=too-few-public-methods, too-many-locals, too-many-statements
# pylint: disable=too-many-instance-attributes, too-many-positional-arguments


import base64
import os
import secrets
from datetime import datetime

from dotenv import load_dotenv
import pyotp
from flask import Flask, url_for, render_template, redirect
from flask_login import LoginManager, UserMixin, current_user
from flask_admin import  Admin
from flask_admin import AdminIndexView
from flask_admin.contrib.sqla import ModelView
from flask_admin.menu import MenuLink
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData

# Loading the env file
load_dotenv()
app = Flask(__name__)

app.url_map.strict_slashes = False

# SECRET KEY FOR FLASK FORMS
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['RECAPTCHA_PRIVATE_KEY'] = os.getenv('RECAPTCHA_PRIVATE_KEY')
app.config['RECAPTCHA_PUBLIC_KEY'] = os.getenv('RECAPTCHA_PUBLIC_KEY')
app.config['DEBUG'] = True
app.config['SQLALCHEMY_ECHO'] = True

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
app.config['SQLALCHEMY_ECHO'] = os.getenv('SQLALCHEMY_ECHO') == 'True'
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
    """
       Creates a user in the app to be added to the database.

        Attributes:
            id                  Unique identifier for the user
            email               User's email address
            password            User's password to ensure security when logging in
            firstname           The user's first name
            lastname            The user's surname
            phone               The user's phone number
            role                The user's role in the application for role-based access
            multifactorkey      The user's unique key used for multifactor authentication
            multifactorenabled  A boolean attribute to tell if
                                the user has enabled multifactor authentication
            salt                A unique string for use when encrypting
            active              A boolean attribute to tell if the user has logged in yet
            xp                  A count of how much xp the user has gained
                                so their level can be calculated
            current_water       The user's current daily water goal
            current_streak      The number of days the user has consecutively logged in
            height              The height that the user has given
            weight              The weight that the user has given
            start_weight        The weight that the user will be starting at
            weight_goal         The weight that the user has chose to aim for
            age                 The age of the user
            gender              The gender of the user
            avatar              The avatar picture that the user has chosen
            calorie_goal        The number of calories the user has chosen to aim for
       """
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
    meal_plans = db.relationship("MealPlan", back_populates="user",
                                 foreign_keys="MealPlan.user_id")
    workout_plans = db.relationship("WorkoutPlan", back_populates="user", cascade='all, delete-orphan')

    # User posts
    posts = db.relationship("Post", back_populates="user")

    # Security Logs
    security_logs = db.relationship('SecurityLog', backref='user', passive_deletes=True)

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
        """
            Returns a user from the database.

            :param id: The ID of the user to find
            :return: The ids corresponding record in the database
        """
        return User.query.get(int(id))

    def get_id(self):
        """
            Returns user's id

            :return: The user's id
        """
        return int(self.id)

    def check_password(self, password):
        """
            Checks if the given password matches the stored hashed password

            :param password: The password the user entered
            :return: Boolean value depending on if the password is correct
        """
        # An incorrect password hash will return an error
        try:
            correct_password = passwordHasher.verify(self.password, password)
        except:
            correct_password = False
        return correct_password

    # Declaring a method for generating a log
    def generate_log(self):
        """
            Creates a Log for a user
        """
        user_log = Log(self.id)
        self.log = user_log
        db.session.commit()

class Log(db.Model):
    """
        Creates a Log in the app to be added to the database.

        Attributes:
            id                  A unique identifier for a log
            userid              A foreign key to identifier what user the log belongs to
            registration        The date that the user registered their account
            latestlogin         The date of the user's last login
            previouslogin       The data of the user's last login before latestlogin
            latestIP            The last IP address that the user logged in with
            previousIP          The last IP address that the user logged in with before latestIP
    """

    __tablename__ = 'logs'

    # Declaring the fields for the log table
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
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
    """
        Creates a SecurityLog in the app to be added to the database.

        Attributes:
            id              A unique identifier for the security log
            user_id         A foreign key to identify the log's user
            event_type      The type of event that the log is for
            description     A short description of the event
            ip_address      The IP address that the event came from
            timestamp       The time that the event occurred
            type            The type of log
    """
    __tablename__ = 'security_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    event_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(100), nullable=False)
    ip_address = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now, nullable=False)
    type =  db.Column(db.String(20), nullable=False, default='INFO')



class Post(db.Model):
    """
        Creates a Post in the app to be added to the database.

        Attributes:
            id              A unique identifier for the post
            userid          A foreign key to identify the post's user
            communityid     A foreign key to identify what community the post belongs to
            created         The date that the post was created
            title           The title of the post
            body            The main body of the post
    """
    __tablename__ = 'posts'
    # Declaring the fields for the posts table
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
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
    """
            Creates a Community in the app to be added to the database.

            Attributes:
                id                  A unique identifier for the community
                name                The name of the community
                description         A short description of the community
                daily_challenge     The daily challenge for the community's members
                image_filename      The image will be shown for the community
                difficulty          The difficulty level of the community
                category            The category that the community falls into
                creatorid           A foreign key that identifies which user created the community
    """
    __tablename__ = 'communities'
    # Declaring the fields for the communities table
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    user_communities = db.relationship('UserCommunity', back_populates='community', cascade='all, delete-orphan')
    posts = db.relationship("Post", order_by=Post.id, back_populates="community")
    daily_challenge = db.Column(db.Text, nullable=True)
    image_filename = db.Column(db.Text, nullable=False, default="default_community_banner.png")
    difficulty = db.Column(db.Text, nullable=False)
    category = db.Column(db.Text, nullable=False)
    creatorid = db.Column(db.Integer, nullable=False)

    def user_is_joined(self, userid, communityid):
        """
            Checks if the given user has joined the given community

            :param userid: The ID of the user
            :param communityid: The ID of the community
            :return: Boolean variable for if there is a record in UserCommunity
                    with the given userid and communityid
        """
        return bool(UserCommunity.query.filter_by(userid=userid, communityid=communityid).first())


    # Declaring the constructor
    def __init__(self, name, description, daily_challenge, image_filename, difficulty,
                 category, creatorid):
        self.name = name
        self.description = description
        self.daily_challenge = daily_challenge
        self.image_filename = image_filename
        self.difficulty = difficulty
        self.category = category
        self.creatorid = creatorid



class UserCommunity(db.Model):
    """
        Creates a linking table between a User and a Community

        Attributes:
            userid          A foreign key to identify the user
            communityid          A foreign key to identify the community
    """
    __tablename__ = 'userCommunity'
    userid = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    communityid = db.Column(db.Integer, db.ForeignKey('communities.id', ondelete='CASCADE'), primary_key=True)

    # Relationships
    user = db.relationship('User', back_populates='user_communities')
    community = db.relationship('Community', back_populates='user_communities')


class UserProgress(db.Model):
    """
        Creates a UserProgress object.

        Attributes:
            id              A unique identifier for the UserProgress
            user_id         A foreign key to identify the corresponding user
            date            The data that the object was created
            weight          The weight that the user has given
    """
    __tablename__ = "UserProgress"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    date = db.Column(db.Date, default=datetime.utcnow().date(), nullable=False)
    weight = db.Column(db.Float)

class Workout(db.Model):
    """
        Creates a Workout in the app to be added to the database.

        Attributes:
                id              A unique identifier for the workout
                name            The name of the workout
                difficulties    The difficulty of the workout
                description     A short description of the workout
    """
    __tablename__ = 'workouts'
    # Declaring the fields for the workouts table
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, nullable=False)
    difficulties = db.Column(db.Text, nullable=True)
    description = db.Column(db.String(100), nullable=True)

class WorkoutPlan(db.Model):
    """
        Creates a WorkoutPlan in the app to be added to the database.

        Attributes:
            id              A unique identifier for the plan
            day             The day of the workout
            user_id         A foreign key to identify the plan's user
            workout_id      A foreign key to identify the workout
    """
    __tablename__ = 'workoutPlans'
    # Declaring the fields for the workout plans table
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(10), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    user = db.relationship("User", foreign_keys = user_id)
    workout = db.relationship('Workout', foreign_keys = workout_id)


class Meal(db.Model):
    """
            Creates a Meal in the app to be added to the database.

            Attributes:
                id              A unique identifier for the meal
                name            The name of the meal
                calories        The number of calories that the meal contains
                ingredients     The ingredients used to make the meal
                meal_plan_id    A foreign key to identify what plan the meal belongs to
        """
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
    """
        Creates a MealLog in the app to be added to the database.

        Attributes:
            id              A unique identifier for the log
            userid          A foreign key to identify the log's user
            meal_id         A foreign key to identify the log's meal
            calories        The number of calories logged
            date            The date that the log is tracking for
     """
    __tablename__ = 'meal_logs'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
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
    """
        Creates a MealPlan in the app to be added to the database.

        Attributes:
            id              A unique identifier for the meal plan
            total_calories  The combined calories of all meals in the plan
            user_id         A foreign key to identify the plan's user
    """
    __tablename__ = 'mealPlans'
    id = db.Column(db.Integer, primary_key=True)
    total_calories = db.Column(db.Integer, nullable=False)
    meals = db.relationship("Meal", back_populates="meal_plan")
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    user = db.relationship("User", back_populates="meal_plans")

    def __init__(self, total_calories, meals, user):
        self.total_calories = total_calories
        self.meals = meals
        self.user = user


class Habit(db.Model):
    """
        Creates a Habit in the app to be added to the database.

        Attributes:
            id              A unique identifier for the habit
            name            The name of the habit
            image_filename  The name of the corresponding image
            color           The habit's corresponding colour
    """
    __tablename__ = 'habits'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, nullable=False)
    image_filename = db.Column(db.Text, nullable=False)
    color = db.Column(db.Text, nullable=False)


class UserHabits(db.Model):
    """
        Creates a linking table between users and habits

        Attributes:
            id              A unique identifier for the UserHabit
            userid          A foreign key to identify the user
            habitid         A foreign key to identify the habit
    """
    __tablename__ = 'userHabits'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    habitid = db.Column(db.Integer, db.ForeignKey('habits.id'), nullable=False)
    habit = db.relationship("Habit")

    def is_completed_for_day(self, userid, target_date):
        """
            Returns a user from the database.

            :param userid: The ID of the user
            :param target_date: The date to find along with the userid
            :return: Boolean value depending on if the habit is recorded as completed
        """
        log = HabitLog.query.filter_by(habitid=self.id, userid=userid, date=target_date).first()
        return log.completed if log else False


class HabitLog(db.Model):
    """
            Creates a log for the habits

            Attributes:
                id              A unique identifier for the log
                userid          A foreign key to identify the user
                habitid         A foreign key to identify the habit
                date            The date that the log is for
                completed       A boolean variable to tell if the habit has been completed
        """
    __tablename__ = 'habitLogs'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    habitid = db.Column(db.Integer, db.ForeignKey('habits.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    completed = db.Column(db.Boolean, nullable=False, default=False)

class WaterLog(db.Model):
    """
        Creates a water log to track water intake

        Attributes:
            id              A unique identifier for the log
            userid          A foreign key to identify the user
            amount          The volume of water drank
            date            The date that the log is for
    """
    __tablename__ = 'water_logs'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)

    def __init__(self, userid, amount, date):
        self.userid = userid
        self.amount = amount
        self.date = date


#from security.views import log_security_events
# DATABASE ADMINISTRATOR
class MainIndexLink(MenuLink):
    def get_url(self):
        return url_for('home.home')

class ExtendedModelView(ModelView):
    # Check if user role is db_admin
    # If true then render post and user tables
    def is_accessible(self):
        return current_user.is_authenticated and current_user.role == 'db_admin'

    # Otherwise render forbidden_access page
    def inaccessible_callback(self, name, **kwargs):
        if current_user.is_authenticated:
            # Generate log for Unauthorised Role Access Attempt
            #log_security_event(current_user, "ADMIN DB", "User tried to access DB Admin page" "WARNING")
            return render_template('errors/forbidden.html')

        return redirect(url_for('accounts.login'))


class SecuredAdminIndexView(AdminIndexView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.role == 'db_admin'

    def inaccessible_callback(self, name, **kwargs):
        if current_user.is_authenticated:
            return render_template('errors/forbidden.html')
        return redirect(url_for('accounts.login'))


class UserView(ExtendedModelView):
    column_display_pk = True
    column_hide_backrefs = False
    column_list = ('id', 'email', 'role', 'user_communities', 'password', 'firstname', 'lastname', 'phone', 'multifactorkey', 'multifactorenabled')
    app.config['FLASK_ADMIN_FLUID_LAYOUT'] = True if os.getenv('FLASK_ADMIN_FLUID_LAYOUT') == 'True' else False

    def on_model_change(self, form, model, is_created):
        # Only hash and update if a new password was entered
        if form.password.data:
            # Hash only if the password is not already hashed (optional: check length or prefix)
            model.password = passwordHasher.hash(form.password.data)
        else:
            # Don't change the password if left blank
            # Remove from form so it doesn't overwrite with empty string
            del form.password


class CommunityView(ExtendedModelView):
    column_display_pk = True
    column_hide_backrefs = False
    column_list = ('id', 'name', 'description', 'daily_challenge', 'image_filename', 'difficulty', 'category', 'creatorid')
    app.config['FLASK_ADMIN_FLUID_LAYOUT'] = True if os.getenv('FLASK_ADMIN_FLUID_LAYOUT') == 'True' else False

    can_create = False
    can_edit = True
    can_delete = True

class PostView(ExtendedModelView):
    column_display_pk = True
    column_hide_backrefs = False
    column_list = ('id', 'userid', 'communityid', 'created', 'title', 'body')
    can_create = False
    can_edit = False
    can_delete = True


admin = Admin(app, name='DB Admin', template_mode='bootstrap4', index_view=SecuredAdminIndexView())
admin._menu = admin._menu[1:]
admin.add_link(MainIndexLink(name='Home Page'))
admin.add_view(UserView(User, db.session, name='Users'))
admin.add_view(CommunityView(Community, db.session, endpoint='admin_community', name='Communities'))
admin.add_view(PostView(Post, db.session, name='Community Posts'))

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
