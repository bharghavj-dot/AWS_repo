# 📐 System Architecture — Virale

## Overview

Virale is built on a **fully serverless AWS architecture** designed for maximum scalability, minimal operational overhead, and cost efficiency — perfect for a hackathon-to-production pipeline. The architecture follows a decoupled, event-driven pattern with clear separation between frontend, API, compute, data, and AI layers.

---

## High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        USERS (India)                             │
│                    Desktop / Mobile / Tablet                     │
└───────────────────────────┬──────────────────────────────────────┘
                            │ HTTPS
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│                    CLOUDFRONT CDN (Edge)                          │
│              Global Distribution · Gzip · SSL/TLS                │
│                 Edge Locations Worldwide                          │
└───────────┬───────────────────────────────────┬──────────────────┘
            │ Static Assets                     │ API Requests
            ▼                                   ▼
┌───────────────────┐              ┌────────────────────────────────┐
│    AMAZON S3      │              │      API GATEWAY (REST)       │
│  Static Hosting   │              │   /auth  /campaigns  /trends  │
│  React Build      │              │   /influencers  /content      │
│  Fallback Data    │              │   /analytics                  │
└───────────────────┘              │   + Cognito Authorizer        │
                                   └──────────────┬────────────────┘
                                                  │
                                   ┌──────────────┼────────────────┐
                                   │        AWS LAMBDA             │
                                   │  ┌──────────────────────┐     │
                                   │  │ virale-auth          │     │
                                   │  │ virale-campaigns     │     │
                                   │  │ virale-trends        │     │
                                   │  │ virale-influencers   │     │
                                   │  │ virale-content       │     │
                                   │  │ virale-analytics     │     │
                                   │  └──────────────────────┘     │
                                   └──┬────────────┬───────────┬───┘
                                      │            │           │
                          ┌───────────┘    ┌───────┘     ┌─────┘
                          ▼                ▼             ▼
                  ┌──────────────┐ ┌─────────────┐ ┌──────────────┐
                  │  DynamoDB    │ │ ElastiCache │ │ AWS Bedrock  │
                  │  5 Tables    │ │   (Redis)   │ │ Claude 3.5   │
                  │  with GSIs   │ │  Sessions   │ │ Titan Embed. │
                  └──────────────┘ └─────────────┘ └──────────────┘
```

---

## Layer Breakdown

### 1. Presentation Layer (Frontend)

| Component | Technology | Purpose |
|-----------|-----------|---------|
| UI Framework | React 18+ | Component-based UI with hooks |
| Build Tool | Vite | Fast builds, code splitting, HMR |
| Routing | React Router v6 | Client-side navigation |
| State Management | React Context + TanStack Query | Global state + server state caching |
| Styling | CSS Modules + CSS3 | Scoped, maintainable styles |
| Icons | Lucide React | Consistent icon library |
| Charts | Recharts | Data visualization |

**Key Principles:**
- Mobile-first responsive design (works on 3G)
- Code splitting via `React.lazy()` for routes
- Progressive enhancement
- Silent fallback with pre-loaded JSON data
- `React.memo` for expensive components

### 2. CDN & Hosting Layer

| Service | Configuration | Purpose |
|---------|---------------|---------|
| **S3** | Static website hosting, versioned | Hosts React build output |
| **CloudFront** | Global distribution, HTTPS, gzip | Edge caching, SSL termination |
| **Route 53** | DNS management | Domain routing to CloudFront |

**CloudFront Behavior:**
- Default root: `index.html`
- Error page: `index.html` (for SPA client-side routing)
- Cache policy: 24h for static assets, 0 for `index.html`
- Gzip + Brotli compression enabled
- Edge locations across all major regions

### 3. API Layer

| Service | Configuration | Purpose |
|---------|---------------|---------|
| **API Gateway** | REST API, regional | Request routing & validation |
| **Cognito Authorizer** | JWT validation | Protects all non-public endpoints |

**Endpoints:** 6 resource groups (`/auth`, `/campaigns`, `/trends`, `/influencers`, `/content`, `/analytics`) with 20+ operations.

### 4. Compute Layer

| Lambda Function | Trigger | Resources Accessed |
|----------------|---------|-------------------|
| `virale-auth` | API Gateway | Cognito, DynamoDB, ElastiCache |
| `virale-campaigns` | API Gateway | DynamoDB |
| `virale-trends` | API Gateway | DynamoDB, ElastiCache, Bedrock Titan |
| `virale-influencers` | API Gateway | DynamoDB, ElastiCache |
| `virale-content` | API Gateway | Bedrock Claude 3.5 |
| `virale-analytics` | API Gateway | DynamoDB |

**Configuration:**
- Runtime: Python 3.12 (boto3 pre-installed)
- Handler: `lambda_function.lambda_handler`
- Memory: 256MB (default), 512MB (content/AI)
- Timeout: 30s (default), 60s (content adaptation)
- Concurrency: Unreserved (auto-scale)

### 5. Data Layer

| Service | Tables | Purpose |
|---------|--------|---------|
| **DynamoDB** | 5 tables with GSIs | Primary data store |
| **S3** | Media bucket | Image/video asset storage |
| **ElastiCache** | Redis cluster | Session & API response caching |

### 6. AI/ML Layer

| Service | Model | Purpose |
|---------|-------|---------|
| **Bedrock** | Claude 3.5 Sonnet | Content generation & localization |
| **Bedrock** | Titan Embeddings | Trend-brand alignment scoring |

### 7. Security Layer

| Service | Purpose |
|---------|---------|
| **IAM** | Role-based access control for all services |
| **Cognito** | User pools, JWT tokens, MFA support |
| **CloudFront** | HTTPS enforcement, SSL certificate |
| **API Gateway** | Request throttling, WAF integration |

### 8. Monitoring Layer

| Service | Purpose |
|---------|---------|
| **CloudWatch** | Logs, metrics, custom alarms |
| **X-Ray** | Distributed request tracing |
| **Cost Explorer** | Budget tracking & alerts |

---

## Data Flow Diagrams

### User Authentication Flow

```
User → CloudFront → S3 (Login Page)
  │
  ├─ POST /auth/login → API Gateway → Cognito Authorizer
  │                                        │
  │                   virale-auth Lambda ◄──┘
  │                        │
  │                   Cognito User Pool
  │                        │
  │                   Returns JWT Tokens
  │                        │
  └─── Stores tokens in localStorage
       Redirects to /dashboard
