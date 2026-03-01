<p align="center">
  <img src="https://img.shields.io/badge/Virale-Go%20Viral%20with%20Bharat%20Brands-3B82F6?style=for-the-badge&logoColor=white" alt="Virale Banner"/>
</p>

<h1 align="center">🚀 Virale — Global Marketing Platform for Bharat Brands</h1>

<p align="center">
  <img src="https://img.shields.io/badge/AWS-Serverless-FF9900?style=flat-square&logo=amazonaws" />
  <img src="https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react" />
  <img src="https://img.shields.io/badge/Vite-5+-646CFF?style=flat-square&logo=vite" />
  <img src="https://img.shields.io/badge/DynamoDB-NoSQL-4053D6?style=flat-square&logo=amazondynamodb" />
  <img src="https://img.shields.io/badge/Bedrock-AI%20Powered-232F3E?style=flat-square&logo=amazonaws" />
  <img src="https://img.shields.io/badge/Hackathon-24hr%20Build-EF4444?style=flat-square" />
</p>

---

## 🎯 What is Virale?

**Virale** is a production-ready, AI-powered global marketing platform built for **Bharat (Indian) brands** looking to go viral in international markets. It combines **real-time trend detection**, **AI-driven content localization**, and **budget-matched influencer discovery** — all on a blazing-fast, mobile-first interface optimized to work on 3G networks.

> **"Go Viral with Bharat Brands"** — Connect with trending opportunities and influencers across India's 28+ states.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🎛️ **Budget-Driven Campaigns** | Intuitive slider (₹5K–₹5L) with real-time recommendations |
| 📈 **Trend Matching** | AI-powered trend discovery with brand alignment scoring |
| 🤖 **Content Localization** | AWS Bedrock (Claude 3.5 Sonnet) adapts content for target markets |
| 👥 **Influencer Marketplace** | Budget-matched influencer recommendations with comparison tools |
| 📊 **Real-time Analytics** | Interactive dashboards with reach, engagement & ROI tracking |
| 🔐 **Secure Authentication** | AWS Cognito with JWT token management |
| 🌐 **Global CDN** | CloudFront distribution for sub-second load times worldwide |
| 🛡️ **Silent Fallback** | Seamless offline experience — users never see errors |

---

## 🏗️ Tech Stack

```
┌─────────────────────────────────────────────────────┐
│  FRONTEND          │  BACKEND           │  AI/ML    │
│  ─────────         │  ─────────         │  ─────    │
│  React 18+         │  AWS Lambda        │  Bedrock  │
│  Vite              │  API Gateway       │  Claude   │
│  React Router v6   │  Python 3.12      │  3.5      │
│  TanStack Query    │  boto3 + DynamoDB  │  Titan    │
│  CSS Modules       │  Cognito           │  Embed.   │
│  Recharts          │  ElastiCache       │           │
│  Lucide Icons      │  CloudWatch        │           │
├─────────────────────────────────────────────────────┤
│  HOSTING: S3 + CloudFront CDN + Route 53            │
└─────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- **Node.js** 20.x or later (frontend)
- **Python** 3.12 (backend Lambda functions)
- **AWS CLI** v2 configured with credentials
- **AWS Account** with access to Lambda, DynamoDB, Bedrock, Cognito, S3, CloudFront

### Local Development

```bash
# 1. Clone the repository
git clone https://github.com/your-team/virale.git
cd virale

# 2. Install frontend dependencies
npm install

# 3. Create environment file
cp .env.example .env
# Fill in your AWS configuration values

# 4. Start frontend dev server
npm run dev

