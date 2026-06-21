"""
Seed the marketplace with listings from different users.
This assigns existing products to users and creates marketplace listings
so that any user can browse and buy items posted by other users.
"""
from app import create_app, db
from app.models import (
    User, Product, MarketplaceListing, CreditLedger,
    GreenCredits
)
from app.ai_engine import map_quality_grade

app = create_app()

with app.app_context():
    users = User.query.all()
    products = Product.query.all()

    if len(users) < 2:
        print("Need at least 2 users. Creating a demo seller...")
        seller = User(name='Demo Seller', email='seller@restore.demo', company='ReStore Demo')
        seller.set_password('demo123')
        db.session.add(seller)
        db.session.commit()
        users = User.query.all()

    print(f"Users: {len(users)}")
    print(f"Products: {len(products)}")

    # Assign products to different users (round-robin)
    unassigned = [p for p in products if not p.user_id]
    if unassigned:
        print(f"\nAssigning {len(unassigned)} unassigned products to users...")
        for i, product in enumerate(unassigned):
            product.user_id = users[i % len(users)].id
            # Also set quality grade if missing
            if not product.quality_grade:
                product.quality_grade = map_quality_grade(product.condition_score or 0)
        db.session.commit()
        print("  Done!")

    # Create marketplace listings for products that don't already have one
    existing_listing_product_ids = {l.product_id for l in MarketplaceListing.query.all()}
    products_to_list = [
        p for p in products
        if p.id not in existing_listing_product_ids and p.user_id and p.status == 'assessed'
    ]

    if not products_to_list:
        print("\nAll products already listed or no assessed products available.")
    else:
        print(f"\nCreating {len(products_to_list)} marketplace listings...")
        for product in products_to_list:
            # Set price based on condition (fraction of original)
            condition_factor = max(0.1, (product.condition_score or 30) / 100)
            price = round(product.original_price * condition_factor * 0.7, 2)
            price = max(price, 1.00)

            listing = MarketplaceListing(
                seller_id=product.user_id,
                product_id=product.id,
                title=product.name,
                description=product.description or f"Pre-owned {product.name} in {product.condition_label or 'good'} condition.",
                price=price,
                category=product.category,
                quality_grade=product.quality_grade or map_quality_grade(product.condition_score or 0),
                is_exchangeable=(product.condition_score or 0) > 40,  # good items are exchangeable
                status='active',
            )
            db.session.add(listing)

            # Award listing credits to seller
            user = User.query.get(product.user_id)
            if user:
                user.green_credits += 10
                entry = CreditLedger(
                    user_id=user.id,
                    amount=10,
                    action='list',
                    description=f'Listed "{product.name}" on marketplace',
                )
                db.session.add(entry)

            # Update global credits
            gc = GreenCredits.query.first()
            if gc:
                gc.total_credits += 10

        db.session.commit()
        print("  Done!")

    # Summary
    print("\n" + "=" * 50)
    print("MARKETPLACE SUMMARY")
    print("=" * 50)
    total_listings = MarketplaceListing.query.filter_by(status='active').count()
    print(f"  Active listings: {total_listings}")
    for user in users:
        user_listings = MarketplaceListing.query.filter_by(seller_id=user.id, status='active').count()
        print(f"  {user.name} ({user.email}): {user_listings} listings, {user.green_credits} credits")
    print(f"\nAny user can now log in and browse/buy items from other users!")
    print("  - Go to /marketplace to browse")
    print("  - Click a listing to view details and Buy Now")
    print("  - Seller confirms handover at /my-listings")
