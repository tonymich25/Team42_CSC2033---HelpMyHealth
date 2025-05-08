"""
    views.py

    Provides view functions for routes related to communities.
    This module provides functionality for exploring, joining, creating and filtering
    communities as well as creating, updating and deleting posts.
"""

import base64
from hashlib import scrypt

from cryptography.fernet import Fernet
from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from community.forms import CommunityCreatorForm, CommunityFilterForm, PostsForm
from config import Community, Post, User, UserCommunity, db
from security.views import log_security_event


community_bp = Blueprint('community', __name__, template_folder='templates')


@community_bp.route('/explore')
@login_required
def explore():
    """
    This function is the route for the explore communities feature. The explore section is
    loaded with pre-made communities.

    :return: A render of the communities page displaying list of communities.
    """
    form_create = CommunityCreatorForm()
    form_filter = CommunityFilterForm()

    test_user = User.query.filter_by(firstname='Test').first()
    if not test_user:
        test_user = User(
            email='testuser@example.com',
            firstname='Test',
            lastname='User',
            password='password123',
            phone='9951234567',
            #height=175,
            #weight=70,
            #age=20,
            #gender='Male'
        )

        db.session.add(test_user)
        db.session.commit()

    if Community.query.count() == 0:
        db.session.add(Community(
            name="Body Improvement Club",
            description="Push your limits every day and improve your body strength "
                        "with daily gym challenges!",
            daily_challenge="Complete a 1 hour strength workout of your choice.",
            image_filename="gym.jpeg",
            difficulty="advanced",
            category="exercise",
            creatorid=test_user.id
        ))

        db.session.add(Community(
            name="Mindful Meditation",
            description="Did you know that meditating everyday is proven to reduce stress and "
                        "anxiety? Breathe and reflect with us daily, "
                        "and improve your mental health!",
            daily_challenge="10 minutes of mindful breathing in the morning and evening.",
            image_filename="meditate.jpg",
            difficulty="beginner",
            category="meditation",
            creatorid=test_user.id
        ))

        db.session.add(Community(
            name="Yoga Lovers",
            description="Want to try yoga but don't know where to start? Join our community "
                        "and get tips and advice from long-time yoga enthusiasts and experts!.",
            daily_challenge="15 minutes of yoga every morning after waking up!",
            image_filename="yoga.jpg",
            difficulty="beginner",
            category="yoga",
            creatorid=test_user.id
        ))

        db.session.add(Community(
            name="Fibre Fanatics",
            description="One of the most pressing dietary issues among the younger generation "
                        "today is the lack of fibre in diets. Our community provides helpful "
                        "advice on how to incorporate more fibre into your diet!",
            daily_challenge="Increase dietary fibre intake to 30 grams per day.",
            image_filename="diet.jpg",
            difficulty="intermediate",
            category="diet",
            creatorid=test_user.id
        ))

        db.session.add(Community(
            name="Sleep Well",
            description="This community provides support and guidance for those"
                        " who have trouble getting enough sleep.",
            daily_challenge="Get 8 hours of sleep every night.",
            image_filename="default_community_banner.png",
            difficulty="beginner",
            category="lifestyle",
            creatorid=test_user.id
        ))

        db.session.commit()

    # All the communities except those that are joined or created by the user
    communities = (Community.query.filter(Community.creatorid != current_user.get_id()).
                   filter(Community.id.notin_(db.session.query(UserCommunity.communityid).
                                              filter(UserCommunity.userid ==
                                              current_user.get_id()))).all())
    joined_communities = (Community.query.join(UserCommunity,
                          Community.id == UserCommunity.communityid).
                          filter(UserCommunity.userid == current_user.get_id()).
                          filter(Community.creatorid != current_user.get_id()).all())
    user_created_communities = Community.query.filter_by(creatorid=current_user.get_id()).all()

    #test_user = User.query.filter_by(firstname='Test').first()
    # Create fake user
    #if not test_user:
     #   test_user = User(
      #      email='testuser@example.com',
       #     firstname='Test',
        #    lastname='User',
         #   password='password123',
          #  phone='9951234567',
           # height=175,
           # weight=70,
            #age=20,
            #gender='Male'
        #)
        #db.session.add(test_user)
        #db.session.commit()

    # Login fake user
   # login_user(test_user)

    print(f"User ID: {current_user.get_id()}")

    return render_template('communities/explore.html', communities=communities,
                           joined_communities=joined_communities,
                           user_created_communities=user_created_communities,
                           form_create=form_create, form_filter=form_filter)


