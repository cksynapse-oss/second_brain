# Master prompt — Moneywise Hub

You are building a complete, production-ready website. Read this entire brief before writing any code, then build the whole site in one pass. Quality bar: editorial-grade typography, sub-second loads, every detail considered. Treat this like you're shipping a real product, not a tutorial demo.

---

## 1. What we're building

**Moneywise Hub** is a personal finance learning journal at **themoneywisehub.com** — one person's notes from a Udemy personal finance course, published in public. Tagline: *Personal finance, thought through.*

The wedge: every article ends with — or is interrupted by — a working calculator that runs the lesson on the reader's own numbers. **Prose that computes.**

This is a static blog with inline tools and comments. **No** auth, **no** database, **no** newsletter signup, **no** payments, **no** user dashboards, **no** dark mode. Don't add scope.

---

## 2. Stack

- Next.js 15 (App Router, TypeScript, strict mode)
- Tailwind CSS v4
- MDX for article content (use `@next/mdx` with `mdx-components.tsx`)
- `next/font/google` for typography
- `@giscus/react` for comments
- `recharts` for the calculator chart
- `gray-matter` for MDX frontmatter
- Static-friendly — works on Vercel free tier, no server functions required for v1
- Deploy target: Vercel
- Node 20+

---

## 3. Repository structure

```
/
├── app/
│   ├── layout.tsx
│   ├── page.tsx                      # Home
│   ├── save/page.tsx
│   ├── protect/page.tsx
│   ├── make/page.tsx
│   ├── [pillar]/[slug]/page.tsx      # Article
│   ├── tools/page.tsx
│   ├── tools/compound-interest/page.tsx
│   ├── about/page.tsx
│   ├── globals.css
│   ├── sitemap.ts
│   ├── robots.ts
│   └── opengraph-image.tsx
├── content/
│   ├── save/
│   │   ├── compound-interest.mdx     # Live seed article
│   │   └── income-statement.mdx      # Draft stub
│   ├── protect/
│   │   └── emergency-fund.mdx        # Draft stub
│   └── make/
│       └── index-funds.mdx           # Draft stub
├── components/
│   ├── Header.tsx
│   ├── Footer.tsx
│   ├── Prose.tsx
│   ├── Number.tsx
│   ├── ArticleRow.tsx
│   ├── PillarCard.tsx
│   ├── CalculatorShell.tsx
│   ├── Comments.tsx
│   └── calculators/
│       └── CompoundInterest.tsx
├── lib/
│   └── content.ts                    # MDX loader, frontmatter, draft handling
├── mdx-components.tsx
├── tailwind.config.ts
├── next.config.mjs
├── README.md
└── .env.local.example
```

---

## 4. Design system

The whole identity lives here. Don't add colors. Don't add fonts. Don't add icons.

### Colors (Tailwind theme tokens)

```
paper:        #FAF8F3   /* page background */
ink:          #1A1A1A   /* primary text */
muted:        #6B6862   /* secondary text */
oxblood:      #7A2E2E   /* accent — eyebrows, key numbers, links */
rule:         rgba(26, 26, 26, 0.10)   /* default 0.5px borders */
rule-strong:  rgba(26, 26, 26, 0.50)   /* calculator band rules */
card-tint:    rgba(255, 255, 255, 0.50) /* faint card lift over paper */
```

No other colors anywhere on the site.

### Typography

Load via `next/font/google` in `app/layout.tsx` with `display: 'swap'` and CSS variable bindings:

- **Instrument Serif** — weight 400, italic 400. CSS var `--font-serif`. Used for: wordmark, h1, h2, h3, pull-quote moments.
- **Inter** — weights 400, 500. CSS var `--font-sans`. Used for: body, nav, labels, UI.
- **JetBrains Mono** — weights 400, 500. CSS var `--font-mono`. Used for: every number on the site, eyebrow labels, footer meta. *Always with `font-feature-settings: "tnum" 1` (tabular figures).*

Type scale:

| Use | Font | Size / line-height | Weight |
|---|---|---|---|
| Homepage hero h1 | Serif | 46px / 1.08 | 400 |
| Article h1 | Serif | 40px / 1.1 | 400 |
| Section h2 | Serif | 28–32px / 1.2 | 400 |
| Card h3 | Serif | 22px / 1.2 | 400 |
| Body (article) | Sans | 16px / 1.65 | 400 |
| Body (UI) | Sans | 14px / 1.6 | 400 |
| Eyebrow / mono label | Mono | 11px, letter-spacing 0.12em | 400 |
| Caption | Sans | 12–13px | 400, color muted |