# App runs at http://localhost:5173
```

### Environment Variables

```env
VITE_API_URL=https://api.virale.app/v1
VITE_COGNITO_USER_POOL_ID=us-east-1_XXXXXXX
VITE_COGNITO_CLIENT_ID=your-client-id
VITE_REGION=us-east-1
```

### Build for Production

```bash
npm run build    # Outputs to dist/
npm run preview  # Preview production build locally
```

---

## 📁 Project Structure

```
virale/
├── public/data/              # Fallback JSON data for offline resilience
├── src/                      # React frontend (Vite)
│   ├── components/
│   │   ├── layout/           # Navigation, Header, Footer
│   │   ├── common/           # BudgetSlider, TrendCard, InfluencerCard, etc.
│   │   └── wizard/           # Multi-step campaign creation wizard
│   ├── pages/                # Route-level page components
│   ├── hooks/                # Custom React hooks (useAuth, useTrends, etc.)
│   ├── services/             # API client with silent fallback
│   ├── context/              # React Context providers (Auth, Campaign, Theme)
│   ├── utils/                # Formatters, validators, constants
│   └── styles/               # Global CSS, variables, CSS Modules
├── lambda/                   # AWS Lambda functions (Python 3.12)
│   ├── shared/               # Shared utilities (response, db, cache)
│   ├── virale_auth/          # Authentication handler
│   ├── virale_campaigns/     # Campaign CRUD handler
│   ├── virale_trends/        # Trends handler
│   ├── virale_influencers/   # Influencers handler
│   ├── virale_content/       # AI content adaptation (Bedrock)
│   ├── virale_analytics/     # Analytics handler
│   └── deploy.sh             # One-command Lambda deploy
├── infrastructure/           # CloudFormation / SAM templates
├── requirements.md           # Detailed requirements document
├── design.md                 # Comprehensive design document
└── README.md                 # ← You are here
```

---

## 📄 Documentation Index

| Document | Description |
|----------|-------------|
| [📐 Architecture](ARCHITECTURE.md) | System architecture, AWS services, data flow diagrams |
| [☁️ AWS Deployment](AWS_DEPLOYMENT.md) | Step-by-step deployment guide for all AWS services |
| [⚛️ Frontend](FRONTEND.md) | React components, routing, state management |
| [⚙️ Backend](BACKEND.md) | Lambda functions, API Gateway endpoints, error handling |
| [🗄️ Database](DATABASE.md) | DynamoDB schema design, GSIs, data management |
| [🤖 AI Integration](AI_INTEGRATION.md) | AWS Bedrock, content adaptation, alignment scoring |
| [🎨 UI/UX Design](UI_UX_DESIGN.md) | Visual design system, color palette, components |
| [🧪 Testing](TESTING.md) | Testing strategy, property-based tests, CI/CD |
| [⏰ Hackathon Timeline](HACKATHON_TIMELINE.md) | 24-hour execution plan and milestones |

---

## 🌐 Application Pages

| Page | Route | Status |
|------|-------|--------|
| Landing | `/` | 🟢 Core |
| Login / Register | `/login`, `/register` | 🟢 Core |
| Dashboard | `/dashboard` | 🟢 Core |
| Create Campaign | `/campaigns/create` | 🟢 Core |
| Campaign Details | `/campaigns/:id` | 🟢 Core |
| Trends Explorer | `/trends` | 🟢 Core |
| Influencer Marketplace | `/influencers` | 🟢 Core |
| Analytics | `/analytics` | 🟢 Core |

---

## ☁️ AWS Services Used

| Service | Purpose | Cost Tier |
|---------|---------|-----------|
| **S3** | Static hosting | Free tier eligible |
| **CloudFront** | Global CDN | Free tier: 1TB/month |
| **Lambda** | Serverless compute | Free tier: 1M requests/month |
| **API Gateway** | REST API | Free tier: 1M calls/month |
| **DynamoDB** | NoSQL database | Free tier: 25GB storage |
| **Cognito** | Authentication | Free tier: 50K MAU |
| **Bedrock** | AI models | Pay-per-use |
| **CloudWatch** | Monitoring | Free tier: basic metrics |
| **ElastiCache** | Redis caching | t3.micro eligible |

---

## 👥 Team

| Role | Responsibilities |
|------|-----------------|
| **Frontend Lead** | React UI, components, responsive design |
| **Backend Lead** | Lambda functions, API Gateway, DynamoDB |
| **AI/ML Engineer** | Bedrock integration, content adaptation |
| **DevOps** | AWS deployment, CI/CD, monitoring |

---

## 📜 License

Built with ❤️ for the hackathon. All rights reserved.

---

<p align="center">
  <strong>Powered by AWS</strong> ☁️
  <br/>
  <sub>Built in 24 hours 🏆</sub>
</p>
