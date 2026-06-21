# Product Requirements Document (PRD)

## Product Name

**ReStore** – Intelligent Circular Commerce Platform

---

## Details

| Field           | Value                                   |
| --------------- | --------------------------------------- |
| Target Release  | HackOn Amazon Season 6 Final Submission |
| Epic            | Sustainable Commerce & Circular Economy |
| Document Status | Final Draft                             |
| Document Owner  | Team ReStore                            |
| Designer        | Team ReStore                            |
| Tech Lead       | Team ReStore                            |
| QA              | Team ReStore                            |

---

## Objective

ReStore aims to reduce e-commerce waste by intelligently extending product life cycles through AI-powered assessment and circular commerce recommendations.

The platform enables users to upload used products and receive AI-driven decisions on whether an item should be resold, refurbished, donated, recycled, or exchanged. Users can also buy and sell products through a trusted peer-to-peer marketplace while earning Green Credits for sustainable actions.

The solution supports Amazon's sustainability goals by reducing e-waste, preventing unnecessary returns, and promoting circular commerce through intelligent product disposition.

---

## Success Metrics

| Goal                            | Metric                                                                |
| ------------------------------- | --------------------------------------------------------------------- |
| Improve product reuse           | 70% of assessed products routed to resale, refurbishment, or donation |
| Reduce electronic waste         | Track kilograms of e-waste diverted from landfills                    |
| Encourage sustainable purchases | Increase refurbished product purchases by 30%                         |
| Improve user engagement         | Average session duration > 5 minutes                                  |
| Promote circular commerce       | Number of successful marketplace transactions                         |
| Reward sustainability           | Green Credits earned and redeemed per user                            |
| Reduce returns                  | Predicted return-risk accuracy above 80%                              |
| AI assessment quality           | Product grading accuracy above 85% (Roboflow)                        |

---

## Assumptions

- Users are willing to upload product images for AI-powered assessment.
- Users trust AI-generated condition grading backed by Roboflow computer vision.
- Refurbished and second-hand products are increasingly accepted by customers.
- Green Credit incentives (list=10, buy=5, sell=15, exchange=20) motivate sustainable behavior.
- Marketplace transactions occur within a trusted peer-to-peer ecosystem.
- Roboflow serverless API provides reliable product condition assessment via damage detection workflow.
- Sustainable commerce will continue growing as a customer preference.
- Users will engage with the exchange system as an alternative to discarding products.

---

## Milestones

| Milestone   | Description                            | Status      |
| ----------- | -------------------------------------- | ----------- |
| Milestone 1 | AI Product Assessment Engine           | ✅ Complete |
| Milestone 2 | Circular Economy Recommendation Engine | ✅ Complete |
| Milestone 3 | Marketplace Launch                     | ✅ Complete |
| Milestone 4 | Green Credits System                   | ✅ Complete |
| Milestone 5 | User Messaging System                  | ✅ Complete |
| Milestone 6 | Sustainability Dashboard               | ✅ Complete |
| Milestone 7 | Predictive Return Prevention           | ✅ Complete |
| Milestone 8 | Product Exchange System                | ✅ Complete |
| Milestone 9 | Apple-Inspired UI Redesign             | ✅ Complete |
| Milestone 10| Final Testing & Demo Deployment        | In Progress |

---

## Technical Architecture

### Stack

| Layer     | Technology                        |
| --------- | --------------------------------- |
| Backend   | Python 3.14, Flask 3.0.3          |
| Database  | SQLite (via Flask-SQLAlchemy)      |
| AI/ML     | Roboflow Serverless API           |
| Frontend  | Jinja2, Tailwind CSS (CDN)        |
| Auth      | Flask-Login (session-based)       |
| Charts    | Chart.js 4.4                      |
| Design    | Apple Design Language (custom)    |

### AI Pipeline

```
Image Upload → Base64 Encoding → Roboflow Workflow API
    → Damage Detection → Severity Classification
    → Condition Score → Quality Grade (A-F)
    → Recommendation (Resell/Refurbish/Donate/Recycle)
    → Return Risk Prediction
```

### Database Models

