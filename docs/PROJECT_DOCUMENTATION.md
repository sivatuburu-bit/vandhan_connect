# Vandhan Connect – Project Documentation

## 1. Project overview
Vandhan Connect is an online marketplace that connects rural producers in Andhra Pradesh with customers. Eligible sellers may include farmers, artisans, tribal producers, rural small businesses and lawful forest-produce collectors. The platform aims to improve market access and make product information and pricing clearer.

## 2. Objectives
- Give rural producers an accessible digital storefront.
- Help customers discover local products.
- Support seller-managed and platform-managed delivery.
- Provide secure accounts and transparent order records.
- Add AI-assisted discovery after core marketplace workflows are reliable.
- Launch in Andhra Pradesh, then expand after operational and compliance review.

## 3. User roles
- **Seller:** profile, product listings, inventory, order fulfilment and earnings.
- **Customer:** browse, search, cart, checkout, orders, reviews and support.
- **Delivery partner:** assigned pickups, delivery status and proof of delivery.
- **Admin:** seller verification, product moderation, order oversight, disputes, reports and configuration.

## 4. Five development modules

### Module 1 – Foundation & User Management
Scope:
- React/Vite application and Flask REST API.
- MongoDB connection and collection conventions.
- Registration/login, JWT access tokens and password hashing.
- Role-based authorization for seller, customer, delivery partner and admin.
- Profile management, address book, Telugu/English-ready UI.
- Audit events for sensitive admin actions.

Acceptance criteria:
- Users can register and log in securely.
- A user's role is enforced by backend authorization, not just frontend hiding.
- Secrets are stored in environment variables.
- Health endpoint reports API and database status accurately.

### Module 2 – Rural Marketplace & Product Management
Scope:
- Seller profile and verification status.
- Product creation, editing, pausing and moderation.
- Categories: agriculture, permitted forest produce, handicrafts and compliant food products.
- Product name, description, unit, price, stock, origin district/area, images and seller details.
- Search, category filters and sorting.
- Image upload via Cloudinary or another approved object-storage service; store URLs, not image binaries, in MongoDB.

Acceptance criteria:
- Verified sellers can manage their listings.
- Admin can approve/reject listings.
- Out-of-stock items cannot be purchased.
- Product detail pages show price, unit, seller and origin information.

### Module 3 – Shopping, Orders & Payments
Scope:
- Cart and wishlist.
- Address selection and order summary.
- COD workflow.
- Online payment gateway in sandbox/test mode first.
- Payment status, order status, cancellations, refunds and invoice records.
- Server-side price and stock validation at checkout.

Acceptance criteria:
- Customers can place COD test orders.
- Online payment is only marked paid after verified gateway confirmation/webhook.
- Duplicate payment callbacks do not create duplicate orders or captures.
- No card data or secret keys are stored in the app database.

### Module 4 – Delivery, Logistics & Administration
Scope:
- Seller-managed fulfilment and platform-managed delivery.
- Delivery partner onboarding and assignment.
- Pickup, in-transit, delivered and failed-delivery states.
- Location sharing only with consent and while needed for an active delivery.
- Admin dashboard, seller verification, product moderation, complaints, returns and reviews.
- Delivery proof and status history.

Acceptance criteria:
- Every order has a traceable status history.
- Only authorized users can update delivery states.
- Customer can see clear delivery status.
- Admin can resolve a complaint and record the outcome.

### Module 5 – AI, Analytics & Deployment
Scope:
- AI-assisted product category suggestions from product text/images.
- Product recommendations based on category, searches and purchase history, with privacy-conscious aggregation.
- Search relevance improvements.
- Seller sales and stock analytics.
- Model evaluation, monitoring, error reporting and CI.
- Docker images, GitHub Actions checks and Render deployment.

Acceptance criteria:
- AI output is a suggestion and seller/admin can correct it.
- Recommendations do not hide basic search or category browsing.
- Model quality is evaluated on representative, consented data before release.
- Deployment secrets are configured securely and database backups are tested.

## 5. Technical architecture
- Frontend: React + Vite, Tailwind CSS, Zustand.
- Backend: Python Flask REST API.
- Database: MongoDB Atlas in hosted environments; local MongoDB container for development.
- Auth: JWT and bcrypt password hashing.
- Images: Cloudinary/object storage; MongoDB stores image URLs and metadata.
- Maps: Leaflet with an appropriate OpenStreetMap tile provider and usage-policy compliance.
- AI: Python/scikit-learn and local/open models where practical; avoid paid inference dependencies in the initial build.
- DevOps: Docker, GitHub Actions, Render.
- Monitoring: Sentry free tier or structured server logs.

