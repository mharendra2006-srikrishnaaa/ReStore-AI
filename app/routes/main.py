from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')


@main_bp.route('/assess')
@login_required
def assess():
    return render_template('assess.html')


@main_bp.route('/inventory')
@login_required
def inventory():
    return render_template('inventory.html')


@main_bp.route('/returns')
@login_required
def returns():
    return render_template('returns.html')


@main_bp.route('/sustainability')
@login_required
def sustainability():
    return render_template('sustainability.html')


@main_bp.route('/admin')
@login_required
def admin():
    return render_template('admin.html')


@main_bp.route('/support')
@login_required
def support():
    return render_template('support.html')


@main_bp.route('/docs')
@login_required
def docs():
    return render_template('docs.html')


@main_bp.route('/product/<int:product_id>')
@login_required
def product_detail(product_id):
    return render_template('product_detail.html', product_id=product_id)


# ---------------------------------------------------------------------------
# Marketplace pages
# ---------------------------------------------------------------------------

@main_bp.route('/marketplace')
@login_required
def marketplace():
    return render_template('marketplace.html')


@main_bp.route('/marketplace/<int:listing_id>')
@login_required
def marketplace_detail(listing_id):
    return render_template('marketplace_detail.html', listing_id=listing_id)


@main_bp.route('/marketplace/create')
@login_required
def marketplace_create():
    return render_template('marketplace_create.html')


@main_bp.route('/messages')
@login_required
def messages():
    return render_template('messages.html')


@main_bp.route('/exchanges')
@login_required
def exchanges():
    return render_template('exchanges.html')


@main_bp.route('/my-listings')
@login_required
def my_listings():
    return render_template('my_listings.html')