**Rules:**
- Sentence case everywhere. No ALL CAPS, no Title Case. Use mono + letter-spacing for typographic flavor instead.
- Italics reserved for `<em>` inside body copy and the footer URL string. Headlines never italicized.
- Two weights total — 400 and 500. Never 600/700.

### Layout

- Page max-width: 720px outer, 640px article measure (centered)
- Vertical rhythm: 56–72px between major sections desktop, 40–48px mobile
- Border radius: 8px on cards, 6px on small chips, 0 on inline calculator bands (those use top + bottom rules only)
- All decorative borders **0.5px** exactly (Tailwind: `border-[0.5px]`)
- Background `paper` everywhere. Light mode only.

### Imagery

**None.** Zero photographs, zero illustrations, zero stock art, zero icons in body copy. The only graphic element on the entire site is the calculator's growth chart — a single oxblood line on a thin baseline, no axes, no legend. Resist the urge to add hero images, author headshots, article thumbnails, or icon glyphs in buttons. Restraint is the design.

---

## 5. Information architecture

| Route | Purpose |
|---|---|
| `/` | Homepage |
| `/save` | Pillar 01 index |
| `/protect` | Pillar 02 index |
| `/make` | Pillar 03 index |
| `/[pillar]/[slug]` | Article page (MDX) |
| `/tools` | Calculator index |
| `/tools/compound-interest` | Standalone interactive calculator |
| `/about` | About page |

Eight URLs total. No more in v1.

---

## 6. Page specs

### Header (every page)

- **Left:** wordmark "Moneywise Hub" — Instrument Serif, 20px, links to `/`
- **Right:** nav in JetBrains Mono, 11px, letter-spacing 0.06em, color muted, sentence case: `Save · Protect · Make · Tools · About`
- Bottom border: 0.5px rule
- Padding: 18px vertical, 32px horizontal desktop / 20px mobile
- Not sticky
- Active route: full ink color, others muted

### Footer (every page)

- Light tint band: `rgba(26,26,26,0.03)` over paper
- **Left:** serif italic 13px muted: `themoneywisehub.com`
- **Right:** mono 11px muted: `© 2026 · Made in Shimla`
- Padding: 22px vertical, same horizontal as header

### Homepage `/`

Vertical sections separated by 0.5px horizontal rules.

**(1) Hero**
- Eyebrow centered: `Issue 01 · Notes from a course` — mono 11px, oxblood, letter-spacing 0.16em
- Headline centered: `Personal finance,<br/>thought through.` — serif 46px, 400, line-height 1.08, max-width 520px
- Sub centered: `Three pillars — save more, protect more, make more. Every lesson ends with a calculator you can run on your own numbers.` — sans 14px, color #4A4A48, max-width 440px
- Padding: 60px top, 52px bottom

**(2) The three pillars**
- Eyebrow: `The three pillars` (mono muted, letter-spacing 0.12em)
- Three cards in CSS grid `repeat(3, 1fr) gap-14px`, stacks single-column on mobile
- Each card: padding 18px, border 0.5px rule, radius 8px, background `card-tint`
- Card content stacked: `Pillar 0X` (mono 11px oxblood) / pillar name (serif 22px ink) / description (sans 12px muted, line-height 1.5) / `N lessons →` (mono 10px oxblood)
- Pillar data:
  - **Pillar 01 · Save** — "Inflow, outflow, and the amazing power of compounding." — `1 lesson →` (1 live + 1 draft)
  - **Pillar 02 · Protect** — "Tax, legal, insurance, credit. Defense before offense." — `1 lesson →` (1 draft)
  - **Pillar 03 · Make** — "Stocks, bonds, real estate, diversification." — `1 lesson →` (1 draft)
- Each card links to /save, /protect, /make

**(3) This week's tool — calculator preview band**
- Two-column grid: `180px 1fr`, gap 28px, stacks on mobile
- Left column: eyebrow `This week's tool` / serif 22px `Compound interest, <em>felt</em>.` / sans 12px muted `Three inputs, one number, thirty years on a chart.`
- Right column: a *static, non-interactive miniature* of the compound interest calculator — three labeled values (`Monthly ₹5,000` / `Years 30` / `Rate 12%`) inside a top + bottom 0.5px ink band, the result sentence (`You end with <Number style="oxblood, 500">₹1.76 Cr</Number>.`), and a small SVG growth curve
- The whole right column is a link to `/tools/compound-interest`

