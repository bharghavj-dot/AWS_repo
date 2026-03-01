# 🤖 AI Integration Documentation — Virale

## Overview

Virale integrates **AWS Bedrock** via **Python (boto3)** to provide AI-powered content adaptation and trend-brand alignment scoring. Two foundation models power the AI layer:

| Model | Service | Purpose |
|-------|---------|---------|
| **Claude 3.5 Sonnet** | AWS Bedrock | Content generation, localization, cultural adaptation |
| **Titan Embeddings V2** | AWS Bedrock | Semantic similarity for trend-brand alignment scoring |

All AI code runs in the `virale-content` Lambda (Python 3.12, 512MB, 60s timeout) using **boto3's built-in Bedrock Runtime client** — no additional SDK packages required.

---

## Architecture

```
User Input (Content + State + Category)
    │
    ▼
┌──────────────────────────────────┐
│   API Gateway: /content/*        │
│   Cognito Authorized             │
└──────────────┬───────────────────┘
               │
               ▼
┌──────────────────────────────────┐
│   Lambda: virale-content         │
│   Runtime: Python 3.12           │
│   Memory: 512MB | Timeout: 60s   │
│                                  │
│   ┌────────────────────────┐     │
│   │ Check ElastiCache      │     │
│   │ for cached response    │     │
│   └────────┬───────────────┘     │
│            │                     │
│    Cache   │  Cache              │
│    Hit     │  Miss               │
│     ▼      ▼                     │
│   Return  Call Bedrock           │
│            │                     │
│   ┌────────┼────────┐           │
│   ▼        ▼        ▼           │
│ Claude   Titan   Store           │
│ 3.5     Embed.  in Cache         │
│ Sonnet    V2    (1hr TTL)        │
│   │        │                     │
│   ▼        ▼                     │
│ Adapted  Alignment               │
│ Content  Score                   │
└──────────────────────────────────┘
```

---

## Feature 1: Content Adaptation (Claude 3.5 Sonnet)

### What It Does

Takes a brand's marketing content and adapts it for a target Indian state with:
- **Regional language adaptation** (e.g., English → Hindi/Marathi)
- **Cultural references** that resonate locally within the state
- **Local hashtags** for social media reach
- **Tone adaptation** while preserving brand message
- **Projected engagement lift** prediction

### API Endpoint

```
POST /content/adapt
```

### Request/Response

```json
// Request:
{
  "originalContent": "Crush your summer goals!",
  "targetState": "maharashtra",
  "category": "fitness",
  "brandTone": "energetic"
}

// Response:
{
  "adaptedContent": "चलो इस गर्मी में धमाल मचाओ! 💪 #FitMumbai",
  "language": "Hindi / Marathi",
  "culturalElements": [
    "धमाल मचाओ (create a storm - motivational Marathi expression)",
    "Mumbai fitness culture references"
  ],
  "suggestedHashtags": ["#FitMumbai", "#MaharashtraFitness", "#GarmiChallenge"],
  "projectedEngagementLift": 240,
  "confidence": 0.92
}
```

### Python Implementation

```python
import json
import os
import hashlib

import boto3
from shared.response import success, error

bedrock = boto3.client(
    "bedrock-runtime",
    region_name=os.environ.get("BEDROCK_REGION", "ap-south-1"),
)

MODEL_ID = os.environ.get(
    "BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20240620-v1:0"
)


def adapt_content(original_content, target_state, category, brand_tone="energetic"):
    """Adapt marketing content for a target Indian state using Claude 3.5 Sonnet."""

    prompt = f"""You are an Indian regional marketing expert specializing in content localization
for the {target_state} state in India.

Adapt the following marketing content for {target_state}, India:
- Original: "{original_content}"
- Category: {category}
- Brand tone: {brand_tone}

Requirements:
1. Adapt to the regional language and Hindi as appropriate
2. Include cultural references that resonate locally in {target_state}
3. Suggest 3-5 relevant local hashtags
4. Predict engagement improvement percentage vs. original
5. Maintain the core brand message
6. Keep the energy and tone of the original

Return ONLY a JSON object (no markdown) with these keys:
- adaptedContent (string)
- language (string)
- culturalElements (array of strings)
- suggestedHashtags (array of strings)
- projectedEngagementLift (number, percentage)
- confidence (number, 0-1)"""

    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "temperature": 0.7,
        "messages": [
            {"role": "user", "content": prompt}
        ],
    })

    response = bedrock.invoke_model(
        modelId=MODEL_ID,
        contentType="application/json",
        accept="application/json",
        body=body,
    )

    result = json.loads(response["body"].read())
    content_text = result["content"][0]["text"]

    # Parse the JSON response from Claude
    adapted = json.loads(content_text)
    return adapted
```

