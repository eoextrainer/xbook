# EOEX Publishing

EOEX Publishing is a mobile‑first hybrid e‑magazine platform for creating, selling, and viewing flipbook magazines. It includes a Flipbook Maker (Editor), a Flipbook Viewer, and a Digital Kiosk (Marketplace). The platform draws feature expectations from FlipHTML5 and the flippingbook experience.

## Complete Project Prompt for Development Team
PROJECT: EOEX Publishing — Mobile‑First Hybrid E‑Magazine Platform

OVERVIEW
Build a complete online platform for creating, selling, and viewing digital flipbook magazines. The system must be a mobile‑first hybrid application (SPA + PWA) with three core components:

1) Flipbook Maker (Editor): Drag‑and‑drop SPA to convert PDFs into interactive flipbooks with customization tools.
2) Flipbook Viewer: Immersive reader with realistic page‑flip animations and mobile optimization.
3) Digital Kiosk (Marketplace): Discovery and sales platform for browsing and purchasing e‑magazines.

TECH STACK REQUIREMENTS
- Frontend: React or Vue SPA with PWA capabilities
- Mobile: React Native or Flutter for native apps
- Backend: Python (Django/Flask/FastAPI) with PostgreSQL
- Storage: Cloud storage (AWS S3/Cloudinary) for PDFs/assets
- Real‑time: WebSockets for collaborative features
- Deployment: Docker + Kubernetes

CORE FEATURES (Inspired by FlipHTML5)
Flipbook Maker
- PDF upload and conversion engine
- Template system (magazines, catalogs, brochures, portfolios, menus, invitations)
- Interactive elements (links, videos, audio, forms)
- AI assistant for content suggestions
- Branding, custom domains, SEO tools
- Analytics integration

Flipbook Viewer
- Realistic page‑flip animations (CSS3/WebGL)
- Mobile gestures and touch interactions
- Offline reading (PWA)
- Social sharing and embedding
- Multi‑language support (25+ languages)

Digital Kiosk
- Categorized browsing (Business, Sustainability, Art, Lifestyle, Design, etc.)
- Advanced search and filtering
- Digital sales with payments
- User libraries and collections
- Reviews and ratings
- Recommendations

ARCHITECTURAL PATTERNS
- Microservices or modular monolith with clear domains
- CQRS for read/write separation
- Event‑driven communication
- Repository + service layer
- Factory pattern for flipbook generation
- Strategy pattern for rendering engines
- Observer pattern for real‑time updates

IMPLEMENTATION PHASES
Phase 1: PDF conversion + basic viewer
Phase 2: Editor SPA + customization tools
Phase 3: Marketplace + user accounts
Phase 4: Mobile apps (iOS/Android)
Phase 5: Advanced features (AI tools, analytics, collaboration)

DELIVERABLES
- Complete source code + documentation
- API specifications
- Database schema
- Deployment scripts
- User documentation
- Admin dashboard

## High‑Level System Prompt (Product Brief)
Build EOEX Publishing, a mobile‑first hybrid web application that lets publishers upload PDF magazines and converts them into interactive flipbooks rendered like realistic page‑flipping books. The platform has three main experiences:

Online Flipbook Maker
- SPA dashboard for authenticated publishers
- Upload PDFs, extract pages, metadata, TOC, links
- Generate flipbook manifest JSON stored in PostgreSQL
- Branding, viewer settings, and access control
- Analytics, embed codes, kiosk mode

Flipbook Viewer
- Public viewer per flipbook and per spread
- Realistic flipping with mouse/touch/keyboard
- Zoom, thumbnails, search, fullscreen
- Offline support for previously opened flipbooks
- Modular renderer with WebGL/CSS 3D and 2D fallback

EOEX Kiosk
- Curated storefront of flipbooks (magazines, catalogs, brochures)
- Grid/list views, categories, filters, featured content
- “Read now” links to viewer
- Touch‑friendly kiosk mode

Tech Stack & Architecture
- Frontend SPA (React/Vue) + PWA, component architecture
- Hybrid mobile packaging (Capacitor/Cordova)
- Backend API (FastAPI/DRF) with JWT auth and roles
- Worker queue (Celery/RQ) for PDF processing
- PostgreSQL for core data and analytics aggregates
- CDN‑friendly assets and stateless API

Non‑Functional Requirements
- Mobile‑first UX, touch‑friendly controls, smooth animations
- Accessibility (keyboard, ARIA, high‑contrast)
- Internationalization
- Secure file handling
- Observability (logs, metrics, tracing)

## Overall Architecture & Project Structure
Pattern: SPA + REST API, modular backend with domain modules, component‑based frontend.

Key domains: accounts, flipbooks, assets, kiosk, analytics.

Repository layout
```
eoex-publishing/
	backend/
		app/
			core/
			accounts/
			flipbooks/
			kiosk/
			analytics/
			api/
			worker/
		tests/
		pyproject.toml
		alembic/
	frontend/
		src/
			api/
			components/
			modules/
				maker/
				viewer/
				kiosk/
				shared/
			flipbook-engine/
		public/
		package.json
	mobile/
		capacitor.config.ts
	docker/
	docker-compose.yml
	README.md
```

## Key Architectural Plan
Dual creation modes
1) PDF‑first: Upload a finished PDF, extract pages, render to flipbook.
2) Template‑first: Use EOEX flagship templates with structured fields, then render to flipbook.