| Model              | Purpose                                    |
| ------------------ | ------------------------------------------ |
| User               | Authentication, credits, profile           |
| Product            | Assessed items with AI scores              |
| MarketplaceListing | Active listings with price, grade, status  |
| Transaction        | Purchase records with credit tracking      |
| CreditLedger       | Per-user credit transaction history        |
| Conversation       | Messaging threads linked to listings       |
| Message            | Individual messages (2000 char max)         |
| BrowsingHistory    | User viewing history for recommendations   |
| ExchangeProposal   | Exchange proposals with 7-day auto-expiry  |
| GreenCredits       | Global aggregate sustainability metrics    |

---

## Requirements

| Requirement                     | User Story                                                                                         | Importance | Status      |
| ------------------------------- | -------------------------------------------------------------------------------------------------- | ---------- | ----------- |
| AI Product Assessment           | As a user, I want to upload product images so that AI can assess condition and quality.            | High       | ✅ Complete |
| Condition Grading               | As a seller, I want my product graded automatically (A-F) so buyers trust the listing.            | High       | ✅ Complete |
| Circular Economy Recommendation | As a user, I want AI to recommend resale, refurbishment, donation, recycling, or exchange options. | High       | ✅ Complete |
| Marketplace Listings            | As a seller, I want to create listings with AI-generated quality grades and earn 10 credits.      | High       | ✅ Complete |
| Marketplace Browse & Search     | As a buyer, I want to browse products with filters (category, grade, price, search).              | High       | ✅ Complete |
| Purchase Flow                   | As a buyer, I want to buy products and earn 5 credits; seller earns 15 on handover confirmation.  | High       | ✅ Complete |
| Green Credits System            | As a user, I want a per-user credit ledger tracking rewards for every sustainable action.         | High       | ✅ Complete |
| Buyer-Seller Messaging          | As a buyer, I want to contact sellers through conversations linked to listings (2000 char max).   | High       | ✅ Complete |
| Personalized Recommendations    | As a buyer, I want browsing-history-based, quality-prioritized suggestions (6 per page).          | Medium     | ✅ Complete |
| Return Prevention AI            | As a buyer, I want risk score (low/medium/high) with factor breakdown and warning at >70.         | High       | ✅ Complete |
| Product Exchange System         | As a user, I want to mark listings as exchangeable and propose/accept/reject with 7-day expiry.   | Medium     | ✅ Complete |
| Sustainability Dashboard        | As a user, I want to track CO₂ saved, water saved, products diverted, and credits earned.         | Medium     | ✅ Complete |
| Smart Pricing                   | As a seller, I want condition-based price suggestions relative to original price.                  | Medium     | ✅ Complete |
| Donation Support                | As a user, I want donation recommendations for products that qualify.                              | Medium     | ✅ Complete |

---

## Feature Specifications

### 1. AI Product Assessment Engine

**Roboflow Integration:**
- Workspace: `harendras-workspace-qak91`
- Workflow: `detect-and-classify`
- Input: Base64-encoded product image
- Output: `damage_type`, `severity`, `confidence`, `damage_score`, `recommendation`, `explanation`

**Quality Grade Mapping:**

| Condition Score | Grade | Label     |
| --------------- | ----- | --------- |
| 90–100          | A     | Excellent |
| 75–89           | B     | Good      |
| 55–74           | C     | Fair      |
| 35–54           | D     | Poor      |
| 0–34            | F     | Damaged   |

**Output Fields:**
- Condition Score (0–100, inverse of damage_score)
- Condition Label (from Roboflow severity)
- Sustainability Score
- Recommendation (Resell/Refurbish/Donate/Recycle)
- Confidence percentage
- AI Notes (explanation from Roboflow)
- CO₂ Saved (kg)
- Water Saved (liters)
- Green Credits earned

---

### 2. Marketplace System

**Listing Creation:**
- Seller selects an assessed product
- AI auto-assigns quality grade
- Seller sets title, description, price, category
- Option to mark as exchangeable
- Seller earns 10 Green Credits on listing

**Browsing & Search:**
- Paginated grid layout (12 items/page)
- Filters: category, quality grade, price range, search text, exchangeable-only
- Real-time search with 400ms debounce

**Purchase Flow:**
1. Buyer clicks "Buy Now"
2. Transaction created (status: pending)
3. Buyer earns 5 Green Credits immediately
4. Listing marked as sold
5. Seller confirms handover
6. Seller earns 15 Green Credits
7. Transaction marked complete

