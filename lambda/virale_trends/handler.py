"""
Virale — Trends Lambda Handler
================================
Endpoints:
  GET /trends              — List trends with filters (state, category, minAlignment)
  GET /trends/recommended  — AI-matched trends for campaign
  GET /trends/{id}         — Get trend details
"""

import os
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key, Attr

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.response import success, error
from shared.db import get_table

TRENDS_TABLE = os.environ.get("TRENDS_TABLE", "virale-trends")


def lambda_handler(event, context):
    """Route trend API requests."""
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    path = event.get("rawPath", "")
    path_params = event.get("pathParameters") or {}
    params = event.get("queryStringParameters") or {}

    if method == "OPTIONS":
        return success({"message": "OK"})

    if method == "GET" and "/recommended" in path:
        return get_recommended(params)
    elif method == "GET" and path_params.get("id"):
        return get_trend_detail(params.get("state", "maharashtra"), path_params["id"])
    elif method == "GET":
        return list_trends(params)

    return error("Not found", 404, "NOT_FOUND")


# ─── Handlers ────────────────────────────────────────────────


def list_trends(params):
    """List trends filtered by state, category, and minimum alignment."""
    state = params.get("state", "maharashtra")
    category = params.get("category")
    limit = int(params.get("limit", "10"))
    min_alignment = int(params.get("minAlignment", "0"))

    table = get_table(TRENDS_TABLE)

    if category:
        # Use category-index GSI — sorted by alignmentScore descending
        query_params = {
            "IndexName": "category-index",
            "KeyConditionExpression": Key("category").eq(category),
            "Limit": limit,
            "ScanIndexForward": False,  # highest alignment first
        }
        if min_alignment > 0:
            query_params["FilterExpression"] = Attr("alignmentScore").gte(min_alignment)

        response = table.query(**query_params)
    else:
        # Query by state (partition key)
        query_params = {
            "KeyConditionExpression": Key("state").eq(state),
            "Limit": limit,
        }
        if min_alignment > 0:
            query_params["FilterExpression"] = Attr("alignmentScore").gte(min_alignment)

        response = table.query(**query_params)

    return success({"trends": response["Items"], "count": len(response["Items"])})


def get_trend_detail(state, trend_id):
    """Get a single trend by state + trendId."""
    table = get_table(TRENDS_TABLE)
    response = table.get_item(
        Key={"state": state, "trendId": trend_id}
    )
    item = response.get("Item")

    if not item:
        return error("Trend not found", 404, "NOT_FOUND")

    return success({"trend": item})


def get_recommended(params):
    """Get AI-matched trend recommendations for a campaign.
    Queries top trends by alignment score in a given category.
    """
    category = params.get("category", "fitness")
    state = params.get("state", "maharashtra")
    limit = int(params.get("limit", "5"))

    table = get_table(TRENDS_TABLE)

    # Query category-index, sorted by alignmentScore descending
    response = table.query(
        IndexName="category-index",
        KeyConditionExpression=Key("category").eq(category),
        ScanIndexForward=False,
        Limit=limit,
    )

    # Additionally filter by state if needed
    trends = response["Items"]
    if state:
        # Prefer trends from the target state, but include all
        state_trends = [t for t in trends if t.get("state") == state]
        other_trends = [t for t in trends if t.get("state") != state]
        trends = state_trends + other_trends

    return success({"trends": trends[:limit], "count": len(trends[:limit])})
