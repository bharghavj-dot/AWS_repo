# ⏰ Hackathon Timeline — 24-Hour Execution Plan

## Overview

This document outlines the **24-hour execution plan** for building and deploying Virale on AWS. The plan is front-loaded with critical infrastructure and core features, with polish and optimization in later hours.

> **Start Time:** T+0h  
> **Deadline:** T+24h  
> **Team Size:** 4 members

---

## Team Roles

| Role | Primary Focus | Backup |
|------|--------------|--------|
| 🎨 **Frontend Lead** | React UI, components, pages | Styling polish |
| ⚙️ **Backend Lead** | Python Lambda, API Gateway, DynamoDB | Data seeding |
| 🤖 **AI/ML Engineer** | Bedrock integration (boto3), prompts | Content fallback data |
| 🛠️ **DevOps** | AWS setup, deployment, CI/CD | Monitoring |

---

## Phase 1: Foundation (T+0h → T+4h)

### Hour 0–1: Project Setup & AWS Infrastructure

| Task | Owner | Duration |
|------|-------|----------|
| Init Vite + React project, install dependencies | Frontend | 30 min |
| Set up Python Lambda project structure + shared layer | Backend | 30 min |
| Create Cognito User Pool + App Client | DevOps | 20 min |
| Create all 5 DynamoDB tables + GSIs | Backend | 30 min |
| Request Bedrock model access (Claude 3.5 + Titan) | AI/ML | 10 min |
| Set up Git repo, branch strategy | DevOps | 10 min |

**Milestone ✅:** Project scaffolded, AWS resources provisioned.

### Hour 1–2: Core Infrastructure

| Task | Owner | Duration |
|------|-------|----------|
| Create S3 bucket + static hosting config | DevOps | 20 min |
| Create IAM Lambda role with policies | DevOps | 20 min |
| Set up API Gateway REST API + Cognito authorizer | Backend | 30 min |
| Create CSS design system (variables, global styles) | Frontend | 30 min |
| Deploy shared Lambda Layer (response.py, db.py) | Backend | 20 min |
| Set up `.env` with all AWS config values | DevOps | 10 min |

**Milestone ✅:** CI/CD pipeline working, CSS design tokens defined.

### Hour 2–4: Authentication & Navigation

| Task | Owner | Duration |
|------|-------|----------|
| Deploy `virale-auth` Lambda (Python — login/signup/logout) | Backend | 60 min |
| Build Navigation component (desktop + mobile) | Frontend | 45 min |
| Build Header + Footer components | Frontend | 30 min |
| Set up React Router with all routes | Frontend | 30 min |
| Implement AuthContext + useAuth hook | Frontend | 30 min |
| Build Login + Register pages | Frontend | 30 min |
| Create ProtectedRoute component | Frontend | 15 min |

**Milestone ✅:** Users can sign up, log in, and navigate between pages.

---

## Phase 2: Core Features (T+4h → T+12h)

### Hour 4–6: Dashboard & Campaign CRUD

| Task | Owner | Duration |
|------|-------|----------|
| Deploy `virale-campaigns` Lambda (Python CRUD + boto3) | Backend | 60 min |
| Build Dashboard page (metrics, campaign list) | Frontend | 60 min |
| Build Campaign Details page | Frontend | 45 min |
| Seed DynamoDB with sample campaign data | Backend | 30 min |
| Create campaign service + useCampaigns hook | Frontend | 30 min |

**Milestone ✅:** Dashboard shows campaigns, metrics cards working.

### Hour 6–8: Campaign Creation Wizard

| Task | Owner | Duration |
|------|-------|----------|
| Build WizardStepper + progress indicator | Frontend | 30 min |
| Build Step 1: BudgetSlider + Goals | Frontend | 45 min |
| Build Step 2: State dropdown + Category dropdowns | Frontend | 30 min |
| Build Step 5: Review + Launch | Frontend | 30 min |
| Implement CampaignContext (draft state) | Frontend | 30 min |
| Connect wizard to campaigns API | Frontend | 30 min |

**Milestone ✅:** Users can create campaigns through the wizard (basic flow).

### Hour 8–10: Trends & Influencers

| Task | Owner | Duration |
|------|-------|----------|
| Deploy `virale-trends` Lambda (Python + boto3) | Backend | 45 min |
| Deploy `virale-influencers` Lambda (Python + boto3) | Backend | 45 min |
| Build TrendCard component | Frontend | 30 min |
| Build InfluencerCard component | Frontend | 30 min |
| Build Trends Explorer page with filters | Frontend | 45 min |
| Build Influencer Marketplace page | Frontend | 45 min |
| Seed trends + influencer data in DynamoDB | Backend | 30 min |

**Milestone ✅:** Trends and Influencers pages functional with real data.

### Hour 10–12: AI Integration & Content Adaptation

| Task | Owner | Duration |
|------|-------|----------|
| Deploy `virale-content` Lambda (Python + boto3 Bedrock) | AI/ML | 60 min |
| Craft & test Claude 3.5 Sonnet prompt via boto3 | AI/ML | 45 min |
| Implement Titan Embeddings alignment (cosine sim) | AI/ML | 45 min |
| Build Step 3: Content input + AI preview | Frontend | 30 min |
| Build Step 4: Influencer selection grid | Frontend | 30 min |
| Create fallback data JSON files | AI/ML | 30 min |