```

### Campaign Creation Flow

```
User fills wizard steps 1–5
  │
  ├─ Step 1: Budget & Goals    → Local state
  ├─ Step 2: Target State     → Local state (dropdown)
  ├─ Step 3: Content           → POST /content/adapt → Bedrock Claude 3.5
  ├─ Step 4: Influencer Select → GET /influencers/recommended → DynamoDB
  └─ Step 5: Review & Launch   → POST /campaigns → DynamoDB
                                    │
                                    └─ Redirects to /campaigns/:id
```

### Silent Fallback Flow

```
API Request → API Gateway → Lambda → DynamoDB
    │                                    │
    │              ┌─ Success ───────────┘
    │              │
    ├── Response ◄─┤
    │              │
    │              └─ Failure (after 2 retries + 5s timeout)
    │                     │
    │                     ▼
    │              Load fallback JSON from /public/data/
    │              (User sees no error — seamless experience)
    │
    └── Queue mutation for sync when backend recovers
```

---

## Cross-Cutting Concerns

### Caching Strategy

| Layer | Mechanism | TTL |
|-------|-----------|-----|
| Browser | TanStack Query | 5 min stale, 10 min cache |
| CDN | CloudFront | 24h (assets), 0 (HTML) |
| API | ElastiCache Redis | 5 min (trends/influencers) |
| AI | ElastiCache Redis | 1h (content adaptations) |

### Error Handling Strategy

```
Component Error → React Error Boundary → Fallback UI
API Error       → Retry (2x, exponential backoff) → Silent fallback data
Auth Error      → Token refresh attempt → Redirect to login
Lambda Error    → CloudWatch logging → Graceful error response
```

### Performance Budget

| Metric | Target |
|--------|--------|
| First Contentful Paint | < 1.5s |
| Largest Contentful Paint | < 2.5s |
| Time to Interactive | < 3.0s |
| Total Bundle Size | < 200KB (gzipped) |
| API Response Time | < 500ms (p95) |

---

## AWS Region Strategy

**Primary Region:** `us-east-1` (N. Virginia) — best Bedrock model availability and lowest cost.

**Global Reach:** CloudFront edge locations serve content from 400+ PoPs worldwide, ensuring sub-100ms latency for static assets across India. State-level content targeting covers all major Indian states including Maharashtra, Karnataka, Tamil Nadu, Delhi NCR, and more.

---

## Scalability

| Component | Scale Model |
|-----------|-------------|
| Frontend | S3 + CloudFront (infinite scale) |
| API Gateway | Auto-scales to millions of requests |
| Lambda (Python 3.12) | Auto-scales 0→1000 concurrent |
| DynamoDB | On-demand capacity (auto-scale) |
| ElastiCache | Vertical scaling as needed |

**Cost at Scale:** The serverless architecture means $0 at idle. Under typical hackathon demo load (100 concurrent users), estimated cost is **< $5/day**.