Media pipeline
- Upload → worker generates images, thumbnails, and manifest.
- Multi‑resolution assets for fast loading + zoom.
- CDN‑friendly, immutable asset URLs.
- Background workers with idempotency, retries, and observability.

Rendering engine
- Flipbook engine consumes manifest JSON.
- Supports media overlays (images/videos/embeds) using media regions.
- Provides a premium visual experience with lighting, shadows, and motion.

## Flagship EOEX Magazine Structure (Signature Issue)
The EOEX flagship issue is a strict template that defines every spread and page type. All future luxury issues must follow this structure.

Structure overview
- Front cover
- Inner opener: Season’s showcase (left) + Latest trends (right)
- Edito: Conservative styles (left) + Creative styles (right)
- Table of contents: SHOWCASE + EVENTS (left), DESIGNS + PORTFOLIO (right)
- Section covers: SHOWCASE, EVENTS, DESIGNS, PORTFOLIO (cover + detail)
- Collaborations: 4 rows per page
- Sponsors: 4 rows per page
- Kiosk: 4 rows per page
- Store: 4 rows per page
- Editor letter (left) + Coming‑up‑next cinematic teaser (right)
- Back cover

## Flagship Template Types (Conceptual)
Each spread uses structured fields that map to layouts and media overlays.

Key page types
- Front cover
- Inner opener (left/right)
- Edito (left/right)
- TOC (left/right)
- Section cover + detail
- Grid sections (collab/sponsors/kiosk/store)
- Editor letter + teaser
- Back cover

Media region model (manifest overlay)
```
MediaRegion:
	id: string
	type: image | video-file | video-embed
	src: URL
	x/y/width/height: 0–1 normalized
```

## Template‑to‑Layout Mapping (Worker Contract)
The worker maps templateId → HTML layout → media regions. This ensures deterministic rendering for all pages.

Examples
- front-cover-page → front-cover.html (static)
- season-showcase → inner-opener-left.html (hero image overlay)
- edito‑conservative → edito-left.html (portrait overlay)
- next-issue-teaser → teaser.html (full‑page video + next cover overlay)

## Render Pipeline (Template‑First)
1) Editor fills structured fields in Maker.
2) Backend stores Magazine + MagazinePage records.
3) Worker renders HTML → PDF → images.
4) Worker builds manifest with mediaRegions.
5) Flipbook records created for viewer.

## Database Schema (Core Entities)
```
users(id, email, subscription_tier, created_at)
publications(id, title, description, category, pdf_url, flipbook_data, price, creator_id, published)
user_library(user_id, publication_id, purchased_at)
```
Additional platform entities include magazines, magazine_pages, assets, flipbooks, tags, analytics, subscriptions, and workspaces.

## Analytics (Fidelity + Engagement)
Capture page views, clicks, media events, and performance metrics to drive quality and product decisions. Use lightweight beacon endpoints and aggregate on the backend for dashboards.

## Subscription Engine
Plans, subscriptions, workspaces, and access control for content. Subscription status gates premium access.

## API Surface (Contract Between Frontend and Backend)
Key endpoints:
- Assets: upload images/videos/PDFs
- Magazines: create, import PDF, update pages, publish
- Flipbooks: retrieve manifest
- Analytics: page view, click, media, performance
- Subscriptions: plans, subscribe, cancel
- Workspaces: create, list, add members

OpenAPI coverage and router skeletons are defined in the API specification section below.

## OpenAPI (Core API) — Summary
The following endpoints form the contract between clients and backend:

- POST /auth/login
- POST /assets/upload
- POST /magazines
- GET /magazines
- POST /magazines/import-pdf
- GET /magazines/{magazineId}
- PUT /magazines/{magazineId}/pages/{pageIndex}
- POST /magazines/{magazineId}/publish
- GET /flipbooks
- GET /flipbooks/{flipbookId}
- POST /analytics/page-view
- POST /analytics/click
- POST /analytics/media
- POST /analytics/performance
- GET /subscriptions/plans
- POST /subscriptions
- GET /subscriptions/me
- DELETE /subscriptions/me
- POST /workspaces
- GET /workspaces
- POST /workspaces/{workspaceId}/members
- GET /workspaces/{workspaceId}/magazines
- GET /admin/analytics/overview

## Structure
- backend/: FastAPI + PostgreSQL API
- frontend/: SPA (React + Vite)
- mobile/: Capacitor configuration for hybrid builds
- docker-compose.yml: Local services (PostgreSQL)

## Quick Start
1) Backend
- Create a virtual environment and install dependencies from backend/pyproject.toml.
- Set DATABASE_URL and JWT_SECRET_KEY (see backend/.env.example).
- Run the API with Uvicorn.

2) Frontend
- Install dependencies in frontend/ and run the Vite dev server.
- Configure VITE_API_URL to point at the backend API.

3) Storage
- Uploaded PDFs and generated page images are saved to backend/media/.

## Architecture Patterns
- Domain‑driven modules (accounts, flipbooks, kiosk, payments, analytics)
- Service layer + repository pattern for persistence
- Event‑driven media pipeline with background workers
- Stateless API with caching and CDN‑friendly assets
- PWA‑first UI with offline caching for viewer pages