### Full Lambda Handler

```python
import json
import os
import hashlib
import numpy as np

import boto3
from shared.response import success, error

bedrock = boto3.client(
    "bedrock-runtime",
    region_name=os.environ.get("BEDROCK_REGION", "ap-south-1"),
)

MODEL_ID = os.environ.get(
    "BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20240620-v1:0"
)
TITAN_MODEL_ID = "amazon.titan-embed-text-v2:0"


def lambda_handler(event, context):
    """Route content API requests."""
    method = event["httpMethod"]
    path = event["path"]

    if method == "OPTIONS":
        return success({"message": "OK"})

    if method != "POST":
        return error("Method not allowed", 405, "METHOD_NOT_ALLOWED")

    body = json.loads(event.get("body", "{}"))

    try:
        if path.endswith("/adapt"):
            return handle_adapt(body)
        elif path.endswith("/hashtags"):
            return handle_hashtags(body)
        elif path.endswith("/alignment"):
            return handle_alignment(body)

        return error("Not found", 404, "NOT_FOUND")

    except Exception as e:
        print(f"Bedrock error: {e}")
        return error(
            "AI service temporarily unavailable",
            503,
            "BEDROCK_ERROR",
        )


def handle_adapt(body):
    """Handle content adaptation request."""
    original = body.get("originalContent", "")
    state = body.get("targetState", "maharashtra")
    category = body.get("category", "fitness")
    tone = body.get("brandTone", "energetic")

    if not original:
        return error("originalContent is required")

    adapted = adapt_content(original, state, category, tone)
    return success(adapted)


def handle_alignment(body):
    """Calculate trend-brand alignment using Titan Embeddings."""
    brand_content = body.get("brandContent", "")
    trend_desc = body.get("trendDescription", "")

    if not brand_content or not trend_desc:
        return error("brandContent and trendDescription are required")

    # Generate embeddings for both texts
    brand_embedding = get_embedding(brand_content)
    trend_embedding = get_embedding(trend_desc)

    # Calculate cosine similarity
    score = cosine_similarity(brand_embedding, trend_embedding)
    alignment_pct = int(score * 100)

    recommendation = "Highly recommended" if alignment_pct >= 80 else \
                     "Good match" if alignment_pct >= 60 else \
                     "Moderate alignment"

    return success({
        "alignmentScore": alignment_pct,
        "explanation": f"{'Strong' if alignment_pct >= 80 else 'Moderate'} "
                       f"semantic overlap detected",
        "recommendation": recommendation,
    })


def handle_hashtags(body):
    """Generate trending hashtag suggestions."""
    category = body.get("category", "fitness")
    state = body.get("state", "maharashtra")
    content = body.get("content", "")

    prompt = f"""Suggest 5 trending hashtags for a {category} brand in {state}, India.
Context: {content}

Return ONLY a JSON array of objects with keys: tag, reach (number), trending (boolean).
Example: [{{"tag": "#Example", "reach": 1000000, "trending": true}}]"""

    result = invoke_claude(prompt)
    hashtags = json.loads(result)

    return success({"hashtags": hashtags})
```

---

## Feature 2: Trend-Brand Alignment (Titan Embeddings)

