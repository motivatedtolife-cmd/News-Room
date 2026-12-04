# NeuralBrief

An editorial-style AI and technology news digest.

## Architecture
- Static HTML/CSS/JS website, deployable as a free Render Static Site.
- GitHub Actions runs every six hours and can also be started manually.
- A Python standard-library RSS collector fetches public publisher feeds, removes duplicate entries, keeps short feed excerpts and source links, and writes `data/stories.json`.
- Render auto-deploys when GitHub commits a new edition.

## Editorial limitations
The pipeline performs automated feed parsing, duplicate filtering and basic field checks. It does not provide human fact-checking or generative rewriting. Feed availability and publisher terms can change. The site links to original reporting and does not intentionally republish full articles. Review source licensing/terms before adding feeds.

## Deployment
Render Static Site:
- Repository: `motivatedtolife-cmd/News-Room`
- Branch: `main`
- Build command: `echo "Static HTML site"`
- Publish directory: `.`
- Auto-deploy: enabled

## Free-tier note
GitHub Actions and Render have usage limits and policies that can change. This project is designed to avoid paid APIs and databases, but zero-cost availability is not guaranteed indefinitely.

## Before monetisation
Add a real contact address, verify all policy pages, provide original editorial value and review current AdSense eligibility requirements. Approval and earnings are not guaranteed. A free hosting subdomain may not be suitable for every advertising programme.

<!-- Render auto-deploy connectivity test: 2026-12-05 00:38 IST -->
