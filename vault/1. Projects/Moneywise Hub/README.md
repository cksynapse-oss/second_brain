# Moneywise Hub

A personal finance learning journal built with Next.js, MDX, and Tailwind CSS.

## Setup

1. Clone the repository
2. Run `npm install`
3. Copy `.env.local.example` to `.env.local`
4. Run `npm run dev`

## Content Authoring

To add a new article:
1. Create a `.mdx` file in `content/[pillar]/[slug].mdx`
2. Add frontmatter:
```yaml
---
title: Your Title
excerpt: A short summary
pillar: save
pillarLabel: Save
lesson: 3
readTime: 5
date: YYYY-MM-DD
draft: false
---
```
3. Write your content using standard markdown or MDX components like `<CompoundInterest />` inside `<CalculatorShell>`.

## Giscus Comments Setup

After the site is built, the user must complete this setup:
1. Push the repo to a public GitHub repository named `moneywise-hub`.
2. In repo settings, enable Discussions.
3. Install the Giscus GitHub App (https://github.com/apps/giscus) on the repo.
4. Visit https://giscus.app, fill in username/moneywise-hub, choose `Discussion title contains page pathname` mapping, choose a category (e.g. "Comments" — create if needed), and copy the four config values shown.
5. Add to Vercel environment variables (and `.env.local` for local dev):
   NEXT_PUBLIC_GISCUS_REPO=username/moneywise-hub
   NEXT_PUBLIC_GISCUS_REPO_ID=...
   NEXT_PUBLIC_GISCUS_CATEGORY=Comments
   NEXT_PUBLIC_GISCUS_CATEGORY_ID=...
6. Redeploy.

## Vercel Deploy

Deploy directly to Vercel by importing your GitHub repository. The app is fully static-friendly and works on the free tier. No extra config required.
