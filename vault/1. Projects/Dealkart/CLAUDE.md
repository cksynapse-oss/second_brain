# DealKart — MSME M&A Marketplace MVP

## What Is This?
DealKart is India's first verification-first marketplace for buying/selling MSME businesses.
Think "Zillow for businesses" but with CA-verified financials, NDAs, and structured deal flow.
Target: 63M+ Indian MSMEs facing generational exits. Deal range: ₹50L — ₹100Cr.

## Tech Stack
- Next.js 14 (App Router, TypeScript, `src/` directory)
- Supabase (PostgreSQL, Auth, Storage, Row Level Security)
- Tailwind CSS + shadcn/ui components
- React Hook Form + Zod for forms
- Zustand for client state
- Deployed on Vercel

## Project Structure
```
src/
├── app/
│   ├── (auth)/           # Login, Register pages (public)
│   │   ├── login/page.tsx
│   │   └── register/page.tsx
│   ├── (seller)/         # Seller-only routes (role=SELLER)
│   │   ├── onboarding/page.tsx   # 4-layer wizard
│   │   └── dashboard/page.tsx
│   ├── (buyer)/          # Buyer routes (role=BUYER)
│   │   ├── marketplace/page.tsx
│   │   └── listing/[id]/page.tsx
│   ├── (admin)/          # Admin routes (role=ADMIN)
│   │   ├── dashboard/page.tsx
│   │   ├── listings/page.tsx
│   │   ├── users/page.tsx
│   │   └── ndas/page.tsx
│   ├── api/              # API routes
│   ├── page.tsx          # Landing page
│   └── layout.tsx        # Root layout
├── components/
│   ├── ui/               # shadcn components (auto-generated, do NOT edit)
│   ├── auth/             # Auth forms (LoginForm, RegisterForm)
│   ├── seller/           # Seller onboarding layers + stepper
│   ├── buyer/            # ListingCard, NDAModal, FilterSidebar
│   ├── admin/            # Admin tables and action dialogs
│   └── shared/           # Navbar, Footer, Logo, LoadingSkeleton
├── lib/
│   ├── supabase/
│   │   ├── client.ts     # createBrowserClient (client components)
│   │   ├── server.ts     # createServerClient (server components, API routes)
│   │   └── middleware.ts  # Token refresh middleware helper
│   ├── validations/      # Zod schemas (layer1.ts, layer2.ts, etc.)
│   ├── constants.ts      # Industry options, sub-categories, states list
│   └── utils.ts          # Currency formatter, date helpers
├── hooks/                # useAuth, useOnboarding, useListings
├── types/                # TypeScript types matching DB schema
│   └── database.ts
└── stores/               # Zustand: onboardingStore, filterStore
```

## Database Schema
Full schema is in `supabase/migrations/001_initial.sql`. Key tables:
- `profiles` — extends Supabase auth.users, stores role (SELLER/BUYER/ADMIN)
- `seller_profiles` — business identity, onboarding state
- `seller_financials` — revenue, EBITDA, asking price (all in paise)
- `seller_documents` — uploaded doc metadata, verification status
- `seller_preferences` — deal preferences, confidentiality, T&C acceptance
- `listings` — marketplace listings with status workflow
- `ndas` — buyer NDA records per listing
- `saved_listings` — buyer watchlist

## Key Architecture Decisions

### Auth Flow
- Supabase Auth with OTP (email magic link for MVP, phone OTP needs Twilio)
- Role stored in `profiles.role` enum, set during registration
- Middleware checks role for route protection
- JWT tokens, 30-day refresh

### Seller Onboarding
- 4-layer stepper form, each layer saves independently
- Auto-save: React Hook Form watch() → debounced PUT to API
- State machine: NOT_STARTED → IN_PROGRESS → PENDING_DOCUMENTS → ACTIVE
- Layer 3 (documents) does NOT block progression — seller can skip and upload later
- On completion: if all required docs uploaded → ACTIVE, else → PENDING_DOCUMENTS

### Marketplace
- Server-side initial render for SEO
- Client-side filtering with URL search params (shareable filter states)
- Listing cards show anonymized teasers — NEVER reveal seller identity
- Filters: deal type, industry, location, revenue, EBITDA margin, employee count, years

### NDA Flow
- Buyer clicks "Sign NDA" → modal with legal text → name + checkbox + submit
- Creates NDA record with status=SUBMITTED
- Admin reviews in admin panel → APPROVED or REJECTED
- Business rule: max 5 active NDAs per buyer

### Admin Panel
- Protected by role=ADMIN middleware
- Uses Supabase service_role key for full database access (bypasses RLS)
- Listing review queue: Approve → LIVE, Reject → REJECTED with notes
- NDA review queue: Approve/Reject with notes
- User management: view, suspend, activate

## Coding Conventions
- Server Components by default. Use `"use client"` only when needed (forms, interactivity, hooks)
- All DB queries through Supabase client — never raw SQL in components
- Zod schemas for ALL form validation (client + server side)
- Error handling: try/catch → toast notifications via sonner
- TypeScript strict mode. No `any` types ever.
- All financial values stored as integers (paise) in DB, formatted to rupees in UI
- Indian Rupee formatting: `new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 })`
- Indian number system for display: 12,34,567 (not 1,234,567)
- Component files: PascalCase (ListingCard.tsx), utility files: camelCase (formatCurrency.ts)
- Use lucide-react for all icons

## Design System
- Primary color: emerald-600 (#059669) — trust, growth, money
- Secondary: slate-800 (#1e293b) — professional
- Accent: amber-500 (#f59e0b) — attention, warnings
- Background: white (light) / slate-950 (dark)
- Border radius: rounded-lg (8px) default
- Shadows: shadow-sm for cards, shadow-lg on hover
- Font: system font stack (no external fonts for speed)
- All verification badges: green for verified, grey for unverified

## User Roles & Permissions
| Action | SELLER | BUYER | ADMIN |
|--------|--------|-------|-------|
| Register/Login | ✓ | ✓ | ✓ |
| Complete onboarding | ✓ | ✗ | ✗ |
| Create listings | ✓ | ✗ | ✗ |
| Browse marketplace | ✓ | ✓ | ✓ |
| Sign NDA | ✗ | ✓ | ✗ |
| Save listings | ✗ | ✓ | ✗ |
| Approve/reject listings | ✗ | ✗ | ✓ |
| Approve/reject NDAs | ✗ | ✗ | ✓ |
| Manage users | ✗ | ✗ | ✓ |

## Key Business Rules
- Minimum annual revenue for listing: ₹25L
- Business must be at least 2 years old (2 years of financial records)
- GSTIN required for business acquisitions (not for asset sales < ₹40L)
- Buyer cannot hold more than 5 active NDAs simultaneously
- Seller identity NEVER revealed on teaser cards or in marketplace
- NDA admin review SLA: 24 hours
- All document uploads stored with versioning, soft delete only

## Environment Variables
```
NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJ...
SUPABASE_SERVICE_ROLE_KEY=eyJ... (server-side only, never expose to client)
ADMIN_SECRET=your-secret-for-admin-creation
```
