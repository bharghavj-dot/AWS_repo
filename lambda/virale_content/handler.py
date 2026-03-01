"""
Virale — Content Lambda Handler (Bedrock AI)
==============================================
Endpoints:
  POST /content/adapt      — AI-powered content localization (Claude 3.5 Sonnet)
  POST /content/hashtags   — Trending hashtag suggestions (Claude 3.5 Sonnet)
  POST /content/alignment  — Trend-brand alignment score (Titan Embeddings V2)

Uses AWS Bedrock with:
  - Claude 3.5 Sonnet for content generation / adaptation
  - Amazon Titan Embeddings V2 for semantic similarity scoring
"""

import json
import os
import math

import boto3

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.response import success, error

# ─── Bedrock Client ──────────────────────────────────────────

bedrock = boto3.client(
    "bedrock-runtime",
    region_name=os.environ.get("BEDROCK_REGION", "ap-south-1"),
)

MODEL_ID = os.environ.get(
    "BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20240620-v1:0"
)
TITAN_MODEL_ID = "amazon.titan-embed-text-v2:0"


# ─── Lambda Handler ──────────────────────────────────────────


def lambda_handler(event, context):
    """Route content API requests."""
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    path = event.get("rawPath", "")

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


# ─── Content Adaptation (Claude 3.5 Sonnet) ──────────────────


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

    result_text = invoke_claude(prompt)

    # Parse the JSON response from Claude
    try:
        adapted = json.loads(result_text)
    except json.JSONDecodeError:
        # If Claude wrapped in markdown, try to extract JSON
        start = result_text.find("{")
        end = result_text.rfind("}") + 1
        if start >= 0 and end > start:
            adapted = json.loads(result_text[start:end])
        else:
            adapted = {
                "adaptedContent": result_text,
                "language": "Hindi",
                "culturalElements": [],
                "suggestedHashtags": [],
                "projectedEngagementLift": 0,
                "confidence": 0.5,
            }

    return adapted


# ─── Hashtag Suggestions (Claude 3.5 Sonnet) ─────────────────


def handle_hashtags(body):
    """Generate trending hashtag suggestions."""
    category = body.get("category", "fitness")
    state = body.get("state", "maharashtra")
    content = body.get("content", "")

    prompt = f"""Suggest 5 trending hashtags for a {category} brand in {state}, India.
Context: {content}

Return ONLY a JSON array of objects with keys: tag, reach (number), trending (boolean).
Example: [{{"tag": "#Example", "reach": 1000000, "trending": true}}]"""

    result_text = invoke_claude(prompt, max_tokens=512)

    try:
        hashtags = json.loads(result_text)
    except json.JSONDecodeError:
        start = result_text.find("[")
        end = result_text.rfind("]") + 1
        if start >= 0 and end > start:
            hashtags = json.loads(result_text[start:end])
        else:
            hashtags = []

    return success({"hashtags": hashtags})


# ─── Trend-Brand Alignment (Titan Embeddings V2) ─────────────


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

    recommendation = (
        "Highly recommended" if alignment_pct >= 80 else
        "Good match" if alignment_pct >= 60 else
        "Moderate alignment" if alignment_pct >= 40 else
        "Low alignment"
    )

    return success({
        "alignmentScore": alignment_pct,
        "explanation": (
            f"{'Strong' if alignment_pct >= 80 else 'Moderate'} "
            f"semantic overlap detected"
        ),
        "recommendation": recommendation,
    })


# ─── Bedrock Helper Functions ─────────────────────────────────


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
    """Calculate cosine similarity between two vectors (pure Python, no numpy)."""
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    magnitude_a = math.sqrt(sum(a * a for a in vec_a))
    magnitude_b = math.sqrt(sum(b * b for b in vec_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)
