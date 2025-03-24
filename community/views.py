import flask
import flask_login
from unicodedata import category

from community.forms import CommunityForm, CommunityCreatorForm
from sqlalchemy import desc
from flask_login import login_required, current_user, login_user
from flask import Blueprint, render_template, url_for

from config import Community, db, UserCommunity, User

community_bp = Blueprint('community', __name__, template_folder='templates')

@community_bp.route('/explore')
def explore():
    form_create = CommunityCreatorForm()
    communities = Community.query.all()

    test_user = User.query.filter_by(firstname='Test').first()
    # Create fake user
    if not test_user:
        test_user = User(
            email='testuser@example.com',
            firstname='Test',
            lastname='User',
            password='password123',
            phone='9951234567',
            height=175,
            weight=70,
            age=20,
            gender='Male'
        )
        db.session.add(test_user)
        db.session.commit()

    # Login fake user
    login_user(test_user)

    print(f"User ID: {current_user.get_id()}")

    return render_template('communities/explore.html', communities=communities, form_create=form_create)




@community_bp.route('/community/<int:community_id>')
def community(community_id):

    return render_template('communities/community.html')




@community_bp.route('/create_community', methods=['GET', 'POST'])
def create_community():
    form_create = CommunityCreatorForm()
    communities = Community.query.all()

    if form_create.validate_on_submit():

        new_community = Community.query.filter_by(name=form_create.name.data,
                                  difficulty=form_create.difficulty.data,
                                  category=form_create.category.data).first()

        if new_community:
            #Some error here
            return render_template('partials/community_list.html', communities=communities, form_create=form_create)



        new_community = Community(name=form_create.name.data, description=form_create.description.data,
                                  daily_challenge=form_create.daily_challenge.data,
                                  image_filename=form_create.image_filename.data,
                                  difficulty=form_create.difficulty.data,
                                  category=form_create.category.data)

        db.session.add(new_community)

        user_community = UserCommunity(userid = current_user.get_id(), communityid = new_community.id)

        db.session.add(user_community)
        db.session.commit()

        communities = Community.query.all()

        return render_template('partials/community_list.html', communities=communities, form_create=form_create)




    return render_template('partials/community_list.html', communities=communities, form_create=form_create)






#def posts():


#def update():


#def delete():