@community_bp.route('/create_community', methods=['GET', 'POST'])
@login_required
def create_community():
    """
    This function is the route for creating a new community.
    The new community is added to the database.

    :return: A render of the list of communities created by the current user.
    """
    form_create = CommunityCreatorForm()
    form_filter = CommunityFilterForm()
    communities  = Community.query.filter_by(creatorid=current_user.get_id()).all()

    if form_create.validate_on_submit():

        new_community = Community.query.filter_by(name=form_create.name.data,
                                  difficulty=form_create.difficulty.data,
                                  category=form_create.category.data).first()

        if new_community:
            #Some error message for the user here
            return render_template('partials/community_created_list.html',
                                   communities=communities,
                                   form_create=form_create,
                                   form_filter=form_filter)



        new_community = Community(name=form_create.name.data,
                                  description=form_create.description.data,
                                  daily_challenge=form_create.daily_challenge.data,
                                  image_filename=form_create.image_filename.data,
                                  difficulty=form_create.difficulty.data,
                                  category=form_create.category.data,
                                  creatorid=current_user.get_id())



        db.session.add(new_community)
        db.session.commit()

        log_security_event(current_user, "COMMUNITY",
                           "Successfully created community with ID: "
                           + str(new_community.id), "INFO")

        user_community = UserCommunity(userid = current_user.get_id(),
                                       communityid = new_community.id)

        db.session.add(user_community)
        db.session.commit()

        communities  = Community.query.filter_by(creatorid=current_user.get_id()).all()

        return render_template('partials/community_created_list.html',
                               communities=communities,
                               form_create=form_create,
                               form_filter=form_filter)

    return render_template('partials/community_created_list.html',
                           communities=communities,
                           form_create=form_create,
                           form_filter=form_filter)


@community_bp.route('/update-community/<int:community_id>', methods=['GET', 'POST'])
@login_required
def update_community(community_id):
    """
    This function is the route for updating a community.
    Creators of a community can update the community's information.

    :return: A render of the update community form.
             A render of the community page upon successful update.
    """

    # Retrieving the community to be updated
    community = Community.query.filter_by(id=community_id, creatorid=current_user.get_id()).first()

    if not community:
        return "ERROR: COMMUNITY NOT FOUND"

    form_update = CommunityCreatorForm()

    # Pre-filling the form with current information
    if request.method == 'GET':
        form_update.name.data = community.name
        form_update.description.data = community.description
        form_update.image_filename.data = community.image_filename
        form_update.category.data = community.category
        form_update.difficulty.data = community.difficulty
        form_update.daily_challenge.data = community.daily_challenge

    # Updating the community information
    elif request.method == 'POST':
        if form_update.validate_on_submit():
            community.name = form_update.name.data
            community.description = form_update.description.data
            community.image_filename = form_update.image_filename.data
            community.category = form_update.category.data
            community.difficulty = form_update.difficulty.data
            community.daily_challenge = form_update.daily_challenge.data

            db.session.commit()

            log_security_event(current_user, "COMMUNITY",
                               "Successfully updated community with ID: "
                               + str(community.id), "INFO")

            return redirect(url_for('community.community', community_id=community_id))

        else:
            return "ERROR: FIELDS NOT FILLED OUT PROPERLY"

    return render_template('communities/update_community.html',
                           form_update=form_update, community=community)


@community_bp.route('/delete-community/<int:community_id>', methods=['POST', 'GET'])
@login_required
def delete_community(community_id):
    """
    This function is the route for deleting a community.
    Creators of a community can delete a community.

    :return: A render of the explore communities page upon successful deletion.
    """
    community = Community.query.filter_by(id=community_id, creatorid=current_user.get_id()).first()

    if not community:
        return "ERROR: COMMUNITY NOT FOUND"

    Post.query.filter_by(communityid=community_id).delete()
    UserCommunity.query.filter_by(communityid=community_id).delete()

    db.session.delete(community)
    db.session.commit()

    log_security_event(current_user, "COMMUNITY",
                       "Successfully deleted community with ID: "
                       + str(community.id), "INFO")

    return redirect(url_for('community.explore'))