### How It Works

```
Brand Content                    Trend Description
"Summer fitness goals"           "Beach workout challenge"
        │                                │
        ▼                                ▼
  ┌──────────────┐              ┌──────────────┐
  │ Titan Embed  │              │ Titan Embed  │
  │ (512-dim     │              │ (512-dim     │
  │  vector)     │              │  vector)     │
  └──────┬───────┘              └──────┬───────┘
         │                              │
         └──────────┬───────────────────┘
                    │
              Cosine Similarity
                    │
                    ▼
              Score: 0.92 → 92% Alignment
```

### Python Implementation

```python
import json
import math

import boto3

bedrock = boto3.client("bedrock-runtime", region_name="ap-south-1")
TITAN_MODEL_ID = "amazon.titan-embed-text-v2:0"


def get_embedding(text):
    """Generate a 512-dimension embedding vector using Titan Embeddings V2."""
    body = json.dumps({
        "inputText": text,
        "dimensions": 512,
        "normalize": True,
    })

    response = bedrock.invoke_model(
        modelId=TITAN_MODEL_ID,
        contentType="application/json",
        accept="application/json",
        body=body,
    )

    result = json.loads(response["body"].read())
    return result["embedding"]


def cosine_similarity(vec_a, vec_b):
    """Calculate cosine similarity between two vectors."""
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    magnitude_a = math.sqrt(sum(a * a for a in vec_a))
    magnitude_b = math.sqrt(sum(b * b for b in vec_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)
```

### API Endpoint

```
POST /content/alignment
```

### Request/Response

```json
// Request:
{
  "brandContent": "High-energy fitness supplements for athletes",
  "trendDescription": "#MumbaiFitness - Summer fitness challenge trending in Maharashtra"
}

// Response:
{
  "alignmentScore": 92,
  "explanation": "Strong semantic overlap detected",
  "recommendation": "Highly recommended"
}
```

---

## Feature 3: Hashtag Suggestions

### API Endpoint

```
POST /content/hashtags
```

### Request/Response

```json
// Request:
{
  "category": "fitness",
  "state": "maharashtra",
  "content": "Summer workout challenge"
}

// Response:
{
  "hashtags": [
    { "tag": "#FitMumbai", "reach": 2400000, "trending": true },
    { "tag": "#MaharashtraFitness", "reach": 1800000, "trending": true },
    { "tag": "#GymLife", "reach": 950000, "trending": false },
    { "tag": "#SwasthBharat", "reach": 3200000, "trending": false },
    { "tag": "#PuneFitness", "reach": 520000, "trending": true }
  ]
}
```

### Helper Function

```python
def invoke_claude(prompt, max_tokens=1024, temperature=0.7):
    """Generic Claude 3.5 Sonnet invocation helper."""
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": [{"role": "user", "content": prompt}],
    })

    response = bedrock.invoke_model(
        modelId=MODEL_ID,
        contentType="application/json",
        accept="application/json",
        body=body,
    )

    result = json.loads(response["body"].read())
    return result["content"][0]["text"]
```

---

## Fallback Strategy

When AWS Bedrock is unavailable, the frontend's API client silently returns **pre-computed fallback data**:

```json
// public/data/fallback-adaptations.json
{
  "fitness_maharashtra": {
    "Crush your summer goals!": {
      "adaptedContent": "चलो इस गर्मी में धमाल मचाओ! 💪 #FitMumbai",
      "language": "Hindi / Marathi",
      "culturalElements": ["धमाल मचाओ", "Mumbai fitness culture"],
      "suggestedHashtags": ["#FitMumbai", "#MaharashtraFitness"],
      "projectedEngagementLift": 240,
      "confidence": 0.92
    }
  }
}
```

The Lambda also returns a graceful `503 BEDROCK_ERROR` response (never a crash), and the frontend API client intercepts this and returns fallback data — **users never see an error**.

---

## Caching Strategy