---

### 3. Green Credits Reward System

| Action   | Credits Earned |
| -------- | -------------- |
| List     | +10            |
| Buy      | +5             |
| Sell     | +15            |
| Exchange | +20            |

**Features:**
- Per-user credit balance on User model
- CreditLedger tracks every transaction with timestamp
- Environmental metrics: CO₂ saved, water saved per user
- Credits displayed in navigation bar
- Dashboard shows credit breakdown by pathway

---

### 4. Peer-to-Peer Messaging

- Conversations linked to marketplace listings
- Maximum message length: 2000 characters
- Unread message indicators in navigation
- Unified inbox with conversation list
- Messages marked as read when conversation opened
- Real-time character counter

---

### 5. Personalized Recommendations

- Based on user's browsing history (last 50 views)
- Extracts preferred categories from viewed listings
- Quality-prioritized (Grade A first)
- Excludes user's own listings
- Excludes recently viewed (last 20)
- Returns 6 suggestions per page

---

### 6. Predictive Return Prevention

**Risk Factors:**

| Factor                    | Max Impact | Trigger                        |
| ------------------------- | ---------- | ------------------------------ |
| Low condition score       | +30        | Score < 40                     |
| High price vs original    | +20        | > 80% of original price        |
| High-return category      | +20        | Electronics, Clothing, Beauty  |
| Insufficient description  | +15        | < 20 characters                |
| No product image          | +15        | Image missing                  |

**Risk Levels:**

| Score Range | Level  | Action                |
| ----------- | ------ | --------------------- |
| 0–39        | Low    | Normal purchase       |
| 40–69       | Medium | Information displayed |
| 70–100      | High   | Warning shown         |

---

### 7. Product Exchange System

- Sellers can mark listings as exchangeable
- Users propose exchanges offering their own listings
- Exchange proposals include optional message (500 char)
- Proposals auto-expire after 7 days
- Target listing owner can accept or reject
- On acceptance: both listings marked sold, both users earn 20 credits
- Duplicate pending proposals prevented

---

## User Interaction and Design

### User Flow

#### Product Assessment
1. User uploads product image
2. Roboflow AI analyzes condition via serverless API
3. Product receives: Quality Grade (A-F), Damage Analysis, Condition Score, Confidence
4. AI recommends: Resell, Refurbish, Donate, Recycle, or Exchange
5. Return risk score calculated with factor breakdown

#### Marketplace
1. User creates listing from assessed product
2. AI auto-generates: Quality grade, Condition details, Return risk
3. Seller earns 10 Green Credits
4. Buyers browse with filters and search
5. Buyers view detail page (records browsing history)
6. Buyer purchases or proposes exchange
7. Transaction completed; credits awarded

#### Sustainability Dashboard
Displays:
- Total Products Assessed
- CO₂ Saved (kg)
- Green Credits Balance
- Active Marketplace Listings
- Recommendation Distribution (doughnut chart)
- Products by Category (bar chart)
- Circular Economy Pathways (Resell/Refurbish/Donate/Recycle)

---

## Design System

### Color Palette (Apple-Inspired)

| Color        | Hex     | Usage                              |
| ------------ | ------- | ---------------------------------- |
| Science Blue | #0066CC | Primary actions, links, buttons    |
| Shark        | #1D1D1F | Headings, body text, navigation    |
| Athens Gray  | #F5F5F7 | Backgrounds, inputs, subtle cards  |
| White        | #FFFFFF | Cards, modals, content areas       |
| Success      | #34C759 | Positive indicators, eco metrics   |
| Warning      | #FF9500 | Caution states, medium risk        |
| Error        | #FF3B30 | Errors, high risk, destructive     |
| Purple       | #5856D6 | Exchange features                  |
| Secondary    | #6E6E73 | Secondary text, descriptions       |
| Border       | #D2D2D7 | Subtle borders, dividers           |

### Typography
- Font: Inter (via Google Fonts)
- Headings: Semibold, tight letter-spacing (-0.015em)
- Body: Regular weight, 16px base
- Labels: Medium weight, 14px
- Small: 12px for captions and metadata

