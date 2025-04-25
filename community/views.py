import flask
import flask_login
from unicodedata import category

from sqlalchemy.engine import TupleResult

from community.forms import CommunityForm, CommunityCreatorForm, CommunityFilterForm
from sqlalchemy import desc
from flask_login import login_required, current_user, login_user
from flask import Blueprint, render_template, url_for, request

from config import Community, db, UserCommunity, User
from security.views import log_security_event

community_bp = Blueprint('community', __name__, template_folder='templates')


@community_bp.route('/explore')
@login_required
def explore():
    form_create = CommunityCreatorForm()
    form_filter = CommunityFilterForm()
    # All the communities except those that are joined or created by the user
    communities = Community.query.filter(Community.creatorid != current_user.get_id()).filter(Community.id.notin_(db.session.query(UserCommunity.communityid).filter(UserCommunity.userid == current_user.get_id()))).all()
    joined_communities = Community.query.join(UserCommunity, Community.id == UserCommunity.communityid).filter(UserCommunity.userid == current_user.get_id()).filter(Community.creatorid != current_user.get_id()).all()
    user_created_communities = Community.query.filter_by(creatorid=current_user.get_id()).all()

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

    return render_template('communities/explore.html', communities=communities, joined_communities=joined_communities, user_created_communities=user_created_communities, form_create=form_create, form_filter=form_filter)



@community_bp.route('/create_community', methods=['GET', 'POST'])
def create_community():
    form_create = CommunityCreatorForm()
    form_filter = CommunityFilterForm()
    communities  = Community.query.filter_by(creatorid=current_user.get_id()).all()

    if form_create.validate_on_submit():

        new_community = Community.query.filter_by(name=form_create.name.data,
                                  difficulty=form_create.difficulty.data,
                                  category=form_create.category.data).first()

        if new_community:
            #Some error message for the user here
            return render_template('partials/community_created_list.html', communities=communities, form_create=form_create, form_filter=form_filter)



        new_community = Community(name=form_create.name.data, description=form_create.description.data,
                                  daily_challenge=form_create.daily_challenge.data,
                                  image_filename=form_create.image_filename.data,
                                  difficulty=form_create.difficulty.data,
                                  category=form_create.category.data,
                                  creatorid=current_user.get_id())



        db.session.add(new_community)
        db.session.commit()

        log_security_event(current_user, "COMMUNITY", "Successfully created community with ID: " + str(new_community.id), "INFO")

        user_community = UserCommunity(userid = current_user.get_id(), communityid = new_community.id)

        db.session.add(user_community)
        db.session.commit()

        communities  = Community.query.filter_by(creatorid=current_user.get_id()).all()

        return render_template('partials/community_created_list.html', communities=communities, form_create=form_create, form_filter=form_filter)




    return render_template('partials/community_created_list.html', communities=communities, form_create=form_create, form_filter=form_filter)


@community_bp.route('/filter', methods=['GET', 'POST'])
def filter_communities():

    form_filter = CommunityFilterForm()
    form_create = CommunityCreatorForm()

    communities = Community.query.filter(Community.creatorid != current_user.get_id()).filter(Community.id.notin_(db.session.query(UserCommunity.communityid).filter(UserCommunity.userid == current_user.get_id())))

    # These are used just to display the current filters active
    category=form_filter.category.data
    difficulty = form_filter.difficulty.data

    if form_filter.validate_on_submit():

        if form_filter.category.data != "all":
            communities = communities.filter_by(category=form_filter.category.data)

        if form_filter.difficulty.data != "all":
            communities = communities.filter_by(difficulty=form_filter.difficulty.data)


        communities = communities.all()

                                                                                                                                                            # Used for displaying the current filters
        return render_template('partials/community_list.html', communities=communities, form_create=form_create, form_filter=form_filter, category=category, difficulty=difficulty)


    communities = communities.all()
                                                                                                                                                        # Used for displaying the current filters
    return render_template('partials/community_list.html', form_create=form_create, form_filter=form_filter, communities=communities, category="Failed", difficulty="Failed")



@community_bp.route('/community/<int:community_id>', methods=['POST', 'GET'])
def community(community_id):

    community = Community.query.filter_by(id=community_id).first()

    return render_template('communities/community.html', community_id=community_id, community=community, in_community=in_community)



@community_bp.route('/community/join', methods=['POST', 'GET'])
def join_community():

    community_id = request.form.get('community_id')

    print(f"Received community ID: {community_id}")
    community = Community.query.filter_by(id=community_id).first()

    if not community:
        return "ERROR COMMUNITY DOES NOT EXIST"

    # If they are already joined then remove them
    if community.user_is_joined(current_user.get_id(), community_id):
        print(community.creatorid)
        print(current_user.get_id())

        if current_user.get_id() == community.creatorid:
            print("cannot unjoin")
            return "Cannot un-join a community that you created"
        print("Un-joining a community")

        UserCommunity.query.filter_by(userid=current_user.get_id(), communityid=community.id).delete()
        db.session.commit()
        return render_template('partials/community_join.html', community=community, community_id=community_id)


    log_security_event(current_user, "COMMUNITY", "User joined community with ID: " + str(community_id), "INFO")

    user_community = UserCommunity(userid=current_user.get_id(), communityid=community.id)
    db.session.add(user_community)
    db.session.commit()

    return render_template('partials/community_join.html', community=community, community_id=community_id)

def in_community(community_id):
    userCommunity = UserCommunity.query.filter_by(userid=current_user.get_id(), communityid=community_id).first()
    if userCommunity:
        return True
    return False


#def posts():


#def update():


#def delete():