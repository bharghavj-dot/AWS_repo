"""
Virale — Analytics Lambda Handler
===================================
Endpoints:
  GET /analytics/dashboard       — Dashboard summary metrics
  GET /analytics/campaign/{id}   — Campaign-specific analytics
  GET /analytics/export          — Export data as CSV
"""

import csv
import io
import json
import os
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.response import success, error, CORS_HEADERS
from shared.db import get_table

ANALYTICS_TABLE = os.environ.get("ANALYTICS_TABLE", "virale-analytics")
CAMPAIGNS_TABLE = os.environ.get("CAMPAIGNS_TABLE", "virale-campaigns")


def lambda_handler(event, context):
    """Route analytics API requests."""
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    path = event.get("rawPath", "")
    path_params = event.get("pathParameters") or {}
    params = event.get("queryStringParameters") or {}

    if method == "OPTIONS":
        return success({"message": "OK"})

    if method == "GET" and "/dashboard" in path:
        return get_dashboard(params)
    elif method == "GET" and "/export" in path:
        return export_csv(params)
    elif method == "GET" and path_params.get("id"):
        return get_campaign_analytics(path_params["id"], params)

    return error("Not found", 404, "NOT_FOUND")


# ─── Handlers ────────────────────────────────────────────────


def get_dashboard(params):
    """Get aggregated dashboard summary metrics across all campaigns."""
    user_id = params.get("userId", "demo-user-001")

    # Get all campaigns for the user
    campaigns_table = get_table(CAMPAIGNS_TABLE)
    campaigns_resp = campaigns_table.query(
        KeyConditionExpression=Key("userId").eq(user_id)
    )
    campaigns = [c for c in campaigns_resp["Items"] if c.get("status") != "deleted"]

    # Aggregate analytics across all campaigns
    total_impressions = 0
    total_reach = 0
    total_engagement = 0
    total_clicks = 0
    total_conversions = 0
    total_spent = Decimal("0")

    analytics_table = get_table(ANALYTICS_TABLE)

    for campaign in campaigns:
        campaign_id = campaign["campaignId"]
        total_spent += campaign.get("spent", Decimal("0"))

        analytics_resp = analytics_table.query(
            KeyConditionExpression=Key("campaignId").eq(campaign_id)
        )
        for record in analytics_resp["Items"]:
            total_impressions += int(record.get("impressions", 0))
            total_reach += int(record.get("reach", 0))
            total_engagement += int(record.get("engagement", 0))
            total_clicks += int(record.get("clicks", 0))
            total_conversions += int(record.get("conversions", 0))

    # Calculate rates
    ctr = round((total_clicks / total_impressions * 100), 2) if total_impressions > 0 else 0
    conversion_rate = round((total_conversions / total_clicks * 100), 2) if total_clicks > 0 else 0

    return success({
        "dashboard": {
            "totalCampaigns": len(campaigns),
            "activeCampaigns": len([c for c in campaigns if c.get("status") == "active"]),
            "totalImpressions": total_impressions,
            "totalReach": total_reach,
            "totalEngagement": total_engagement,
            "totalClicks": total_clicks,
            "totalConversions": total_conversions,
            "ctr": ctr,
            "conversionRate": conversion_rate,
            "totalSpent": total_spent,
        }
    })


def get_campaign_analytics(campaign_id, params):
    """Get analytics data for a specific campaign."""
    start_date = params.get("startDate", "2025-01-01")
    end_date = params.get("endDate", "2026-12-31")

    table = get_table(ANALYTICS_TABLE)
    response = table.query(
        KeyConditionExpression=(
            Key("campaignId").eq(campaign_id) &
            Key("date").between(start_date, end_date)
        )
    )

    records = response["Items"]

    # Compute totals
    totals = {
        "impressions": sum(int(r.get("impressions", 0)) for r in records),
        "reach": sum(int(r.get("reach", 0)) for r in records),
        "engagement": sum(int(r.get("engagement", 0)) for r in records),
        "clicks": sum(int(r.get("clicks", 0)) for r in records),
        "conversions": sum(int(r.get("conversions", 0)) for r in records),
    }
    totals["ctr"] = round(
        (totals["clicks"] / totals["impressions"] * 100), 2
    ) if totals["impressions"] > 0 else 0

    return success({
        "campaignId": campaign_id,
        "dateRange": {"start": start_date, "end": end_date},
        "totals": totals,
        "daily": records,
    })


def export_csv(params):
    """Export campaign analytics as CSV."""
    campaign_id = params.get("campaignId", "")
    start_date = params.get("startDate", "2025-01-01")
    end_date = params.get("endDate", "2026-12-31")

    if not campaign_id:
        return error("campaignId query parameter is required")

    table = get_table(ANALYTICS_TABLE)
    response = table.query(
        KeyConditionExpression=(
            Key("campaignId").eq(campaign_id) &
            Key("date").between(start_date, end_date)
        )
    )

    fieldnames = ["date", "impressions", "reach", "engagement", "clicks", "conversions"]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for item in response["Items"]:
        writer.writerow(item)

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "text/csv",
            "Content-Disposition": f"attachment; filename=analytics-{campaign_id}.csv",
            **CORS_HEADERS,
        },
        "body": output.getvalue(),
    }
