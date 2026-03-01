# 🗄️ Database Documentation — Virale

## Overview

Virale uses **Amazon DynamoDB** as its primary database — a fully managed NoSQL service with single-digit millisecond performance at any scale. The schema is designed for serverless efficiency with **on-demand billing** (pay-per-request), making it ideal for the hackathon's variable traffic patterns.

---

## Database Architecture

```
┌────────────────────────────────────────────────────┐
│                  Amazon DynamoDB                    │
│                                                    │
│  ┌──────────────┐  ┌──────────────────┐            │
│  │ virale-users │  │ virale-campaigns │            │
│  │  PK: userId  │  │  PK: userId      │            │
│  │              │  │  SK: campaignId   │            │
│  │  GSI: email  │  │  GSI: status      │            │
│  └──────────────┘  └──────────────────┘            │
│                                                    │
│  ┌──────────────┐  ┌────────────────────┐          │
│  │ virale-trends│  │ virale-influencers │          │
│  │  PK: state   │  │  PK: state         │          │
│  │  SK: trendId │  │  SK: influencerId  │          │
│  │  GSI: categ. │  │  GSI: cost, niche  │          │
│  └──────────────┘  └────────────────────┘          │
│                                                    │
│  ┌───────────────────┐                             │
│  │ virale-analytics  │                             │
│  │  PK: campaignId   │                             │
│  │  SK: date          │                             │
│  └───────────────────┘                             │
└────────────────────────────────────────────────────┘
```

---

## Table Schemas

### Table 1: `virale-users`

**Purpose:** User profiles and account data

| Attribute | Type | Key | Description |
|-----------|------|-----|-------------|
| `userId` | String (UUID) | **PK** | Unique user identifier |
| `email` | String | GSI PK | User email address |
| `name` | String | — | Display name |
| `avatarUrl` | String | — | Profile image URL |
| `createdAt` | String (ISO8601) | — | Account creation timestamp |
| `updatedAt` | String (ISO8601) | — | Last profile update |

**Global Secondary Index:**

| Index Name | Partition Key | Sort Key | Purpose |
|-----------|---------------|----------|---------|
| `email-index` | `email` | — | Lookup user by email during login |

---

### Table 2: `virale-campaigns`

**Purpose:** Campaign data with full lifecycle tracking

| Attribute | Type | Key | Description |
|-----------|------|-----|-------------|
| `userId` | String | **PK** | Owner's user ID |
| `campaignId` | String (UUID) | **SK** | Campaign identifier |
| `name` | String | — | Campaign name |
| `status` | String | GSI SK | `draft` / `active` / `paused` / `completed` |
| `budget` | Number | — | Campaign budget in INR |
| `spent` | Number | — | Amount spent so far |
| `state` | String | — | Target state (e.g., "maharashtra") |
| `category` | String | — | Product category (e.g., "fitness") |
| `content` | String | — | Original campaign content |
| `adaptedContent` | String | — | AI-localized content |
| `selectedInfluencers` | List\<String\> | — | Chosen influencer IDs |
| `selectedTrends` | List\<String\> | — | Chosen trend IDs |
| `startDate` | String (ISO8601) | — | Campaign start date |
| `endDate` | String (ISO8601) | — | Campaign end date |
| `createdAt` | String (ISO8601) | — | Creation timestamp |
| `updatedAt` | String (ISO8601) | — | Last update timestamp |

**Global Secondary Index:**

| Index Name | Partition Key | Sort Key | Purpose |
|-----------|---------------|----------|---------|
| `status-index` | `userId` | `status` | Filter campaigns by status |

---

### Table 3: `virale-trends`

**Purpose:** Trending opportunities with state-specific data

| Attribute | Type | Key | Description |
|-----------|------|-----|-------------|
| `state` | String | **PK** | Indian state identifier (e.g., "maharashtra") |
| `trendId` | String (UUID) | **SK** | Unique trend ID |
| `name` | String | — | Trend name/hashtag |
| `badge` | String | — | Category badge text |
| `alignmentScore` | Number (0-100) | GSI SK | Brand alignment percentage |
| `timing` | String | — | Timing context (e.g., "Hot in Mumbai • 24h") |
| `description` | String | — | Trend description |
| `category` | String | GSI PK | Product category |
| `reach` | Number | — | Estimated audience reach |
| `expiresAt` | String (ISO8601) | — | Trend expiration (TTL) |
| `createdAt` | String (ISO8601) | — | Discovery timestamp |

