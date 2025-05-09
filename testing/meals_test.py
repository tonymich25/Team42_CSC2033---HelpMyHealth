"""
    meals_test.py

    Provides tests for the meal page.
"""

# pylint: disable=unused-argument

from datetime import date
import pytest
from app import app as flask_app
from config import User, Meal, WaterLog, db

@pytest.fixture
def app():
    flask_app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    })

    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def login_mock_user(app, client):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        db.session.add(user)
        db.session.commit()
        return user

def test_log_meal(app, client):
    user = login_mock_user(app, client)

    with app.app_context():
        # Create a Meal instance with required 'ingredients'
        test_meal = Meal(name='Test Meal', calories=400, ingredients='Test ingredients')
        db.session.add(test_meal)
        db.session.commit()

        # Create a MealLog using the created meal
        db.session.add(MealLog(userid=user.id, meal_id=test_meal.id, calories=400, date=date.today()))
        db.session.commit()

    # Fetch the meals page and verify the meal appears
    response = client.get('/meals')
    assert response.status_code == 200
    assert b'Test Meal' in response.data


def test_add_water_log(app, client):
    user = login_mock_user(app, client)

    with app.app_context():
        water_log = WaterLog(userid=user.id, amount=500, date=date.today())
        db.session.add(water_log)
        db.session.commit()

        retrieved = WaterLog.query.filter_by(userid=user.id).first()
        assert retrieved is not None
        assert retrieved.amount == 500


def test_delete_meal(app, client):
    user = login_mock_user(app, client)

    with app.app_context():
        test_meal = Meal(name='Delete Me', calories=300)
        db.session.add(test_meal)
        db.session.commit()

        meal = MealLog(userid=user.id, meal_id=test_meal.id, calories=300, date=date.today())
        db.session.add(meal)
        db.session.commit()

        db.session.delete(meal)
        db.session.commit()

        retrieved = MealLog.query.filter_by(userid=user.id, meal_id=test_meal.id).first()
        assert retrieved is None
