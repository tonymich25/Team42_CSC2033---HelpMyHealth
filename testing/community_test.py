"""
    community_test.py

    Provides tests for the community page.
"""

# pylint: disable=redefined-outer-name

import pytest
from flask import url_for
from flask_login import FlaskLoginClient
from app import app
from config import User, Workout, WorkoutPlan, db
from workouts.forms import WorkoutReplaceForm


app.test_client_class = FlaskLoginClient

@pytest.fixture
def client():
    """Creates a Flask test client."""
    with app.test_client() as client:
        yield client

@pytest.fixture
def test_user():
    """Creates a test user in the database."""
    user = User(email='test@example.com', password='password', firstname='Test',
                lastname='User', phone='1234567890')
    with app.app_context():
        db.session.add(user)
        db.session.commit()
        return user.id

@pytest.fixture
def logged_in_client(test_user):
    """Creates a logged-in test client."""
    with app.test_client(user=User.query.get(test_user)) as client:
        yield client

@pytest.fixture
def initial_workouts():
    """Adds initial workout data to the database."""
    with app.app_context():
        if not Workout.query.all():
            db.session.add_all([
                Workout(name="Sit Ups", difficulties="Beginner",
                        description="Do 10 Sit Ups"),
                Workout(name="Sit Ups", difficulties="Intermediate",
                        description="Do 20 Sit Ups"),
                Workout(name="Sit Ups", difficulties="Hard",
                        description="Do 30 Sit Ups"),
                Workout(name="Plank", difficulties="Beginner",
                        description="Do a 30 second long plank"),
                Workout(name="Plank", difficulties="Intermediate",
                        description="Do a minute long plank"),
                Workout(name="Plank", difficulties="Hard",
                        description="Do a 2 minute long plank"),
                Workout(name="Bench Press", difficulties="Beginner",
                        description="10 reps of 50kg bench press"),
                Workout(name="Bench Press", difficulties="Intermediate",
                        description="10 reps of 80kg bench press"),
                Workout(name="Bench Press", difficulties="Hard",
                        description="10 reps of 100kg bench press"),
            ])
            db.session.commit()

@pytest.fixture
def existing_workout_plan(test_user, initial_workouts):
    """Creates an existing workout plan for the test user."""
    with app.app_context():
        workout = Workout.query.filter_by(name="Sit Ups", difficulties="Beginner").first()
        plan = WorkoutPlan(user_id=test_user, day="Monday", workout_id=workout.id)
        db.session.add(plan)
        db.session.commit()

def test_workouts_page_logged_out(client):
    """Tests that the workouts page redirects to login when the user is not logged in."""
    response = client.get(url_for('workouts.workouts'))
    assert response.status_code == 302
    assert url_for('auth.login') in response.location

def test_workouts_page_logged_in(logged_in_client, initial_workouts):
    """Tests that the workouts page renders correctly when the user is logged in."""
    response = logged_in_client.get(url_for('workouts.workouts'))
    assert response.status_code == 200
    assert b"Your Workout Plan" in response.data
    assert b"Monday" in response.data
    assert b"Tuesday" in response.data
    assert b"Workout" in response.data
    assert b"Difficulty" in response.data
    assert b"Day" in response.data
    assert isinstance(response.form, WorkoutReplaceForm)
    # Check if workout choices are populated
    assert ('Sit Ups', 'Sit Ups') in response.form.workout.choices
    assert ('Plank', 'Plank') in response.form.workout.choices
    assert ('Bench Press', 'Bench Press') in response.form.workout.choices

def test_workouts_page_displays_existing_workouts(logged_in_client, existing_workout_plan,
                                                  initial_workouts):
    """Tests that existing workouts are displayed on the workouts page."""
    response = logged_in_client.get(url_for('workouts.workouts'))
    assert response.status_code == 200
    assert b"Sit Ups" in response.data
    assert b"Beginner" in response.data

def test_replace_workout(logged_in_client, test_user, initial_workouts):
    """Tests that a user can successfully replace a workout."""
    with app.app_context():
        initial_plan_count = WorkoutPlan.query.filter_by(user_id=test_user).count()
        sit_ups_hard = Workout.query.filter_by(name="Sit Ups", difficulties="Hard").first()
        assert sit_ups_hard is not None

    response = logged_in_client.post(
        url_for('workouts.workouts'),
        data={
            'workout': 'Sit Ups',
            'difficulty': 'Hard',
            'day': '2'  # Tuesday
        },
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Your Workout Plan" in response.data
    assert b"Sit Ups" in response.data
    assert b"Hard" in response.data

    with app.app_context():
        final_plan_count = WorkoutPlan.query.filter_by(user_id=test_user).count()
        assert final_plan_count >= initial_plan_count  # Could be the same if replacing

        tuesday_workout_plan = WorkoutPlan.query.filter_by(user_id=test_user, day="Tuesday").first()
        assert tuesday_workout_plan is not None
        assert tuesday_workout_plan.workout.name == "Sit Ups"
        assert tuesday_workout_plan.workout.difficulties == "Hard"

def test_complete_workout(logged_in_client, test_user, existing_workout_plan):
    """Tests that a user can mark a workout as complete and it's removed from the plan."""
    with app.app_context():
        initial_xp = User.query.get(test_user).xp
        workout_plan = WorkoutPlan.query.filter_by(user_id=test_user, day="Monday").first()
        assert workout_plan is not None
        workout_id = workout_plan.workout_id
        initial_plan_count = WorkoutPlan.query.filter_by(user_id=test_user).count()

    response = logged_in_client.get(url_for('workouts.complete_workout', day="Monday",
                                            workout_id=workout_id), follow_redirects=True)
    assert response.status_code == 200
    assert b"Your Workout Plan" in response.data
    assert b"No Workout" in response.data  # Monday should now show no workout

    with app.app_context():
        final_plan_count = WorkoutPlan.query.filter_by(user_id=test_user).count()
        assert final_plan_count == initial_plan_count - 1
        updated_user = User.query.get(test_user)
        assert updated_user.xp == initial_xp + 50

def test_delete_workout(logged_in_client, test_user, existing_workout_plan):
    """Tests that a user can delete a workout from their plan."""
    with app.app_context():
        workout_plan = WorkoutPlan.query.filter_by(user_id=test_user, day="Monday").first()
        assert workout_plan is not None
        workout_id = workout_plan.workout_id
        initial_plan_count = WorkoutPlan.query.filter_by(user_id=test_user).count()

    response = logged_in_client.get(url_for('workouts.delete_workout', day="Monday",
                                            workout_id=workout_id), follow_redirects=True)
    assert response.status_code == 200
    assert b"Your Workout Plan" in response.data
    assert b"No Workout" in response.data  # Monday should now show no workout

    with app.app_context():
        final_plan_count = WorkoutPlan.query.filter_by(user_id=test_user).count()
        assert final_plan_count == initial_plan_count - 1

def test_workouts_populated_if_empty(logged_in_client, test_user):
    """Tests that initial workouts are added if the database is empty."""
    with app.app_context():
        Workout.query.delete()
        db.session.commit()
        assert Workout.query.count() == 0

    response = logged_in_client.get(url_for('workouts.workouts'))
    assert response.status_code == 200

    with app.app_context():
        assert Workout.query.count() > 0
        assert Workout.query.filter_by(name="Sit Ups").count() == 3
        assert Workout.query.filter_by(name="Plank").count() == 3
        assert Workout.query.filter_by(name="Bench Press").count() == 3