**Global Secondary Index:**

| Index Name | Partition Key | Sort Key | Purpose |
|-----------|---------------|----------|---------|
| `category-index` | `category` | `alignmentScore` | Filter trends by category, sorted by alignment |

---

### Table 4: `virale-influencers`

**Purpose:** Influencer profiles with state and cost data

| Attribute | Type | Key | Description |
|-----------|------|-----|-------------|
| `state` | String | **PK** | Indian state identifier |
| `influencerId` | String (UUID) | **SK** | Unique influencer ID |
| `handle` | String | — | Social media handle |
| `name` | String | — | Display name |
| `cost` | Number | GSI SK | Cost per campaign (INR) |
| `followers` | Number | — | Total follower count |
| `engagementRate` | Number | — | Engagement rate (%) |
| `niche` | String | GSI PK | Content niche/specialty |
| `avatarUrl` | String | — | Profile image URL |
| `createdAt` | String (ISO8601) | — | Profile creation date |

**Global Secondary Indexes:**

| Index Name | Partition Key | Sort Key | Purpose |
|-----------|---------------|----------|---------|
| `cost-index` | `state` | `cost` | Find influencers by state, sorted by cost |
| `niche-index` | `niche` | `cost` | Find influencers by specialty, sorted by cost |

---

### Table 5: `virale-analytics`

**Purpose:** Daily campaign performance metrics

| Attribute | Type | Key | Description |
|-----------|------|-----|-------------|
| `campaignId` | String | **PK** | Associated campaign ID |
| `date` | String (YYYY-MM-DD) | **SK** | Metric date |
| `impressions` | Number | — | Total impressions |
| `reach` | Number | — | Unique reach |
| `engagement` | Number | — | Total engagements |
| `clicks` | Number | — | Total clicks |
| `conversions` | Number | — | Total conversions |
| `createdAt` | String (ISO8601) | — | Record creation time |

---

## Access Patterns

### Query Patterns Summary

| Access Pattern | Table | Key Condition | Index |
|---------------|-------|---------------|-------|
| Get user by ID | users | `userId = :id` | Main |
| Get user by email | users | `email = :email` | email-index |
| List user's campaigns | campaigns | `userId = :uid` | Main |
| Filter campaigns by status | campaigns | `userId = :uid AND status = :s` | status-index |
| Get campaign details | campaigns | `userId = :uid AND campaignId = :cid` | Main |
| List trends by state | trends | `state = :s` | Main |
| Filter trends by category | trends | `category = :c` | category-index |
| Top trends by alignment | trends | `category = :c` (sorted by score) | category-index |
| Find influencers by state | influencers | `state = :s` | Main |
| Budget-range influencers | influencers | `state = :s AND cost BETWEEN` | cost-index |
| Find influencers by niche | influencers | `niche = :n` | niche-index |
| Daily campaign analytics | analytics | `campaignId = :cid AND date BETWEEN` | Main |

---

## Data Management

### Auto-Save (Draft Campaigns)

The frontend triggers a `PUT /campaigns/{id}` every **30 seconds** during campaign creation to auto-save draft state to DynamoDB.

### Soft Delete

Campaigns are never physically deleted. A `DELETE` operation sets:
```json
{
  "status": "deleted",
  "deletedAt": "2026-02-28T12:00:00Z",
  "ttl": 1743350400  // 30 days from deletion
}
```

DynamoDB TTL automatically removes the record after 30 days.

### Data Export

The `/analytics/export` endpoint generates CSV/JSON exports using DynamoDB `Scan` with pagination for complete data retrieval.

---

## Billing

| Feature | Free Tier | Notes |
|---------|----------|-------|
| Storage | 25 GB | Shared across all tables |
| Read Capacity | 25 RCU | On-demand auto-scales |
| Write Capacity | 25 WCU | On-demand auto-scales |
| GSI Storage | Included | Counts toward 25 GB |
| Data Transfer | 1 GB/month | Outbound to internet |

**Estimated hackathon cost: $0.00** (well within free tier for demo-scale usage).
