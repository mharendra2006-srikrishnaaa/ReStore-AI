from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import (
    Product, GreenCredits, MarketplaceListing, Transaction,
    CreditLedger, Conversation, Message, BrowsingHistory, ExchangeProposal, User
)
from app.ai_engine import assess_product, map_quality_grade, predict_return_risk
from datetime import datetime, timedelta
from sqlalchemy import func, or_, and_
import os
import uuid
import json

api_bp = Blueprint('api', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Credit amounts
CREDITS_LIST = 10
CREDITS_BUY = 5
CREDITS_SELL = 15
CREDITS_EXCHANGE = 20


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_or_create_credits():
    """Fetch singleton GreenCredits row or create it."""
    credits = GreenCredits.query.first()
    if not credits:
        credits = GreenCredits()
        db.session.add(credits)
        db.session.commit()
    return credits


def award_credits(user_id, amount, action, description='', reference_id=None):
    """Award green credits to a user and log in ledger."""
    user = User.query.get(user_id)
    if user:
        user.green_credits += amount
        entry = CreditLedger(
            user_id=user_id,
            amount=amount,
            action=action,
            description=description,
            reference_id=reference_id,
        )
        db.session.add(entry)
    # Also update global ledger
    credits = get_or_create_credits()
    credits.total_credits += amount


# ---------------------------------------------------------------------------
# Product endpoints (existing)
# ---------------------------------------------------------------------------

@api_bp.route('/products', methods=['GET'])
def get_products():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    category = request.args.get('category', '')
    status = request.args.get('status', '')
    search = request.args.get('search', '')

    query = Product.query

    if category:
        query = query.filter(Product.category == category)
    if status:
        query = query.filter(Product.status == status)
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))

    query = query.order_by(Product.created_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'products': [p.to_dict() for p in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page,
    })


@api_bp.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())


@api_bp.route('/products', methods=['POST'])
@login_required
def create_product():
    name = request.form.get('name', '').strip()
    category = request.form.get('category', 'Other').strip()
    brand = request.form.get('brand', '').strip()
    original_price = request.form.get('original_price', '0')
    return_reason = request.form.get('return_reason', '').strip()
    description = request.form.get('description', '').strip()

    if not name:
        return jsonify({'error': 'Product name is required'}), 400

    try:
        original_price = float(original_price)
    except ValueError:
        return jsonify({'error': 'Invalid price value'}), 400

    # Handle image upload
    image_path = None
    save_path = ''
    has_image = False
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"{uuid.uuid4().hex}.{ext}"
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)
            image_path = f"uploads/{filename}"
            has_image = True

    # Run AI assessment
    assessment = assess_product(
        name=name,
        category=category,
        original_price=original_price,
        return_reason=return_reason,
        description=description,
        has_image=has_image,
        image_path=save_path if has_image else '',
    )

    product = Product(
        user_id=current_user.id,
        name=name,
        category=category,
        brand=brand,
        original_price=original_price,
        return_reason=return_reason,
        description=description,
        image_path=image_path,
        status='assessed',
        **assessment,
    )
    db.session.add(product)

    # Update global green credits ledger
    credits = get_or_create_credits()
    credits.total_credits += assessment['green_credits']
    credits.total_co2_saved += assessment['co2_saved_kg']
    credits.total_water_saved += assessment['water_saved_liters']
    rec = assessment['recommendation'].lower() if assessment['recommendation'] else ''
    if 'resell' in rec or 'sell' in rec:
        credits.products_resold += 1
    elif 'refurbish' in rec or 'repair' in rec:
        credits.products_refurbished += 1
    elif 'donate' in rec:
        credits.products_donated += 1
    else:
        credits.products_recycled += 1

    db.session.commit()
    return jsonify(product.to_dict()), 201


@api_bp.route('/products/<int:product_id>', methods=['DELETE'])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    if product.image_path:
        full_path = os.path.join(current_app.static_folder, product.image_path)
        if os.path.exists(full_path):
            os.remove(full_path)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted'}), 200


# ---------------------------------------------------------------------------
# Marketplace Listing endpoints
# ---------------------------------------------------------------------------

