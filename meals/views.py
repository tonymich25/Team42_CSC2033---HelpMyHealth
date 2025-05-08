"""
    views.py

    Provides view functions for routes related to meals.
    This module provides functionality for viewing the meals page, adding, deleting and logging
    meals as well as setting water goals and adding water logs.
"""

from datetime import datetime, timedelta, date
from flask import Blueprint, render_template, request, redirect, jsonify
from flask_login import current_user, login_required
from sqlalchemy import asc

from config import db, Meal, WaterLog, MealPlan
from meals.forms import MealLogForm

# Declaring the meals page blueprint
meals_bp = Blueprint('meals', __name__, template_folder='meals')


@meals_bp.route('/meals', methods=['GET', 'POST'])
@login_required
def meals():
    """
    This function is the route for the meals page.
    Users can track their daily calorie and water intake.

    :return: A render of the meals page.
    """
    form = MealLogForm()

    # Calculating the dates of the week
    week_dates = [(datetime.today().date() -
                   timedelta(days=i)).strftime('%Y-%m-%d') for i in range(7)]
    # Retrieving the meal plans
    meal_plans  = MealPlan.query.filter_by(user_id=current_user.get_id()).order_by(asc('date')).all()

    # Working out the total calories
    total_calories = 0
    sum(
        plan.meal.calories for plan in meal_plans if plan.date.strftime('%Y-%m-%d') in week_dates)

    # Water tracking
    today = date.today()
    water = WaterLog.query.filter_by(userid=current_user.get_id(), date=today).first()
    water_amount = water.amount if water else 0

    return render_template('meals/meals.html', form=form, meal_plans=meal_plans,
                           week_dates=week_dates, total_calories=total_calories,
                           water_amount=water_amount, today=today, delete_meal=delete_meal)


@meals_bp.route('/delete-meal', methods=['POST'])
@login_required
def delete_meal():
    """
    This function is the route for deleting a meal.

    :return: A redirect to the updated meals page.
    """
    # Retrieving the JavaScript data
    data = request.get_json()
    meal_id = data['meal_id']

    # Deleting the meal
    meal_to_delete = Meal.query.filter_by(id=meal_id).first()
    if meal_to_delete:
        for plan in MealPlan.query.filter_by(meal_id=meal_to_delete.id).all():
            db.session.delete(plan)
        db.session.delete(meal_to_delete)
        db.session.commit()
    return jsonify(success=True)


@meals_bp.route('/add-meal', methods=['POST'])
@login_required
def add_meal():
    """
    This function is the route for adding a new meal.

    :return: A JSON response indicating whether the meal was successfully added.
    """
    # Retrieving the JavaScript data
    data = request.get_json()
    name = data['name']
    calories = int(data['calories'])
    meal_type = str(data['mealType'])
    # Adding the meal
    new_meal = Meal(name=name, calories=calories)
    db.session.add(new_meal)
    db.session.commit()
    new_plan = MealPlan(meal_id = new_meal.id, user_id = current_user.id,
                        meal_time = meal_type, meal_date = date.today())
    db.session.add(new_plan)
    db.session.commit()

    return jsonify(id=new_meal.id, success=True)


@meals_bp.route('/set-water-goal', methods=['POST'])
@login_required
def set_water_goal():
    """
    This function is the route for setting a daily water intake goal.

    :return: A JSON response indicating whether the goal was successfully set.
    """
    # Retrieving the JavaScript data
    data = request.get_json()
    goal = data.get('goal')
    # Setting the goal
    current_user.current_water = goal
    db.session.commit()
    return jsonify(success=True)


@meals_bp.route('/add-water-log', methods=['POST'])
@login_required
def add_water_log():
    """
    This function is the route for logging water intake.

    :return: A JSON response indicating whether the entry was successfully logged.
    """
    # Retrieving the JavaScript data
    data = request.get_json()
    water_today = data.get('water_level')
    # Updating or creating the water log
    db_water = WaterLog.query.filter_by(userid=current_user.get_id(), date=date.today()).first()
    if db_water:
        db_water.amount = water_today
    else:
        new_water = WaterLog(userid=current_user.id, amount=water_today, date=date.today())
        db.session.add(new_water)
    db.session.commit()
    return jsonify(success=True)