**Milestone ✅:** AI content adaptation working, wizard fully functional.

---

## Phase 3: Polish & Integration (T+12h → T+18h)

### Hour 12–14: Analytics & Silent Fallback

| Task | Owner | Duration |
|------|-------|----------|
| Deploy `virale-analytics` Lambda (Python) | Backend | 45 min |
| Build Analytics page with Recharts | Frontend | 60 min |
| Implement API client with silent fallback | Frontend | 45 min |
| Implement offline mutation queue | Frontend | 30 min |
| Seed analytics data in DynamoDB | Backend | 20 min |

**Milestone ✅:** Analytics working, fallback system operational.

### Hour 14–16: Responsive Design & Styling

| Task | Owner | Duration |
|------|-------|----------|
| Mobile responsive pass on all pages | Frontend | 60 min |
| Tablet responsive adjustments | Frontend | 30 min |
| Hamburger menu animation | Frontend | 20 min |
| Touch target optimization (44px min) | Frontend | 20 min |
| Loading skeleton components | Frontend | 20 min |
| Page transition animations | Frontend | 20 min |

**Milestone ✅:** App works beautifully on all device sizes.

### Hour 16–18: CloudFront & Performance

| Task | Owner | Duration |
|------|-------|----------|
| Set up CloudFront distribution | DevOps | 30 min |
| Configure custom error page for SPA routing | DevOps | 15 min |
| Enable gzip/Brotli compression | DevOps | 10 min |
| Implement React.lazy code splitting | Frontend | 30 min |
| React.memo for heavy components | Frontend | 20 min |
| Optimize CSS bundle | Frontend | 15 min |
| CloudWatch alarms for Lambda errors | DevOps | 20 min |

**Milestone ✅:** App deployed on CloudFront, sub-2s load time.

---

## Phase 4: Testing & Final Polish (T+18h → T+24h)

### Hour 18–20: Testing

| Task | Owner | Duration |
|------|-------|----------|
| Write critical property tests (Props 1-8) | All | 60 min |
| Write unit tests for core components | Frontend | 45 min |
| Integration test: full campaign creation flow | Frontend | 30 min |
| Test fallback behavior (disconnect API) | Backend | 20 min |
| Cross-browser testing (Chrome, Firefox, Safari) | Frontend | 20 min |

**Milestone ✅:** Core test suite passing, 80%+ coverage on critical paths.

### Hour 20–22: Bug Fixes & Edge Cases

| Task | Owner | Duration |
|------|-------|----------|
| Fix any bugs found during testing | All | 60 min |
| Handle edge cases (empty states, errors) | Frontend | 30 min |
| Validate form validations (all wizard steps) | Frontend | 20 min |
| Test Cognito auth edge cases | Backend | 20 min |
| Performance audit (Lighthouse) | DevOps | 15 min |

**Milestone ✅:** All bugs fixed, edge cases handled.

### Hour 22–24: Demo Prep & Final Deploy

| Task | Owner | Duration |
|------|-------|----------|
| Final production build + deploy to S3 | DevOps | 15 min |
| CloudFront cache invalidation | DevOps | 5 min |
| Prepare demo script & talking points | All | 30 min |
| Create demo user account with sample data | Backend | 15 min |
| Record backup demo video | All | 20 min |
| Final smoke test on production URL | All | 15 min |
| Documentation review and cleanup | All | 20 min |

**Milestone ✅:** App deployed, demo ready, documentation complete! 🎉

---

## Risk Mitigation

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|-----------|
| Bedrock model access delay | Low | High | Pre-created fallback data, skip AI live for demo |
| API Gateway misconfiguration | Medium | High | Test endpoints individually as built |
| DynamoDB throttling | Low | Medium | On-demand billing auto-scales |
| Build/deploy failures | Medium | Medium | Test deploys early (Hour 2) |
| Time overrun on features | High | Medium | Feature priority order; cut analytics first |
| Team member unavailable | Low | High | Cross-training; each person demos backup area |

---

## Feature Priority (If Running Out of Time)

| Priority | Feature | Cut Strategy |
|----------|---------|-------------|
| 🔴 P0 | Landing + Dashboard + Campaign Create | Never cut |
| 🔴 P0 | Cognito Auth | Never cut |
| 🔴 P0 | Silent Fallback | Never cut |
| 🟡 P1 | Trends Explorer | Use static data |
| 🟡 P1 | Influencer Marketplace | Use static data |
| 🟡 P1 | AI Content Adaptation | Use fallback only |
| 🟢 P2 | Analytics Dashboard | Show mock charts |
| 🟢 P2 | Campaign Details Page | Link to dashboard |
| 🟢 P2 | Influencer Comparison | Feature flag off |
| 🔵 P3 | ElastiCache | Skip, use TanStack Query |
| 🔵 P3 | Data Export (CSV) | Post-hackathon |
| 🔵 P3 | Route 53 Custom Domain | Use CloudFront URL |

---

## Demo Talking Points

1. **"Go Viral with Bharat Brands"** — the platform positioning
2. **Budget-first UX** — intuitive slider drives all recommendations
3. **AI-powered localization** — live demo of content adaptation
4. **Serverless architecture** — $0 at idle, infinite scale
5. **Silent fallback** — disconnect WiFi, app still works seamlessly
6. **Mobile-first** — demonstrate on phone
7. **Complete AWS stack** — 9 services working together
8. **24-hour build** — emphasize the speed of execution
