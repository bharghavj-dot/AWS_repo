"""
Virale — Influencers Lambda Handler
=====================================
Endpoints:
  GET  /influencers              — List influencers with filters
  GET  /influencers/recommended  — Budget-matched recommendations
  GET  /influencers/{id}         — Get influencer details
  POST /influencers/compare      — Compare up to 3 influencers
"""

import json
import os
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key, Attr

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.response import success, error
from shared.db import get_table

INFLUENCERS_TABLE = os.environ.get("INFLUENCERS_TABLE", "virale-influencers")


def lambda_handler(event, context):
    """Route influencer API requests."""
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    path = event.get("rawPath", "")
    path_params = event.get("pathParameters") or {}
    params = event.get("queryStringParameters") or {}

    if method == "OPTIONS":
        return success({"message": "OK"})

    if method == "GET" and "/recommended" in path:
        return get_recommended(params)
    elif method == "POST" and "/compare" in path:
        return compare_influencers(event)
    elif method == "GET" and path_params.get("id"):
        return get_influencer_detail(params.get("state", "maharashtra"), path_params["id"])
    elif method == "GET":
        return list_influencers(params)

    return error("Not found", 404, "NOT_FOUND")


# ─── Handlers ────────────────────────────────────────────────


def list_influencers(params):
    """List influencers filtered by state, niche, budget range, and followers."""
    state = params.get("state", "maharashtra")
    niche = params.get("niche")
    min_budget = int(params.get("minBudget", "0"))
    max_budget = int(params.get("maxBudget", "9999999"))
    min_followers = int(params.get("minFollowers", "0"))
    limit = int(params.get("limit", "10"))

    table = get_table(INFLUENCERS_TABLE)

    if niche:
        # Use niche-index GSI, sorted by cost
        response = table.query(
            IndexName="niche-index",
            KeyConditionExpression=(
                Key("niche").eq(niche) &
                Key("cost").between(Decimal(str(min_budget)), Decimal(str(max_budget)))
            ),
            Limit=limit,
        )
    else:
        # Use cost-index GSI for a state with budget range
        response = table.query(
            IndexName="cost-index",
            KeyConditionExpression=(
                Key("state").eq(state) &
                Key("cost").between(Decimal(str(min_budget)), Decimal(str(max_budget)))
            ),
            Limit=limit,
        )

    # Apply followers filter (post-query)
    influencers = response["Items"]
    if min_followers > 0:
        influencers = [
            i for i in influencers
            if int(i.get("followers", 0)) >= min_followers
        ]

    return success({"influencers": influencers, "count": len(influencers)})


def get_influencer_detail(state, influencer_id):
    """Get a single influencer by state + influencerId."""
    table = get_table(INFLUENCERS_TABLE)
    response = table.get_item(
        Key={"state": state, "influencerId": influencer_id}
    )
    item = response.get("Item")

    if not item:
        return error("Influencer not found", 404, "NOT_FOUND")

    return success({"influencer": item})


def get_recommended(params):
    """Budget-matched influencer recommendations (±20% of budget)."""
    budget = int(params.get("budget", "25000"))
    state = params.get("state", "maharashtra")
    limit = int(params.get("limit", "3"))

    min_cost = Decimal(str(int(budget * 0.8)))
    max_cost = Decimal(str(int(budget * 1.2)))

    table = get_table(INFLUENCERS_TABLE)
    response = table.query(
        IndexName="cost-index",
        KeyConditionExpression=(
            Key("state").eq(state) &
            Key("cost").between(min_cost, max_cost)
        ),
        Limit=limit,
    )

    return success({
        "influencers": response["Items"],
        "count": len(response["Items"]),
        "budgetRange": {"min": int(min_cost), "max": int(max_cost)},
    })


def compare_influencers(event):
    """Compare up to 3 influencers side-by-side."""
    body = json.loads(event.get("body", "{}"))
    influencer_ids = body.get("influencerIds", [])
    state = body.get("state", "maharashtra")

    if not influencer_ids or len(influencer_ids) > 3:
        return error("Provide 1-3 influencer IDs to compare")

    table = get_table(INFLUENCERS_TABLE)
    influencers = []

    for inf_id in influencer_ids:
        response = table.get_item(
            Key={"state": state, "influencerId": inf_id}
        )
        item = response.get("Item")
        if item:
            influencers.append(item)

    if not influencers:
        return error("No influencers found", 404, "NOT_FOUND")

    return success({"influencers": influencers, "count": len(influencers)})