## 6. Suggested MongoDB collections
- `users`: name, normalized_email, phone (only if needed), password_hash, role, status, created_at.
- `seller_profiles`: user_id, display_name, village, district, verification_status, payout_profile_reference.
- `products`: seller_id, name, category_id, description, price, unit, stock, image_urls, origin, compliance_metadata, status, created_at.
- `categories`: name, slug, parent_id, active.
- `carts`: customer_id, items, updated_at.
- `orders`: customer_id, items_snapshot, totals, address_snapshot, payment_method, payment_status, order_status, created_at.
- `payments`: order_id, provider, provider_reference, amount, status, idempotency_key; never store card details.
- `deliveries`: order_id, delivery_mode, partner_id, status, event_history.
- `reviews`: order_id, customer_id, product_id, rating, comment, moderation_status.
- `support_tickets`: user_id, order_id, issue_type, status, resolution.
- `audit_logs`: actor_id, action, target_type, target_id, created_at.

Use ObjectId references, indexes for email, seller_id, category, status and created_at. Add unique indexes for normalized email and payment idempotency key. Define retention rules for personal and location data.

## 7. API outline
- `GET /api/health`
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/products`
- `GET /api/products/<id>`
- `POST /api/products` (seller role)
- `PATCH /api/products/<id>` (owner/admin)
- `POST /api/orders` (customer)
- `GET /api/orders/my`
- `PATCH /api/orders/<id>/status` (authorized fulfilment role)
- `POST /api/payments/create-session`
- `POST /api/payments/webhook`
- `GET /api/admin/reports` (admin)

All protected routes must validate JWT, role, ownership and input schema on the server.

## 8. Security and privacy
- Hash passwords with bcrypt or Argon2; never store plaintext.
- Keep secrets out of source control; use `.env` locally and hosting secret settings in production.
- Validate and normalize all input; enforce upload type/size limits.
- Apply rate limits to login and sensitive endpoints.
- Use HTTPS in production, secure CORS allowlists and secure cookie/token practices.
- Do not expose customer phone/address or precise seller location publicly.
- Collect only data needed for orders and fulfilment; define deletion/retention procedures.
- Verify payment webhooks and use idempotency keys.

## 9. Compliance and responsible sourcing
- Do not list wildlife, protected species, prohibited forest produce or goods without lawful sourcing.
- Forest produce collection, transit, trade and community rights can depend on state and central laws and local permissions. Verify product-specific requirements with competent authorities before enabling sale.
- Food products may require FSSAI registration/licensing, labelling and hygiene compliance. Verify category-specific requirements before listing.
- Do not make unverified medicinal or health claims.
- Show accurate origin, quantity/unit, seller identity and applicable disclosures.
- Provide accessible grievance and refund processes.

## 10. Delivery and payment rules
- Seller-managed: seller arranges shipment and enters tracking/status details.
- Platform-managed: admin assigns an onboarded delivery partner or logistics provider.
- COD: record collection and reconciliation status separately from order delivery.
- Online payment: start in sandbox mode. Production gateway onboarding, KYC and transaction charges may apply. Verify signed webhooks; never trust frontend success alone.

## 11. AI roadmap
1. Begin with rule-based category suggestions and simple text search.
2. Collect only consented, quality-reviewed product metadata.
3. Evaluate a small image classification model on a representative dataset.
4. Provide confidence and human correction controls.
5. Add recommendations using category similarity and aggregated interaction signals.
6. Monitor accuracy, bias, drift and performance. Never use AI to determine legal eligibility or product safety.

## 12. Testing strategy
- Unit tests: validation, price calculations, permissions and order state transitions.
- API tests: authentication, products, orders, payment callbacks.
- Integration tests: Flask + MongoDB.
- Frontend tests: search, cart and role-specific screens.
- Security checks: unauthorized access, injection, upload validation, rate limits and secret scanning.
- Deployment smoke tests: health endpoint, database connectivity and logs.

## 13. Deployment plan
- Development: Docker Compose with local MongoDB.
- Staging: Render services + MongoDB Atlas free tier where available.
- Production: choose paid/appropriate hosting after load, uptime, backup and security review.
- Configure environment secrets in hosting dashboard.
- Use GitHub Actions for linting, tests and build checks.
- Test backup restore before launch.

Free tiers have quotas, sleep/compute limits, storage limits and changing terms. A public production marketplace is not guaranteed to operate reliably at zero cost. Payment processing and some logistics/image services may incur fees.

## 14. Milestone order
1. Foundation and secure authentication.
2. Seller onboarding and product catalogue.
3. Customer shopping and COD orders.
4. Delivery workflows and admin operations.
5. AI enhancements, analytics, hardening and launch.

## 15. Risks and mitigations
- **Unlawful sourcing:** product-specific approval and documentation before listing.
- **Food safety:** seller compliance checks and required licences.
- **Low connectivity:** lightweight pages, compressed images and graceful retry.
- **Fraud:** seller verification, order audit trail and payment webhook verification.
- **Delivery gaps:** start with defined serviceable areas and transparent delivery promises.
- **Free-tier limits:** monitor quotas, backups and upgrade requirements.

## 16. Definition of MVP completion
A verified seller can publish an approved product; a customer can discover it and place a COD order; the seller/admin can process it; delivery status is visible; admin can manage users and disputes; core workflows are tested; deployment has secure configuration and tested backups.