**(4) Latest writing**
- Eyebrow: `Latest writing`
- Vertical list of article rows, each with top + bottom 0.5px rules (collapsing borders so adjacent rows share a single rule)
- Row structure: serif 17px title + sans 12px muted excerpt on the left / mono 11px muted `Pillar · X min` (or `Pillar · soon` for drafts) on the right
- Drafts: title in muted color, row not clickable
- Source: pull from `lib/content.ts`, sorted by date desc, capped at 6

### Pillar pages `/save`, `/protect`, `/make`

- Eyebrow: `Pillar 0X`
- H1: pillar name in serif 40px
- Framing paragraph (provided below in Content seed)
- Article list (same row pattern as homepage Latest, filtered to that pillar)
- No comments here

### Article page `/[pillar]/[slug]`

- Eyebrow: `Pillar 0X · Pillar Name · Lesson 0Y` — mono oxblood, letter-spacing 0.08em
- H1: article title (serif 36–40px, max-width 640px, left-aligned)
- Meta row below: read time + date (mono 11px muted)
- Article body in `<Prose>` component, max-width 640px
- Inline calculators render full-width within the article measure inside `<CalculatorShell>` (top + bottom 0.5px ink rules)
- Article ends with: 0.5px rule, `Discussion` eyebrow, `<Comments />` (Giscus)

For drafts (`draft: true` in frontmatter): render a "Coming soon" page with title + excerpt only. No body, no calculator, no comments.

### `/tools` index

- H1: `Tools`
- Framing: "Calculators that turn the lessons into your own numbers. Each links back to the article that explains it."
- Grid of tool cards (one for now): card with serif title `Compound interest`, 12px muted description `How a small monthly amount becomes a large lifetime amount`, mono `Open →` link

### `/tools/compound-interest`

- Eyebrow: `Calculator`
- H1: `Compound interest` (serif 40px)
- ~80-word intro paragraph explaining what the calculator does
- The full interactive `<CompoundInterest />` component
- Footer link: `Read the full lesson → /save/compound-interest`

### `/about`

Use the verbatim content in section 11 below. Render in `<Prose>`. Comments at the bottom.

---

## 7. Components

### `<Header />`, `<Footer />`
As specified above.

### `<Prose>`
Wrapper that applies article typography: serif h1/h2/h3, Inter body 16/1.65, oxblood inline links underlined on hover, generous spacing (1.25rem between paragraphs, 2.5rem above h2, 1.5rem above h3), `<em>` italicized in serif, `<blockquote>` indented with 0.5px left rule. Max-width 640px, centered.

### `<Number>{value}</Number>`
Span applying mono + tabular figures. Use for **every** number rendered to the screen. Optional props: `accent` (renders in oxblood), `weight` (400 or 500).

### `<ArticleRow>` and `<PillarCard>`
Reusable. Props for title, excerpt, pillar, readTime/status, href.

### `<CalculatorShell>`
Visual frame for inline calculators inside articles. Top + bottom 0.5px ink-strong rules, 18px vertical padding, full width within article measure. Children render inside. Above children: an eyebrow row `Calculator · {label}` in mono 11px muted, letter-spacing 0.08em.

### `<CompoundInterest />` — *the most important component*

Build this carefully. It's the wedge.

**State:**
- `monthly` — slider, 1000 to 100000, step 500, default 5000
- `years` — slider, 1 to 50, step 1, default 30
- `rate` — slider, 1 to 20, step 0.5, default 12

**Math:**
Future value of a series of monthly contributions, compounded monthly:
```
FV = monthly × ( ((1 + r/12)^(years*12) - 1) / (r/12) )
```
where `r` is the annual rate as decimal (12 → 0.12).

Also compute:
- `contributed` = monthly × 12 × years
- `interest` = FV - contributed
- A series of `[year, valueAtYearEnd]` points for the chart, year 0 through year `years`.

**Output (in this order):**

1. Three slider rows, stacked. Each row: label + current value (mono) + slider + min/max hints (mono 10px muted). Values update live.
2. Result sentence in serif 18px:
   > At <Number>₹5,000</Number> a month for <Number>30</Number> years at <Number>12%</Number>, you end with <Number accent weight="500">₹1.76 Cr</Number>.