@api_bp.route('/marketplace', methods=['GET'])
def get_marketplace_listings():
    """Paginated grid with filters: category, grade, price range, search."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    category = request.args.get('category', '')
    grade = request.args.get('grade', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    search = request.args.get('search', '')
    exchangeable_only = request.args.get('exchangeable', '') == 'true'

    query = MarketplaceListing.query.filter_by(status='active')

    if category:
        query = query.filter(MarketplaceListing.category == category)
    if grade:
        query = query.filter(MarketplaceListing.quality_grade == grade)
    if min_price is not None:
        query = query.filter(MarketplaceListing.price >= min_price)
    if max_price is not None:
        query = query.filter(MarketplaceListing.price <= max_price)
    if search:
        query = query.filter(
            or_(
                MarketplaceListing.title.ilike(f'%{search}%'),
                MarketplaceListing.description.ilike(f'%{search}%')
            )
        )
    if exchangeable_only:
        query = query.filter(MarketplaceListing.is_exchangeable == True)

    query = query.order_by(MarketplaceListing.created_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'listings': [l.to_dict() for l in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page,
    })


@api_bp.route('/marketplace/<int:listing_id>', methods=['GET'])
def get_marketplace_listing(listing_id):
    """Detail view — also records browsing history."""
    listing = MarketplaceListing.query.get_or_404(listing_id)
    listing.views += 1

    # Record browsing history if logged in
    if current_user.is_authenticated:
        history = BrowsingHistory(user_id=current_user.id, listing_id=listing_id)
        db.session.add(history)

    db.session.commit()
    return jsonify(listing.to_dict())


@api_bp.route('/marketplace', methods=['POST'])
@login_required
def create_marketplace_listing():
    """
    Create a marketplace listing. AI auto-grades via Roboflow.
    Seller earns 10 credits for listing.
    """
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON body required'}), 400

    product_id = data.get('product_id')
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    price = data.get('price')
    category = data.get('category', '').strip()
    is_exchangeable = data.get('is_exchangeable', False)

    if not title or not price or not product_id:
        return jsonify({'error': 'title, price, and product_id are required'}), 400

    try:
        price = float(price)
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid price'}), 400

    product = Product.query.get(product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    if product.user_id != current_user.id:
        return jsonify({'error': 'You can only list your own products'}), 403

    # Check not already listed
    existing = MarketplaceListing.query.filter_by(product_id=product_id, status='active').first()
    if existing:
        return jsonify({'error': 'Product already has an active listing'}), 400

    # Quality grade from AI assessment
    quality_grade = product.quality_grade or map_quality_grade(product.condition_score or 0)

    listing = MarketplaceListing(
        seller_id=current_user.id,
        product_id=product_id,
        title=title,
        description=description,
        price=price,
        category=category or product.category,
        quality_grade=quality_grade,
        is_exchangeable=is_exchangeable,
    )
    db.session.add(listing)

    # Award 10 credits for listing
    award_credits(current_user.id, CREDITS_LIST, 'list',
                  f'Listed "{title}" on marketplace')

    db.session.commit()

    return jsonify(listing.to_dict()), 201


@api_bp.route('/marketplace/<int:listing_id>', methods=['PUT'])
@login_required
def update_marketplace_listing(listing_id):
    """Update listing details."""
    listing = MarketplaceListing.query.get_or_404(listing_id)
    if listing.seller_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    if data.get('title'):
        listing.title = data['title'].strip()
    if data.get('description') is not None:
        listing.description = data['description'].strip()
    if data.get('price'):
        listing.price = float(data['price'])
    if data.get('is_exchangeable') is not None:
        listing.is_exchangeable = bool(data['is_exchangeable'])
    if data.get('status') in ('active', 'cancelled'):
        listing.status = data['status']

    db.session.commit()
    return jsonify(listing.to_dict())


# ---------------------------------------------------------------------------
# Purchase Flow
# ---------------------------------------------------------------------------

@api_bp.route('/marketplace/<int:listing_id>/buy', methods=['POST'])
@login_required
def buy_listing(listing_id):
    """Buy Now — creates transaction, marks listing as sold."""
    listing = MarketplaceListing.query.get_or_404(listing_id)

    if listing.status != 'active':
        return jsonify({'error': 'Listing is no longer available'}), 400
    if listing.seller_id == current_user.id:
        return jsonify({'error': 'Cannot buy your own listing'}), 400

    # Create transaction
    transaction = Transaction(
        listing_id=listing.id,
        buyer_id=current_user.id,
        seller_id=listing.seller_id,
        amount=listing.price,
        status='pending',
    )
    db.session.add(transaction)

    # Mark listing as sold
    listing.status = 'sold'

    # Award buyer credits
    award_credits(current_user.id, CREDITS_BUY, 'buy',
                  f'Purchased "{listing.title}"', transaction.id)
    transaction.buyer_credits_awarded = CREDITS_BUY

    db.session.commit()
    return jsonify(transaction.to_dict()), 201


@api_bp.route('/transactions/<int:transaction_id>/confirm', methods=['POST'])
@login_required
def confirm_handover(transaction_id):
    """Seller confirms handover — awards 15 credits to seller."""
    transaction = Transaction.query.get_or_404(transaction_id)

    if transaction.seller_id != current_user.id:
        return jsonify({'error': 'Only seller can confirm handover'}), 403
    if transaction.status != 'pending':
        return jsonify({'error': 'Transaction already processed'}), 400

    transaction.status = 'completed'
    transaction.confirmed_at = datetime.utcnow()

    # Award seller credits
    award_credits(transaction.seller_id, CREDITS_SELL, 'sell',
                  f'Sold listing #{transaction.listing_id}', transaction.id)
    transaction.seller_credits_awarded = CREDITS_SELL

    db.session.commit()
    return jsonify(transaction.to_dict())


@api_bp.route('/transactions', methods=['GET'])
@login_required
def get_transactions():
    """Get user's transactions (as buyer or seller)."""
    page = request.args.get('page', 1, type=int)
    role = request.args.get('role', 'all')  # buyer/seller/all

    query = Transaction.query
    if role == 'buyer':
        query = query.filter_by(buyer_id=current_user.id)
    elif role == 'seller':
        query = query.filter_by(seller_id=current_user.id)
    else:
        query = query.filter(
            or_(Transaction.buyer_id == current_user.id,
                Transaction.seller_id == current_user.id)
        )

    query = query.order_by(Transaction.created_at.desc())
    paginated = query.paginate(page=page, per_page=10, error_out=False)

    return jsonify({
        'transactions': [t.to_dict() for t in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
    })


# ---------------------------------------------------------------------------
# Green Credits System
# ---------------------------------------------------------------------------

@api_bp.route('/credits', methods=['GET'])
@login_required
def get_credits():
    """Get current user's credit balance and global stats."""
    global_credits = get_or_create_credits()
    user_credits = current_user.green_credits

    # Environmental metrics
    user_products = Product.query.filter_by(user_id=current_user.id).all()
    user_co2 = sum(p.co2_saved_kg for p in user_products)
    user_water = sum(p.water_saved_liters for p in user_products)

    return jsonify({
        'total_credits': user_credits,
        'total_co2_saved': round(user_co2, 2),
        'total_water_saved': round(user_water, 2),
        'global': global_credits.to_dict(),
    })


@api_bp.route('/credits/ledger', methods=['GET'])
@login_required
def get_credit_ledger():
    """Get user's credit transaction history."""
    page = request.args.get('page', 1, type=int)
    entries = CreditLedger.query.filter_by(user_id=current_user.id) \
        .order_by(CreditLedger.created_at.desc()) \
        .paginate(page=page, per_page=20, error_out=False)

    return jsonify({
        'entries': [e.to_dict() for e in entries.items],
        'total': entries.total,
        'pages': entries.pages,
    })


# ---------------------------------------------------------------------------
# Peer-to-Peer Messaging
# ---------------------------------------------------------------------------

@api_bp.route('/messages/conversations', methods=['GET'])
@login_required
def get_conversations():
    """Unified inbox — all conversations for current user."""
    convos = Conversation.query.filter(
        or_(Conversation.user1_id == current_user.id,
            Conversation.user2_id == current_user.id)
    ).order_by(Conversation.updated_at.desc()).all()

    # Count total unread
    total_unread = Message.query.filter_by(
        recipient_id=current_user.id, is_read=False
    ).count()

    return jsonify({
        'conversations': [c.to_dict(current_user.id) for c in convos],
        'total_unread': total_unread,
    })


@api_bp.route('/messages/conversations/<int:convo_id>', methods=['GET'])
@login_required
def get_conversation_messages(convo_id):
    """Get messages in a conversation."""
    convo = Conversation.query.get_or_404(convo_id)
    if current_user.id not in (convo.user1_id, convo.user2_id):
        return jsonify({'error': 'Unauthorized'}), 403

    # Mark messages as read
    Message.query.filter_by(
        conversation_id=convo_id, recipient_id=current_user.id, is_read=False
    ).update({'is_read': True})
    db.session.commit()

    messages = convo.messages.all()
    return jsonify({
        'messages': [m.to_dict() for m in messages],
        'conversation': convo.to_dict(current_user.id),
    })


@api_bp.route('/messages/send', methods=['POST'])
@login_required
def send_message():
    """Send a message (create conversation if needed)."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON body required'}), 400

    recipient_id = data.get('recipient_id')
    content = data.get('content', '').strip()
    listing_id = data.get('listing_id')

    if not recipient_id or not content:
        return jsonify({'error': 'recipient_id and content are required'}), 400
    if len(content) > 2000:
        return jsonify({'error': 'Message too long (max 2000 characters)'}), 400
    if recipient_id == current_user.id:
        return jsonify({'error': 'Cannot message yourself'}), 400

    # Find or create conversation
    convo = Conversation.query.filter(
        or_(
            and_(Conversation.user1_id == current_user.id, Conversation.user2_id == recipient_id),
            and_(Conversation.user1_id == recipient_id, Conversation.user2_id == current_user.id)
        )
    )
    if listing_id:
        convo = convo.filter_by(listing_id=listing_id)
    convo = convo.first()

    if not convo:
        convo = Conversation(
            user1_id=current_user.id,
            user2_id=recipient_id,
            listing_id=listing_id,
        )
        db.session.add(convo)
        db.session.flush()

    msg = Message(
        conversation_id=convo.id,
        sender_id=current_user.id,
        recipient_id=recipient_id,
        content=content,
    )
    db.session.add(msg)
    convo.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(msg.to_dict()), 201


@api_bp.route('/messages/unread-count', methods=['GET'])
@login_required
def unread_count():
    """Get unread message count for current user."""
    count = Message.query.filter_by(
        recipient_id=current_user.id, is_read=False
    ).count()
    return jsonify({'unread': count})


# ---------------------------------------------------------------------------
# Personalized Recommendations
# ---------------------------------------------------------------------------

@api_bp.route('/recommendations', methods=['GET'])
@login_required
def get_recommendations():
    """
    Browsing-history-based, quality-prioritized recommendations.
    Returns 6 suggestions per page.
    """
    # Get user's browsing history categories
    history = BrowsingHistory.query.filter_by(user_id=current_user.id) \
        .order_by(BrowsingHistory.viewed_at.desc()).limit(50).all()

    # Extract preferred categories from history
    viewed_listing_ids = [h.listing_id for h in history]
    preferred_categories = []
    if viewed_listing_ids:
        cats = db.session.query(MarketplaceListing.category) \
            .filter(MarketplaceListing.id.in_(viewed_listing_ids)) \
            .all()
        preferred_categories = list(set(c[0] for c in cats if c[0]))

    # Build recommendation query
    query = MarketplaceListing.query.filter_by(status='active')

    # Exclude user's own listings
    query = query.filter(MarketplaceListing.seller_id != current_user.id)

    # Exclude already viewed (last 20)
    recent_views = viewed_listing_ids[:20]
    if recent_views:
        query = query.filter(~MarketplaceListing.id.in_(recent_views))

    # Prefer categories from browsing history
    if preferred_categories:
        # Order: matching categories first, then by quality grade
        query = query.order_by(
            MarketplaceListing.category.in_(preferred_categories).desc(),
            MarketplaceListing.quality_grade.asc(),  # A before B before C
            MarketplaceListing.created_at.desc()
        )
    else:
        # No history — quality-prioritized
        query = query.order_by(
            MarketplaceListing.quality_grade.asc(),
            MarketplaceListing.created_at.desc()
        )

    listings = query.limit(6).all()

    return jsonify({
        'recommendations': [l.to_dict() for l in listings],
        'based_on_categories': preferred_categories[:5],
    })


# ---------------------------------------------------------------------------
# Predictive Return Prevention
# ---------------------------------------------------------------------------

@api_bp.route('/return-risk/<int:listing_id>', methods=['GET'])
def get_return_risk(listing_id):
    """
    Get return risk assessment for a listing.
    Warning at >70 score.
    """
    listing = MarketplaceListing.query.get_or_404(listing_id)
    product = listing.product

    risk = predict_return_risk({
        'condition_score': product.condition_score or 0,
        'original_price': product.original_price or 0,
        'listing_price': listing.price,
        'category': listing.category or '',
        'description': listing.description or '',
        'has_image': bool(product.image_path),
    })

    risk['warning'] = risk['risk_score'] > 70

    return jsonify(risk)


# ---------------------------------------------------------------------------
# Product Exchange System
# ---------------------------------------------------------------------------

@api_bp.route('/exchanges', methods=['GET'])
@login_required
def get_exchanges():
    """Get user's exchange proposals (sent and received)."""
    sent = ExchangeProposal.query.filter_by(proposer_id=current_user.id) \
        .order_by(ExchangeProposal.created_at.desc()).all()

    # Received = proposals where I own the target listing
    my_listings = [l.id for l in current_user.listings.filter_by(status='active').all()]
    received = ExchangeProposal.query.filter(
        ExchangeProposal.target_listing_id.in_(my_listings),
        ExchangeProposal.status == 'pending'
    ).order_by(ExchangeProposal.created_at.desc()).all() if my_listings else []

    # Auto-expire old proposals
    expired = ExchangeProposal.query.filter(
        ExchangeProposal.status == 'pending',
        ExchangeProposal.expires_at < datetime.utcnow()
    ).all()
    for p in expired:
        p.status = 'expired'
    if expired:
        db.session.commit()

    return jsonify({
        'sent': [p.to_dict() for p in sent],
        'received': [p.to_dict() for p in received],
    })


@api_bp.route('/exchanges', methods=['POST'])
@login_required
def propose_exchange():
    """Propose an exchange between two listings."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON body required'}), 400

    target_listing_id = data.get('target_listing_id')
    offered_listing_id = data.get('offered_listing_id')
    message = data.get('message', '').strip()

    if not target_listing_id or not offered_listing_id:
        return jsonify({'error': 'target_listing_id and offered_listing_id required'}), 400

    target = MarketplaceListing.query.get(target_listing_id)
    offered = MarketplaceListing.query.get(offered_listing_id)

    if not target or target.status != 'active':
        return jsonify({'error': 'Target listing not available'}), 400
    if not target.is_exchangeable:
        return jsonify({'error': 'Target listing does not accept exchanges'}), 400
    if not offered or offered.status != 'active':
        return jsonify({'error': 'Offered listing not available'}), 400
    if offered.seller_id != current_user.id:
        return jsonify({'error': 'You can only offer your own listings'}), 403
    if target.seller_id == current_user.id:
        return jsonify({'error': 'Cannot exchange with yourself'}), 400

    # Check for duplicate pending proposal
    existing = ExchangeProposal.query.filter_by(
        proposer_id=current_user.id,
        target_listing_id=target_listing_id,
        offered_listing_id=offered_listing_id,
        status='pending'
    ).first()
    if existing:
        return jsonify({'error': 'You already have a pending proposal for this'}), 400

    proposal = ExchangeProposal(
        proposer_id=current_user.id,
        target_listing_id=target_listing_id,
        offered_listing_id=offered_listing_id,
        message=message[:500] if message else '',
    )
    db.session.add(proposal)
    db.session.commit()

    return jsonify(proposal.to_dict()), 201


@api_bp.route('/exchanges/<int:proposal_id>/accept', methods=['POST'])
@login_required
def accept_exchange(proposal_id):
    """Accept an exchange proposal. Both parties get 20 credits."""
    proposal = ExchangeProposal.query.get_or_404(proposal_id)

    # Verify current user owns the target listing
    target = proposal.target_listing
    if target.seller_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    if proposal.status != 'pending':
        return jsonify({'error': 'Proposal already resolved'}), 400
    if proposal.is_expired():
        proposal.status = 'expired'
        db.session.commit()
        return jsonify({'error': 'Proposal has expired'}), 400

    # Execute exchange
    proposal.status = 'accepted'
    proposal.resolved_at = datetime.utcnow()

    # Mark both listings as exchanged
    target.status = 'sold'
    proposal.offered_listing.status = 'sold'

    # Award credits to both parties
    award_credits(current_user.id, CREDITS_EXCHANGE, 'exchange',
                  f'Exchange accepted: "{target.title}"', proposal.id)
    award_credits(proposal.proposer_id, CREDITS_EXCHANGE, 'exchange',
                  f'Exchange completed: "{proposal.offered_listing.title}"', proposal.id)

    db.session.commit()
    return jsonify(proposal.to_dict())


@api_bp.route('/exchanges/<int:proposal_id>/reject', methods=['POST'])
@login_required
def reject_exchange(proposal_id):
    """Reject an exchange proposal."""
    proposal = ExchangeProposal.query.get_or_404(proposal_id)

    target = proposal.target_listing
    if target.seller_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    if proposal.status != 'pending':
        return jsonify({'error': 'Proposal already resolved'}), 400

    proposal.status = 'rejected'
    proposal.resolved_at = datetime.utcnow()
    db.session.commit()

    return jsonify(proposal.to_dict())


# ---------------------------------------------------------------------------
# My Listings
# ---------------------------------------------------------------------------

@api_bp.route('/my-listings', methods=['GET'])
@login_required
def get_my_listings():
    """Get current user's marketplace listings."""
    status = request.args.get('status', '')
    query = MarketplaceListing.query.filter_by(seller_id=current_user.id)
    if status:
        query = query.filter_by(status=status)
    listings = query.order_by(MarketplaceListing.created_at.desc()).all()
    return jsonify({'listings': [l.to_dict() for l in listings]})


# ---------------------------------------------------------------------------
# Dashboard / stats endpoints
# ---------------------------------------------------------------------------

@api_bp.route('/dashboard/stats', methods=['GET'])
@login_required
def dashboard_stats():
    total_products = Product.query.count()
    assessed = Product.query.filter_by(status='assessed').count()

    rec_counts = {}
    for rec in ['Resell', 'Refurbish', 'Repair', 'Donate', 'Recycle']:
        rec_counts[rec.lower()] = Product.query.filter_by(recommendation=rec).count()

    credits = get_or_create_credits()

    avg_condition = db.session.query(func.avg(Product.condition_score)).scalar() or 0
    avg_sustainability = db.session.query(func.avg(Product.sustainability_score)).scalar() or 0

    cat_query = db.session.query(
        Product.category, func.count(Product.id)
    ).group_by(Product.category).all()
    categories = {cat: cnt for cat, cnt in cat_query}

    recent = Product.query.order_by(Product.created_at.desc()).limit(5).all()

    # Marketplace stats
    active_listings = MarketplaceListing.query.filter_by(status='active').count()
    total_transactions = Transaction.query.count()

    return jsonify({
        'total_products': total_products,
        'assessed_products': assessed,
        'recommendations': rec_counts,
        'green_credits': credits.to_dict(),
        'user_credits': current_user.green_credits,
        'avg_condition_score': round(avg_condition, 1),
        'avg_sustainability': round(avg_sustainability, 1),
        'categories': categories,
        'recent_products': [p.to_dict() for p in recent],
        'active_listings': active_listings,
        'total_transactions': total_transactions,
    })


# ---------------------------------------------------------------------------
# Admin endpoints
# ---------------------------------------------------------------------------

@api_bp.route('/admin/users', methods=['GET'])
@login_required
def get_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify([u.to_dict() for u in users])
