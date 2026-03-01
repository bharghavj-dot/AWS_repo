"""
Virale — Campaigns Lambda Handler
===================================
Endpoints:
  GET    /campaigns              — List user's campaigns
  POST   /campaigns              — Create new campaign
  GET    /campaigns/{id}         — Get campaign by ID
  PUT    /campaigns/{id}         — Update campaign
  DELETE /campaigns/{id}         — Soft-delete campaign
  POST   /campaigns/{id}/launch  — Launch campaign
  POST   /campaigns/{id}/pause   — Pause campaign
"""

import json
import os
import uuid
from datetime import datetime
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.response import success, error
from shared.db import get_table

CAMPAIGNS_TABLE = os.environ.get("CAMPAIGNS_TABLE", "virale-campaigns")


def lambda_handler(event, context):
    """Route campaign API requests."""
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    path = event.get("rawPath", "")
    path_params = event.get("pathParameters") or {}

    if method == "OPTIONS":
        return success({"message": "OK"})

    # Extract user ID from JWT claims or query param (for testing)
    claims = (event.get("requestContext", {})
                   .get("authorizer", {})
                   .get("jwt", {})
                   .get("claims", {}))
    user_id = claims.get("sub", "")
    if not user_id:
        params = event.get("queryStringParameters") or {}
        user_id = params.get("userId", "demo-user-001")

    # Route
    if method == "GET" and path == "/campaigns":
        return list_campaigns(user_id, event)
    elif method == "POST" and path == "/campaigns":
        return create_campaign(user_id, event)
    elif method == "POST" and path.endswith("/launch"):
        return update_status(user_id, path_params.get("id", ""), "active")
    elif method == "POST" and path.endswith("/pause"):
        return update_status(user_id, path_params.get("id", ""), "paused")
    elif method == "GET" and path_params.get("id"):
        return get_campaign(user_id, path_params["id"])
    elif method == "PUT" and path_params.get("id"):
        return update_campaign(user_id, path_params["id"], event)
    elif method == "DELETE" and path_params.get("id"):
        return delete_campaign(user_id, path_params["id"])

    return error("Not found", 404, "NOT_FOUND")


# ─── Handlers ────────────────────────────────────────────────


def list_campaigns(user_id, event):
    """List all campaigns for a user, optionally filtered by status."""
    params = event.get("queryStringParameters") or {}
    status_filter = params.get("status")

    table = get_table(CAMPAIGNS_TABLE)

    if status_filter:
        response = table.query(
            IndexName="status-index",
            KeyConditionExpression=(
                Key("userId").eq(user_id) & Key("status").eq(status_filter)
            ),
        )
    else:
        response = table.query(
            KeyConditionExpression=Key("userId").eq(user_id)
        )

    # Filter out soft-deleted campaigns
    campaigns = [c for c in response["Items"] if c.get("status") != "deleted"]
    return success({"campaigns": campaigns, "count": len(campaigns)})


def get_campaign(user_id, campaign_id):
    """Get a single campaign by ID."""
    table = get_table(CAMPAIGNS_TABLE)
    response = table.get_item(
        Key={"userId": user_id, "campaignId": campaign_id}
    )
    item = response.get("Item")

    if not item or item.get("status") == "deleted":
        return error("Campaign not found", 404, "NOT_FOUND")

    return success({"campaign": item})


def create_campaign(user_id, event):
    """Create a new campaign."""
    body = json.loads(event.get("body", "{}"))
    campaign_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()

    item = {
        "userId": user_id,
        "campaignId": campaign_id,
        "name": body.get("name", "Untitled Campaign"),
        "status": "draft",
        "budget": Decimal(str(body.get("budget", 25000))),
        "spent": Decimal("0"),
        "state": body.get("state", "maharashtra"),
        "category": body.get("category", "fitness"),
        "content": body.get("content", ""),
        "adaptedContent": body.get("adaptedContent", ""),
        "selectedInfluencers": body.get("selectedInfluencers", []),
        "selectedTrends": body.get("selectedTrends", []),
        "startDate": body.get("startDate", now),
        "endDate": body.get("endDate", ""),
        "createdAt": now,
        "updatedAt": now,
    }

    table = get_table(CAMPAIGNS_TABLE)
    table.put_item(Item=item)

    return success({"campaignId": campaign_id, "campaign": item}, 201)


def update_campaign(user_id, campaign_id, event):
    """Update an existing campaign."""
    body = json.loads(event.get("body", "{}"))
    now = datetime.utcnow().isoformat()

    table = get_table(CAMPAIGNS_TABLE)

    # Check campaign exists
    existing = table.get_item(Key={"userId": user_id, "campaignId": campaign_id})
    if not existing.get("Item"):
        return error("Campaign not found", 404, "NOT_FOUND")

    # Build update expression
    update_fields = {}
    allowed_fields = [
        "name", "budget", "state", "category", "content",
        "adaptedContent", "selectedInfluencers", "selectedTrends",
        "startDate", "endDate",
    ]
    for field in allowed_fields:
        if field in body:
            value = body[field]
            if field == "budget":
                value = Decimal(str(value))
            update_fields[field] = value

    update_fields["updatedAt"] = now

    # Build DynamoDB update expression
    update_expr = "SET " + ", ".join(f"#{k} = :{k}" for k in update_fields)
    expr_names = {f"#{k}": k for k in update_fields}
    expr_values = {f":{k}": v for k, v in update_fields.items()}

    table.update_item(
        Key={"userId": user_id, "campaignId": campaign_id},
        UpdateExpression=update_expr,
        ExpressionAttributeNames=expr_names,
        ExpressionAttributeValues=expr_values,
    )

    return success({"message": "Campaign updated", "campaignId": campaign_id})


def delete_campaign(user_id, campaign_id):
    """Soft-delete a campaign (set status to 'deleted')."""
    now = datetime.utcnow().isoformat()
    table = get_table(CAMPAIGNS_TABLE)

    existing = table.get_item(Key={"userId": user_id, "campaignId": campaign_id})
    if not existing.get("Item"):
        return error("Campaign not found", 404, "NOT_FOUND")

    table.update_item(
        Key={"userId": user_id, "campaignId": campaign_id},
        UpdateExpression="SET #status = :s, #deletedAt = :d, #updatedAt = :u",
        ExpressionAttributeNames={
            "#status": "status",
            "#deletedAt": "deletedAt",
            "#updatedAt": "updatedAt",
        },
        ExpressionAttributeValues={
            ":s": "deleted",
            ":d": now,
            ":u": now,
        },
    )

    return success({"message": "Campaign deleted", "campaignId": campaign_id})


def update_status(user_id, campaign_id, new_status):
    """Update campaign status (launch/pause)."""
    if not campaign_id:
        return error("Campaign ID is required")

    now = datetime.utcnow().isoformat()
    table = get_table(CAMPAIGNS_TABLE)

    existing = table.get_item(Key={"userId": user_id, "campaignId": campaign_id})
    if not existing.get("Item"):
        return error("Campaign not found", 404, "NOT_FOUND")

    table.update_item(
        Key={"userId": user_id, "campaignId": campaign_id},
        UpdateExpression="SET #status = :s, #updatedAt = :u",
        ExpressionAttributeNames={
            "#status": "status",
            "#updatedAt": "updatedAt",
        },
        ExpressionAttributeValues={
            ":s": new_status,
            ":u": now,
        },
    )

    return success({"message": f"Campaign {new_status}", "campaignId": campaign_id})