| Data Type | Cache Location | TTL | Key Pattern |
|-----------|---------------|-----|-------------|
| Content adaptations | ElastiCache | 1 hour | `adapt:{state}:{hash(content)}` |
| Embeddings | ElastiCache | 24 hours | `embed:{hash(text)}` |
| Alignment scores | ElastiCache | 1 hour | `align:{hash(brand+trend)}` |
| Hashtag suggestions | ElastiCache | 30 min | `hashtag:{state}:{category}` |

### Python Cache Helper

```python
import hashlib
import json
import redis
import os

cache = redis.Redis(
    host=os.environ.get("ELASTICACHE_ENDPOINT", "localhost"),
    port=6379,
    decode_responses=True,
)


def cache_key(*parts):
    """Generate a cache key from parts."""
    raw = ":".join(str(p) for p in parts)
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def get_cached(prefix, *key_parts):
    """Get a cached value, returns None on miss."""
    key = f"{prefix}:{cache_key(*key_parts)}"
    try:
        val = cache.get(key)
        return json.loads(val) if val else None
    except Exception:
        return None


def set_cached(prefix, value, ttl_seconds, *key_parts):
    """Set a cached value with TTL."""
    key = f"{prefix}:{cache_key(*key_parts)}"
    try:
        cache.setex(key, ttl_seconds, json.dumps(value, default=str))
    except Exception:
        pass  # Silently fail — cache is optional
```

---

## Lambda `requirements.txt`

```txt
# virale_content/requirements.txt
# boto3 is pre-installed in Lambda Python runtime — no need to include it!
# Only add non-standard libraries here:

# No additional dependencies needed for Bedrock integration
# boto3 handles everything via bedrock-runtime client
```

> **Key advantage of Python Lambda:** `boto3` (including Bedrock Runtime) is **pre-installed** in the Python 3.12 Lambda runtime. This means zero external dependencies for the AI Lambda, resulting in **tiny deployment packages** and **fast cold starts**.

---

## Rate Limiting

| Endpoint | Rate | Reason |
|----------|------|--------|
| `/content/adapt` | 50 req/s | Claude 3.5 Sonnet throughput |
| `/content/alignment` | 100 req/s | Titan Embeddings throughput |
| `/content/hashtags` | 100 req/s | Combined with alignment |

---

## Cost Estimation

| Model | Pricing | Est. Hackathon Usage | Cost |
|-------|---------|---------------------|------|
| Claude 3.5 Sonnet (input) | $3.00/1M tokens | ~10K tokens | $0.03 |
| Claude 3.5 Sonnet (output) | $15.00/1M tokens | ~5K tokens | $0.08 |
| Titan Embeddings V2 | $0.02/1M tokens | ~20K tokens | < $0.01 |
| **Total** | | | **~$0.12** |

---

## Supported States (Expandable)

| State | Language | Cultural Adaptation |
|-------|----------|-------------------|
| Maharashtra | Marathi / Hindi | Bollywood refs, Mumbai street culture, Ganesh Chaturthi |
| Karnataka | Kannada / English | IT hub culture, Bengaluru startup lingo, Mysore heritage |
| Tamil Nadu | Tamil / English | Film industry, Pongal, Chennai culture, local slang |
| Delhi NCR | Hindi / English | Street food culture, political hub, Diwali references |
| West Bengal | Bengali / English | Durga Puja, Kolkata culture, literary references |
| Gujarat | Gujarati / Hindi | Business culture, Navratri, food culture |
| Rajasthan | Hindi / Rajasthani | Heritage tourism, festivals, folk culture |
| Kerala | Malayalam / English | Onam, backwaters tourism, ayurveda culture |
| Telangana | Telugu / English | Hyderabad food culture, IT corridor, Bonalu festival |
| Punjab | Punjabi / Hindi | Baisakhi, food culture, Bhangra, vibrant lifestyle |

> The Claude prompt is state-agnostic — new states can be added without code changes by specifying the `targetState` parameter.
