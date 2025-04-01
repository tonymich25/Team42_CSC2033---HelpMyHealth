import flask
import flask_login
from community.forms import CommunityForm
from sqlalchemy import desc
from flask_login import login_required
from flask import Blueprint, render_template

community_bp = Blueprint('community', __name__, template_folder='templates')


@community_bp.route('/explore')
@login_required
def explore():
    return render_template('communities/explore.html')

#def create():


#def posts():


#def update():


#def delete():