@community_bp.route('/filter', methods=['GET', 'POST'])
@login_required
def filter_communities():
    """
    This function is the route for filtering existing communities.
    Users can filter communities by category or difficulty.

    :return: A render of the filtered list of communities
             upon successful submission of filtering form.
             A render of the list of all communities otherwise.
    """
    form_filter = CommunityFilterForm()
    form_create = CommunityCreatorForm()

    communities = Community.query.filter(Community.creatorid !=
                                         current_user.get_id()).filter(Community.id.notin_
                                         (db.session.query(UserCommunity.communityid).
                                          filter(UserCommunity.userid == current_user.get_id())))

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
        return render_template('partials/community_list.html',
                               communities=communities,
                               form_create=form_create,
                               form_filter=form_filter,
                               category=category,
                               difficulty=difficulty)


    communities = communities.all()
                                                                                                                                                        # Used for displaying the current filters
    return render_template('partials/community_list.html',
                           form_create=form_create,
                           form_filter=form_filter,
                           communities=communities,
                           category="Failed",
                           difficulty="Failed")


@community_bp.route('/community/<int:community_id>', methods=['POST', 'GET'])
@login_required
def community(community_id):
    """
    This function is the route for an individual community. Each community contains a message board.

    :param community_id:
    :return: A render of the individual community page.
    """
    # Declaring a method to decrypt a post's title to pass to the HTML
    def decrypt_title(post):
        key = scrypt(password=str(post.user.password).encode(), salt=str(post.user.salt).encode(),
                     n=2048, r=8, p=1,
                     dklen=32)
        encoded_key = base64.b64encode(key)
        cipher = Fernet(encoded_key)
        return (cipher.decrypt(post.title)).decode()

    # Declaring a method to decrypt a post's body to pass to the HTML
    def decrypt_body(post):
        key = scrypt(password=str(post.user.password).encode(), salt=str(post.user.salt).encode(),
                     n=2048, r=8, p=1,
                     dklen=32)
        encoded_key = base64.b64encode(key)
        cipher = Fernet(encoded_key)
        return (cipher.decrypt(post.body)).decode()

    # Retrieving the community from the database
    community = Community.query.filter_by(id=community_id).first()

    # Retrieving all posts from the database
    posts = Post.query.filter_by(communityid=community_id).all()

    # Retrieve number of users in the community
    member_count = UserCommunity.query.filter_by(communityid=community_id).count()

    # Retrieve form for updating community
    form_update = CommunityCreatorForm()

    # Rendering the community template and passing the required variables
    return render_template(
        'communities/community.html',
        community_id=community_id,
        community=community,
        in_community=in_community,
        is_community_creator=is_community_creator,
        user=current_user,
        posts=posts,
        decrypt_title=decrypt_title,
        decrypt_body=decrypt_body,
        member_count=member_count,
        form_update=form_update
    )


@community_bp.route('/community/join', methods=['POST', 'GET'])
@login_required
def join_community():
    """
    This function is the route for joining or leaving a community. If the user is
    a member of the community, they can be removed unless they are the creator.

    returns A render of the community join page.
            An error message if the user is the creator.
            An error message if the community does not exist.
    """

    community_id = request.form.get('community_id')
    print(f"Received community ID: {community_id}")

    # Validating community_id
    if community_id is None or not community_id.isdigit():
        return "ERROR: INVALID COMMUNITY ID"

    community_id = int(community_id)

    # Fetching the community from the database
    community = Community.query.filter_by(id=community_id).first()
    if not community:
        return "ERROR: COMMUNITY DOES NOT EXIST"

    # If they are already joined then remove them
    if community.user_is_joined(current_user.get_id(), community_id):
        print(community.creatorid)
        print(current_user.get_id())

        if current_user.get_id() == community.creatorid:
            print("cannot unjoin")
            return "Cannot un-join a community that you created"
        print("Un-joining a community")

        UserCommunity.query.filter_by(userid=current_user.get_id(),
                                      communityid=community.id).delete()
        db.session.commit()

        return render_template('partials/community_join.html',
                               community=community,
                               community_id=community_id)


    log_security_event(current_user, "COMMUNITY", "User joined community with ID: "
                       + str(community_id), "INFO")

    user_community = UserCommunity(userid=current_user.get_id(), communityid=community.id)
    db.session.add(user_community)
    db.session.commit()

    return render_template('partials/community_join.html',
                           community=community,
                           community_id=community_id)


