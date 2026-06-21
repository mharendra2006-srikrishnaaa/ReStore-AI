from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    company = db.Column(db.String(200), default='')
    role = db.Column(db.String(50), default='user')  # user/admin
    green_credits = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    listings = db.relationship('MarketplaceListing', backref='seller', lazy='dynamic',
                               foreign_keys='MarketplaceListing.seller_id')
    purchases = db.relationship('Transaction', backref='buyer', lazy='dynamic',
                                foreign_keys='Transaction.buyer_id')
    credit_ledger = db.relationship('CreditLedger', backref='user', lazy='dynamic')
    sent_messages = db.relationship('Message', backref='sender', lazy='dynamic',
                                    foreign_keys='Message.sender_id')
    received_messages = db.relationship('Message', backref='recipient', lazy='dynamic',
                                        foreign_keys='Message.recipient_id')
    browsing_history = db.relationship('BrowsingHistory', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'company': self.company,
            'role': self.role,
            'green_credits': self.green_credits,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    brand = db.Column(db.String(100))
    original_price = db.Column(db.Float, nullable=False)
    return_reason = db.Column(db.String(500))
    description = db.Column(db.Text)
    image_path = db.Column(db.String(500))

    # AI Assessment results
    condition_score = db.Column(db.Float, default=0.0)
    condition_label = db.Column(db.String(50))
    sustainability_score = db.Column(db.Float, default=0.0)
    recommendation = db.Column(db.String(50))
    confidence = db.Column(db.Float, default=0.0)
    ai_notes = db.Column(db.Text)

    # AI Disposition fields
    damage_type = db.Column(db.String(100))
    severity = db.Column(db.String(50))
    quality_grade = db.Column(db.String(10))  # A/B/C/D/F

    # Environmental impact
    co2_saved_kg = db.Column(db.Float, default=0.0)
    water_saved_liters = db.Column(db.Float, default=0.0)
    green_credits = db.Column(db.Integer, default=0)

    # Predictive return prevention
    return_risk_score = db.Column(db.Float, default=0.0)
    return_risk_level = db.Column(db.String(20))  # low/medium/high
    return_risk_factors = db.Column(db.Text)  # JSON

    # Metadata
    status = db.Column(db.String(50), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = db.relationship('User', backref='products', foreign_keys=[user_id])

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'category': self.category,
            'brand': self.brand,
            'original_price': self.original_price,
            'return_reason': self.return_reason,
            'description': self.description,
            'image_path': self.image_path,
            'condition_score': self.condition_score,
            'condition_label': self.condition_label,
            'sustainability_score': self.sustainability_score,
            'recommendation': self.recommendation,
            'confidence': self.confidence,
            'ai_notes': self.ai_notes,
            'damage_type': self.damage_type,
            'severity': self.severity,
            'quality_grade': self.quality_grade,
            'co2_saved_kg': self.co2_saved_kg,
            'water_saved_liters': self.water_saved_liters,
            'green_credits': self.green_credits,
            'return_risk_score': self.return_risk_score,
            'return_risk_level': self.return_risk_level,
            'return_risk_factors': json.loads(self.return_risk_factors) if self.return_risk_factors else [],
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


# ---------------------------------------------------------------------------
# Marketplace
# ---------------------------------------------------------------------------

class MarketplaceListing(db.Model):
    __tablename__ = 'marketplace_listings'

    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    quality_grade = db.Column(db.String(10))  # A/B/C/D/F from AI
    status = db.Column(db.String(50), default='active')  # active/sold/cancelled
    is_exchangeable = db.Column(db.Boolean, default=False)
    views = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    product = db.relationship('Product', backref='listing', uselist=False)
    transactions = db.relationship('Transaction', backref='listing', lazy='dynamic')

    def to_dict(self):
        product = self.product
        return {
            'id': self.id,
            'seller_id': self.seller_id,
            'seller_name': self.seller.name if self.seller else '',
            'product_id': self.product_id,
            'title': self.title,
            'description': self.description,
            'price': self.price,
            'category': self.category,
            'quality_grade': self.quality_grade,
            'status': self.status,
            'is_exchangeable': self.is_exchangeable,
            'views': self.views,
            'image_path': product.image_path if product else None,
            'condition_label': product.condition_label if product else None,
            'condition_score': product.condition_score if product else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


# ---------------------------------------------------------------------------
# Transactions
# ---------------------------------------------------------------------------

class Transaction(db.Model):
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    listing_id = db.Column(db.Integer, db.ForeignKey('marketplace_listings.id'), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='pending')  # pending/confirmed/completed/cancelled
    buyer_credits_awarded = db.Column(db.Integer, default=0)
    seller_credits_awarded = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    confirmed_at = db.Column(db.DateTime)

    seller_ref = db.relationship('User', foreign_keys=[seller_id], backref='sales')

    def to_dict(self):
        return {
            'id': self.id,
            'listing_id': self.listing_id,
            'buyer_id': self.buyer_id,
            'seller_id': self.seller_id,
            'amount': self.amount,
            'status': self.status,
            'buyer_credits_awarded': self.buyer_credits_awarded,
            'seller_credits_awarded': self.seller_credits_awarded,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'confirmed_at': self.confirmed_at.isoformat() if self.confirmed_at else None,
            'listing_title': self.listing.title if self.listing else '',
            'buyer_name': self.buyer.name if self.buyer else '',
            'seller_name': self.seller_ref.name if self.seller_ref else '',
        }


# ---------------------------------------------------------------------------
# Green Credits Ledger (per-user)
# ---------------------------------------------------------------------------

class CreditLedger(db.Model):
    __tablename__ = 'credit_ledger'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    action = db.Column(db.String(50), nullable=False)  # list/buy/sell/exchange/assess
    description = db.Column(db.String(300))
    reference_id = db.Column(db.Integer)  # listing/transaction id
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'amount': self.amount,
            'action': self.action,
            'description': self.description,
            'reference_id': self.reference_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


# ---------------------------------------------------------------------------
# Messaging
# ---------------------------------------------------------------------------

class Conversation(db.Model):
    __tablename__ = 'conversations'

    id = db.Column(db.Integer, primary_key=True)
    listing_id = db.Column(db.Integer, db.ForeignKey('marketplace_listings.id'), nullable=True)
    user1_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user2_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user1 = db.relationship('User', foreign_keys=[user1_id])
    user2 = db.relationship('User', foreign_keys=[user2_id])
    listing = db.relationship('MarketplaceListing', backref='conversations')
    messages = db.relationship('Message', backref='conversation', lazy='dynamic',
                               order_by='Message.created_at.asc()')

    def to_dict(self, current_user_id=None):
        other = self.user2 if self.user1_id == current_user_id else self.user1
        last_msg = self.messages.order_by(Message.created_at.desc()).first()
        unread = self.messages.filter(
            Message.recipient_id == current_user_id,
            Message.is_read == False
        ).count() if current_user_id else 0
        return {
            'id': self.id,
            'listing_id': self.listing_id,
            'listing_title': self.listing.title if self.listing else None,
            'other_user_id': other.id,
            'other_user_name': other.name,
            'last_message': last_msg.content[:80] if last_msg else '',
            'last_message_at': last_msg.created_at.isoformat() if last_msg else None,
            'unread_count': unread,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class Message(db.Model):
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.String(2000), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'conversation_id': self.conversation_id,
            'sender_id': self.sender_id,
            'sender_name': self.sender.name if self.sender else '',
            'recipient_id': self.recipient_id,
            'content': self.content,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


# ---------------------------------------------------------------------------
# Browsing History (for recommendations)
# ---------------------------------------------------------------------------

class BrowsingHistory(db.Model):
    __tablename__ = 'browsing_history'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    listing_id = db.Column(db.Integer, db.ForeignKey('marketplace_listings.id'), nullable=False)
    viewed_at = db.Column(db.DateTime, default=datetime.utcnow)

    listing = db.relationship('MarketplaceListing')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'listing_id': self.listing_id,
            'viewed_at': self.viewed_at.isoformat() if self.viewed_at else None,
        }


# ---------------------------------------------------------------------------
# Product Exchange
# ---------------------------------------------------------------------------

class ExchangeProposal(db.Model):
    __tablename__ = 'exchange_proposals'

    id = db.Column(db.Integer, primary_key=True)
    proposer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    target_listing_id = db.Column(db.Integer, db.ForeignKey('marketplace_listings.id'), nullable=False)
    offered_listing_id = db.Column(db.Integer, db.ForeignKey('marketplace_listings.id'), nullable=False)
    message = db.Column(db.String(500))
    status = db.Column(db.String(50), default='pending')  # pending/accepted/rejected/expired
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)

    proposer = db.relationship('User', backref='exchange_proposals')
    target_listing = db.relationship('MarketplaceListing', foreign_keys=[target_listing_id],
                                     backref='received_proposals')
    offered_listing = db.relationship('MarketplaceListing', foreign_keys=[offered_listing_id],
                                      backref='sent_proposals')

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.expires_at:
            self.expires_at = datetime.utcnow() + timedelta(days=7)

    def is_expired(self):
        return datetime.utcnow() > self.expires_at if self.expires_at else False

    def to_dict(self):
        return {
            'id': self.id,
            'proposer_id': self.proposer_id,
            'proposer_name': self.proposer.name if self.proposer else '',
            'target_listing_id': self.target_listing_id,
            'target_listing_title': self.target_listing.title if self.target_listing else '',
            'offered_listing_id': self.offered_listing_id,
            'offered_listing_title': self.offered_listing.title if self.offered_listing else '',
            'message': self.message,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'is_expired': self.is_expired(),
        }


# ---------------------------------------------------------------------------
# Legacy Global Green Credits (kept for backward compat)
# ---------------------------------------------------------------------------

class GreenCredits(db.Model):
    __tablename__ = 'green_credits'

    id = db.Column(db.Integer, primary_key=True)
    total_credits = db.Column(db.Integer, default=0)
    total_co2_saved = db.Column(db.Float, default=0.0)
    total_water_saved = db.Column(db.Float, default=0.0)
    products_resold = db.Column(db.Integer, default=0)
    products_refurbished = db.Column(db.Integer, default=0)
    products_donated = db.Column(db.Integer, default=0)
    products_recycled = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'total_credits': self.total_credits,
            'total_co2_saved': round(self.total_co2_saved, 2),
            'total_water_saved': round(self.total_water_saved, 2),
            'products_resold': self.products_resold,
            'products_refurbished': self.products_refurbished,
            'products_donated': self.products_donated,
            'products_recycled': self.products_recycled,
        }