### Components
- Cards: 18px border-radius, subtle shadow, hover lift
- Buttons: Pill-shaped (rounded-full) for primary actions
- Inputs: 12px border-radius, gray background (#F5F5F7)
- Navigation: Dark frosted-glass top bar (blur 20px)
- Footer: Multi-column with small text links

---

## API Endpoints

| Method | Endpoint                              | Description                       |
| ------ | ------------------------------------- | --------------------------------- |
| GET    | /api/products                         | List products (paginated)         |
| POST   | /api/products                         | Create product with AI assessment |
| GET    | /api/products/:id                     | Get product details               |
| DELETE | /api/products/:id                     | Delete product                    |
| GET    | /api/marketplace                      | Browse listings (filtered)        |
| POST   | /api/marketplace                      | Create listing (+10 credits)      |
| GET    | /api/marketplace/:id                  | Listing detail + browsing history |
| PUT    | /api/marketplace/:id                  | Update listing                    |
| POST   | /api/marketplace/:id/buy              | Purchase listing (+5 credits)     |
| GET    | /api/transactions                     | User's transaction history        |
| POST   | /api/transactions/:id/confirm         | Confirm handover (+15 credits)    |
| GET    | /api/credits                          | User credit balance               |
| GET    | /api/credits/ledger                   | Credit transaction history        |
| GET    | /api/messages/conversations           | Unified inbox                     |
| GET    | /api/messages/conversations/:id       | Conversation messages             |
| POST   | /api/messages/send                    | Send message                      |
| GET    | /api/messages/unread-count            | Unread count                      |
| GET    | /api/recommendations                  | Personalized suggestions          |
| GET    | /api/return-risk/:listing_id          | Return risk assessment            |
| GET    | /api/exchanges                        | User's exchange proposals         |
| POST   | /api/exchanges                        | Propose exchange                  |
| POST   | /api/exchanges/:id/accept             | Accept exchange (+20 credits)     |
| POST   | /api/exchanges/:id/reject             | Reject exchange                   |
| GET    | /api/my-listings                      | Seller's listings                 |
| GET    | /api/dashboard/stats                  | Dashboard KPIs and charts         |
| GET    | /api/admin/users                      | Admin: list all users             |

---

## Open Questions

| Question                                                     | Answer                         | Date |
| ------------------------------------------------------------ | ------------------------------ | ---- |
| Should Green Credits be redeemable for discounts?            | Under Evaluation               | TBD  |
| Should seller verification be required?                      | Under Evaluation               | TBD  |
| Should AI support video assessment in addition to images?    | Planned for future release     | TBD  |
| How should exchange values be calculated?                    | AI-based market pricing model  | TBD  |
| Can the platform integrate with Amazon marketplace services? | Future consideration           | TBD  |
| Should real-time WebSocket messaging replace polling?        | Planned for future release     | TBD  |

---

## Out of Scope

The following features are not included in the current release:

- Real payment gateway integration
- Logistics and shipping management
- Multi-language support
- Live video product inspections
- Blockchain ownership tracking
- Carbon credit marketplace
- AR product visualization
- Third-party retailer integrations
- Enterprise sustainability reporting
- Real-time WebSocket messaging
- Push notifications
- Mobile native applications

These may be considered in future versions of ReStore.

---

## Security & Authentication

| Feature                | Implementation                          |
| ---------------------- | --------------------------------------- |
| Password Storage       | Werkzeug bcrypt hashing                 |
| Session Management     | Flask-Login with remember-me            |
| File Upload Validation | Extension whitelist (png/jpg/jpeg/gif/webp) |
| Upload Size Limit      | 16MB maximum                            |
| Input Validation       | Server-side length and type checks      |
| CORS                   | Flask-CORS enabled                      |
| Message Length          | 2000 character maximum enforced         |

---

## Deployment

| Component      | Configuration                    |
| -------------- | -------------------------------- |
| Server         | Flask development server         |
| Host           | 127.0.0.1:5000                   |
| Database       | SQLite file (ecoloop.db)         |
| Static Files   | /static (uploads, css, js)       |
| AI Service     | Roboflow Serverless API (cloud)  |
| CSS Framework  | Tailwind CSS via CDN             |

---

## Vision Statement

ReStore transforms traditional e-commerce into a sustainable circular economy platform where every product receives a second life through AI-powered decision making, reducing waste while creating value for customers, businesses, and the environment.

**Reduce. Reuse. ReStore.**