def in_community(community_id):
    """
    This function retrieves the required record from the linking table

    :param community_id:
    :return: True if the user is in the community.
             False otherwise.
    """
    user_community = UserCommunity.query.filter_by(userid=current_user.get_id(),
                                                  communityid=community_id).first()
    if user_community:
        return True
    return False

def is_community_creator(community_id):
    """
    This function checks if the current user is the creator of the given community.

    :param community_id:
    :return: True if the user is the community creator.
             False otherwise.
    """
    community = Community.query.filter_by(id=community_id, creatorid=current_user.get_id()).first()

    return community is not None

#def posts():

@community_bp.route('/create-post/<int:community_id>', methods=['POST', 'GET'])
@login_required
def create_post(community_id):
    """
    This function is the route for creating a post in the message board of a community.

    :param community_id:
    :return: A redirect to the community page upon successful post creation.
             A render of the post template with state displayed otherwise.
    """
    # Creating the posts form and validating it
    post_form = PostsForm()
    if post_form.validate_on_submit():

        # Declaring values used for encrypting the body and title of the posts
        key = scrypt(password=str(current_user.password).encode(),
                     salt=str(current_user.salt).encode(), n=2048, r=8,
                     p=1, dklen=32)
        # Declaring the key and cipher for encrypting the post
        encoded_key = base64.b64encode(key)
        cipher = Fernet(encoded_key)

        # Encrypting the title
        title = post_form.title.data.encode()
        encrypted_title = cipher.encrypt(title)
        # The encrypted title needs to be decoded so it can be stored
        encrypted_title_decoded = encrypted_title.decode()

        # Encrypting the body
        body = post_form.body.data.encode()
        encrypted_body = cipher.encrypt(body)
        # The encrypted body needs to be decoded so it can be stored
        encrypted_body_decoded = encrypted_body.decode()


        # Creating the new post with the given details and adding it to the database
        new_post = Post(userid=current_user.id,
                        communityid=community_id,
                        title=encrypted_title_decoded,
                        body=encrypted_body_decoded)
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for('community.community', community_id=community_id))

    # Rendering the posts html with state 1 to show a post is being added
    return render_template('communities/posts.html',
                           post_form=post_form, state = 1)


@community_bp.route('/update-post/<int:post_id>', methods=['POST', 'GET'])
@login_required
def update_post(post_id):
    """
    This function is the route for updating a post in the message board of a community.

    :param post_id:
    :return: A redirect to the community page upon successful post update.
             A render of the post template with state displayed otherwise.
    """
    # Retrieving the post to be updated
    post = Post.query.filter_by(userid=current_user.get_id(), id=post_id).first()
    # Creating the posts form and validating it
    post_form = PostsForm()
    if post_form.validate_on_submit():

        # Declaring values used for encrypting the body and title of the posts
        key = scrypt(password=str(current_user.password).encode(),
                     salt=str(current_user.salt).encode(), n=2048, r=8,
                     p=1, dklen=32)

        # Declaring the key and cipher for encrypting the post
        encoded_key = base64.b64encode(key)
        cipher = Fernet(encoded_key)

        # Encrypting the title
        title = post_form.title.data.encode()
        encrypted_title = cipher.encrypt(title)
        # Encrypting the body
        body = post_form.body.data.encode()
        encrypted_body = cipher.encrypt(body)

        # Updating the post's title and body
        post.title = encrypted_title.decode()
        post.body = encrypted_body.decode()

        db.session.commit()
        # Redirecting back to the community page to show the updated post
        return redirect(url_for('community.community', community_id=post.communityid))

    # Rendering the posts html with state 2 to show a post is being updated
    return render_template('communities/posts.html', post_form=post_form, state=2)


@community_bp.route('/delete-post/<int:post_id>', methods=['POST', 'GET'])
@login_required
def delete_post(post_id):
    """
    This function is the route for deleting a post in the message board of a community.

    :param post_id:
    :return: A redirect to the community page upon successful post deletion.
             A render of the post template with state displayed otherwise.
    """
    # Storing the post's communityid and then deleting the post
    community_id = Post.query.filter_by(userid=current_user.get_id(),
                                        id=post_id).first().communityid
    Post.query.filter_by(userid=current_user.get_id(), id=post_id).delete()
    db.session.commit()
    # Redirecting to the community page so that it can be updated
    return redirect(url_for('community.community', community_id=community_id))