3. Subtle breakdown line in mono 11px muted: `You contributed ₹X,XX,XXX. Interest did the rest: ₹Y,YY,YYY.`
4. Recharts `<LineChart>`: oxblood line (1.5px), no axes labels, no legend, no gridlines, thin baseline rule, start/end year labels in mono 10px muted underneath. Smooth curve. Subtle 150ms transition on data change.

**Number formatting (Indian numbering system):**
- ≥ 1 crore: `₹X.XX Cr` (2 decimal places)
- ≥ 1 lakh: `₹XX.X L` (1 decimal place)
- < 1 lakh: `₹X,XX,XXX` (Indian comma grouping: lakhs/thousands)
- All `Math.round` or `.toFixed` — no float artifacts ever rendered

**Two contexts:**
- Inline in article — wrapped in `<CalculatorShell>`, full width within 640px article measure
- Standalone at `/tools/compound-interest` — same component, can be slightly larger

### `<Comments />` (Giscus wrapper)

Wrap `@giscus/react`. Pull config from environment:
- `NEXT_PUBLIC_GISCUS_REPO`
- `NEXT_PUBLIC_GISCUS_REPO_ID`
- `NEXT_PUBLIC_GISCUS_CATEGORY`
- `NEXT_PUBLIC_GISCUS_CATEGORY_ID`

Config:
- mapping: `pathname`
- reactionsEnabled: `true`
- emitMetadata: `false`
- inputPosition: `top`
- theme: `light`
- lang: `en`

Render after a 0.5px rule on every article page and on `/about`. Above the embed, an eyebrow: `Discussion`.

If env vars are missing, render a small muted message: `Comments will appear here once Giscus is configured.` — don't crash.

---

## 8. Comments setup (post-build, document in README)

After the site is built, the user must complete this setup. Include verbatim in `README.md`:

1. Push the repo to a public GitHub repository named `moneywise-hub`.
2. In repo settings, enable **Discussions**.
3. Install the **Giscus** GitHub App (https://github.com/apps/giscus) on the repo.
4. Visit https://giscus.app, fill in `username/moneywise-hub`, choose `Discussion title contains page pathname` mapping, choose a category (e.g. "Comments" — create if needed), and copy the four config values shown.
5. Add to Vercel environment variables (and `.env.local` for local dev):
   ```
   NEXT_PUBLIC_GISCUS_REPO=username/moneywise-hub
   NEXT_PUBLIC_GISCUS_REPO_ID=...
   NEXT_PUBLIC_GISCUS_CATEGORY=Comments
   NEXT_PUBLIC_GISCUS_CATEGORY_ID=...
   ```
6. Redeploy.

Comments will then appear under every article and on `/about`.

---

## 9. SEO and metadata

- Per-page `<title>` and `<meta description>` (article frontmatter feeds this on article pages)
- `app/sitemap.ts` generated from MDX files
- `app/robots.ts` allowing all
- `app/opengraph-image.tsx` — default OG card: paper background, oxblood "Moneywise Hub" wordmark in serif, tagline below
- Per-article OG inheriting site default with article title appended
- `<link rel="canonical">` per page
- Favicon: a single serif "M" on paper, generated as `app/icon.tsx`

---

## 10. Pillar landing copy (use verbatim)

`/save`:
> ### Save more.
>
> The first pillar is about the gap between what comes in and what goes out, and what compound interest does to that gap over thirty years. Compounding, expense analysis, the 100+ saving strategies the course covers, and the psychology of why most people save less than they think.

`/protect`:
> ### Protect more.
>
> Defense before offense. Tax strategy, insurance, wills and estate planning, credit and debt mechanics, and the organizational systems that quietly compound over decades.

`/make`:
> ### Make more.
>
> Building wealth on top of a stable base. Investment foundations, stock valuation, index funds, bonds, real estate and REITs, and how to build a model portfolio that survives bad years.

---

## 11. About page content (use verbatim)

```mdx
# About Moneywise Hub

I took the *Complete Personal Finance Course* on Udemy in early 2026 and realised I wanted to do something more than nod along and forget it. So I'm rebuilding what I learned, in public, here.

This is a learning journal, not a publication. I'm not a financial advisor, I don't manage anyone's money, and I won't tell you what to buy or sell. What I will do is take what the course taught — clearly, faithfully — and turn each idea into something you can not just read, but *use*: a paragraph followed by a calculator, a concept followed by a chart, a strategy followed by a sentence rendered in your own numbers.

## The three pillars

The course is structured around three pillars. So is this site.

**Pillar 01 — Save more.** Compound interest, expense analysis, the 100+ saving strategies, and the psychology of why most people get this wrong. Defense begins here.

**Pillar 02 — Protect more.** Tax strategy, insurance, wills and estate planning, credit and debt mechanics, and the organisational systems that quietly compound over decades.

**Pillar 03 — Make more.** Investment foundations, stock valuation, index funds, bonds, real estate and REITs, and how to build a model portfolio that survives bad years.

Each pillar fills out one essay at a time. The lesson counter on the homepage ticks up when I publish.

## How this is different

Most personal finance sites are either content farms — ten thousand articles, no soul — or tool sites — calculators with no context. This is neither. Every essay here ends with, or is interrupted by, a calculator that runs the lesson on your own numbers. A two-thousand-word piece on compounding is fine. A two-thousand-word piece that makes you type your monthly savings and shows you the ₹1.76 Cr at the end is the version you remember.

That's the wedge. **Prose that computes.**

## What's coming

This site grows in three phases.

**Phase 01 — what you're looking at.** Course-faithful essays, inline calculators, a small library of standalone tools. Goal: complete coverage of the course, one essay at a time.

**Phase 02 — your numbers, saved.** A private dashboard where the calculators stop being one-offs and become a system: net worth tracker, debt simulator, expense classifier, projections. The site stops being something you read and starts being something you use.

**Phase 03 — India-native.** The course is American. I'm not. Eventually the calculators rebuild themselves around PPF, EPF, NPS, ELSS, Section 80C, and Indian tax slabs. The principles port; the instruments don't.

## A note on what I'm not

I'm not an advisor, not a CFA, not a CFP. I'm someone who took a course and is sharing the work of digesting it. Read everything here as one person's notes, not as personalised advice. When the stakes get real — taxes, estate planning, anything that touches a lawyer or a CA — go talk to a professional. This site is for thinking, not for transacting.

## Talk back

Every essay ends with a comments section. If you spot an error, push back on a take, or want to argue a point — that's the best part of learning in public. Disagreement makes the next essay better.

— Built and maintained from Shimla, India.
```

---

## 12. Seed article (use verbatim — `content/save/compound-interest.mdx`)

Frontmatter:

```yaml
---
title: The amazing power of compound interest
excerpt: Why time, not discipline, is the real lever.
pillar: save
pillarLabel: Save
lesson: 1
readTime: 8
date: 2026-04-27
draft: false
---
```

Body:

```mdx
import { CompoundInterest } from '@/components/calculators/CompoundInterest';

Most people think saving is about discipline. It isn't. It's about *time*. The single most counterintuitive idea in personal finance is that the rupee you save at twenty-five does more work than the ten you save at fifty-five — not because of you, but because of compounding.

Compounding is interest earned on interest already earned. Year one, your principal earns a return. Year two, both your principal *and* last year's return earn a return. Year three, all three layers earn. By year thirty, the return-on-returns dwarfs the original contributions. The money you put in stops being the main thing. The time it spent inside is.

This is why the course opens with this idea, and why every other pillar — saving harder, protecting what you have, investing — is downstream of it. Without compounding, those efforts are linear. With it, they're exponential.

## Run the numbers on yourself

Don't take this on faith. Type your own monthly contribution, your time horizon, and a return rate you find believable. Watch what happens.

<CompoundInterest />

The result sentence above is the entire course in one line. Most of the final number is not money you put in — it's interest on interest on interest, work being done by money you've already earned, while you sleep.

## The asymmetry of starting young

Run the calculator twice. First with twenty-five years and ₹5,000 a month. Then with fifteen years and ₹10,000 a month. The total contribution is identical: fifteen lakh in each case. But the first ends roughly twice as large as the second.

That's not a math trick. It's the asymmetry the entire field is built on. The dollar (or rupee) at twenty-five has more *time* than the dollar at forty-five — and time is the only ingredient compounding actually needs. Salary at forty-five matters less than starting at twenty-five.

## What rate should you actually use

The example uses 12%. That number isn't arbitrary — it's roughly the long-run average annual return of a broad equity index, before inflation, in most major markets over multi-decade horizons. Real returns (after inflation) are closer to 7%. Bond-heavy portfolios run lower. Cash in a savings account runs lower still — sometimes below inflation, which is to say negative in real terms.

The course's framing is to **pick a rate you'd actually be invested at**, not the one that produces the prettiest number. If your money is sitting in a 4% savings account, run the calculator at 4%. The exponential curve is still there, just shallower. The lesson is the same: start now, leave it alone.

## The discipline that actually matters

If discipline isn't the lever, what is? Two things, in this order.

**Start.** The hardest day to begin is today. Tomorrow it will be one day harder. The single highest-leverage action in personal finance is opening the account and making the first contribution — the amount almost doesn't matter at first.

**Don't interrupt.** The compounding curve only works if it isn't reset. Every withdrawal, every panic sale, every "I'll just pause for six months" lops off the tail of the curve, where most of the value lives. The tail is where the asymmetry pays off. Cutting it short is the only way to lose at this game.

That's the whole lesson. Save what you can, start when you can, leave it alone. The math does the rest.

---

*Pillar 01, lesson 01 of an ongoing series. Next up: where does your money actually go?*
```

---

## 13. Stub articles (drafts — frontmatter only, no body)

Create these three files. They appear greyed out in the homepage Latest list and route to a "Coming soon" page when clicked.

`content/save/income-statement.mdx`:
```yaml
---
title: Where does your money actually go?
excerpt: A first pass at the income statement of your life.
pillar: save
pillarLabel: Save
lesson: 2
date: 2026-05-04
draft: true
---
```

`content/protect/emergency-fund.mdx`:
```yaml
---
title: Why an emergency fund beats an investment
excerpt: The math of asymmetric outcomes when life breaks.
pillar: protect
pillarLabel: Protect
lesson: 1
date: 2026-05-11
draft: true
---
```

`content/make/index-funds.mdx`:
```yaml
---
title: Index funds and the four crucial rules
excerpt: The course's framework for stock investing, in plain English.
pillar: make
pillarLabel: Make
lesson: 1
date: 2026-05-18
draft: true
---
```

---

## 14. Quality bar — acceptance checklist

Build like a senior designer is reviewing it. Every box must be checked before "done":

- [ ] Lighthouse 95+ on Performance, Accessibility, Best Practices, SEO (mobile and desktop)
- [ ] No layout shift on font load (next/font, `display: swap`, font-display strategy correct)
- [ ] All numbers tabular (`font-feature-settings: "tnum"`)
- [ ] All numbers properly formatted — no `0.30000000000000004`, no `7.700000000000001`. Every displayed value goes through `Math.round`, `.toFixed(n)`, or `Intl.NumberFormat`.
- [ ] All decorative borders 0.5px exactly
- [ ] Mobile-responsive at 375px, 768px, 1024px+. Pillar cards stack on mobile. Hero scales gracefully. Calculator sliders remain thumb-usable on touch.
- [ ] Semantic HTML (`<article>`, `<nav>`, `<main>`, headings in correct order)
- [ ] Visible focus states on every interactive element — 2px oxblood ring, 2px offset
- [ ] Keyboard navigable end-to-end (sliders, links, comments)
- [ ] No console errors, no React hydration warnings
- [ ] `<title>` and `<meta name="description">` per page
- [ ] sitemap.xml and robots.txt generated
- [ ] OG image renders at /opengraph-image
- [ ] Favicon set
- [ ] README.md documents: dev setup, content authoring (how to add a new MDX article), Giscus setup, Vercel deploy
- [ ] `.env.local.example` lists all required env vars
- [ ] Builds clean: `npm run build` produces zero errors and zero warnings
- [ ] `npm install && npm run dev` works on a fresh clone

---

## 15. Hard rules — don't do any of this

- No newsletter signup form
- No popups of any kind
- No social share buttons
- No "related articles" sections
- No author bio cards
- No testimonials
- No analytics scripts beyond optionally Vercel Analytics or Plausible (single line)
- No tags, categories, or search bar
- No dark mode
- No carousels, accordions, or tabs
- No icons inside body copy or buttons
- No emojis anywhere on the site
- No hero images, no article thumbnails, no stock illustrations
- No third-party UI libraries beyond what's listed in section 2 (no shadcn, no radix, no headlessui — Tailwind primitives only)

---

## 16. Done means

A reviewer can:

1. Clone the repo
2. Run `npm install && npm run dev`
3. See every page in the IA loading without errors
4. Use the compound interest calculator on `/`, `/tools/compound-interest`, and inside the seed article — getting correct, beautifully formatted Indian-numbering-system results
5. Read the `/about` page exactly as written above
6. See drafts greyed in the Latest list with "Coming soon" pages when clicked
7. Follow the README to enable Giscus comments in under five minutes
8. Deploy to Vercel with one click and have the site work on themoneywisehub.com

If all eight are true, you're done. Ship it.
