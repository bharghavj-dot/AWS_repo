"""
Virale — DynamoDB Table Setup Script
=====================================
Creates all 5 DynamoDB tables with GSIs as defined in DATABASE.md.
Uses PAY_PER_REQUEST billing (on-demand) for free-tier compatibility.

Usage:
    pip install boto3
    python create_tables.py                    # uses default region (ap-south-1)
    python create_tables.py --region ap-south-1  # custom region

Prerequisites:
    - AWS CLI configured (`aws configure`)
    - IAM user/role with DynamoDB permissions
"""

import boto3
import argparse
import sys
import time

# ---------------------------------------------------------------------------
# Configuration — matches DATABASE.md exactly
# ---------------------------------------------------------------------------

TABLES = [
    # ── 1. virale-users ──────────────────────────────────────────────────
    {
        "TableName": "virale-users",
        "KeySchema": [
            {"AttributeName": "userId", "KeyType": "HASH"},
        ],
        "AttributeDefinitions": [
            {"AttributeName": "userId", "AttributeType": "S"},
            {"AttributeName": "email",  "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "email-index",
                "KeySchema": [
                    {"AttributeName": "email", "KeyType": "HASH"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },

    # ── 2. virale-campaigns ──────────────────────────────────────────────
    {
        "TableName": "virale-campaigns",
        "KeySchema": [
            {"AttributeName": "userId",     "KeyType": "HASH"},
            {"AttributeName": "campaignId", "KeyType": "RANGE"},
        ],
        "AttributeDefinitions": [
            {"AttributeName": "userId",     "AttributeType": "S"},
            {"AttributeName": "campaignId", "AttributeType": "S"},
            {"AttributeName": "status",     "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "status-index",
                "KeySchema": [
                    {"AttributeName": "userId", "KeyType": "HASH"},
                    {"AttributeName": "status", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },

    # ── 3. virale-trends ─────────────────────────────────────────────────
    {
        "TableName": "virale-trends",
        "KeySchema": [
            {"AttributeName": "state",   "KeyType": "HASH"},
            {"AttributeName": "trendId", "KeyType": "RANGE"},
        ],
        "AttributeDefinitions": [
            {"AttributeName": "state",          "AttributeType": "S"},
            {"AttributeName": "trendId",        "AttributeType": "S"},
            {"AttributeName": "category",       "AttributeType": "S"},
            {"AttributeName": "alignmentScore", "AttributeType": "N"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "category-index",
                "KeySchema": [
                    {"AttributeName": "category",       "KeyType": "HASH"},
                    {"AttributeName": "alignmentScore", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },

    # ── 4. virale-influencers ─────────────────────────────────────────────
    {
        "TableName": "virale-influencers",
        "KeySchema": [
            {"AttributeName": "state",        "KeyType": "HASH"},
            {"AttributeName": "influencerId", "KeyType": "RANGE"},
        ],
        "AttributeDefinitions": [
            {"AttributeName": "state",        "AttributeType": "S"},
            {"AttributeName": "influencerId", "AttributeType": "S"},
            {"AttributeName": "cost",         "AttributeType": "N"},
            {"AttributeName": "niche",        "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "cost-index",
                "KeySchema": [
                    {"AttributeName": "state",  "KeyType": "HASH"},
                    {"AttributeName": "cost",   "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "niche-index",
                "KeySchema": [
                    {"AttributeName": "niche", "KeyType": "HASH"},
                    {"AttributeName": "cost",  "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },

    # ── 5. virale-analytics ──────────────────────────────────────────────
    {
        "TableName": "virale-analytics",
        "KeySchema": [
            {"AttributeName": "campaignId", "KeyType": "HASH"},
            {"AttributeName": "date",       "KeyType": "RANGE"},
        ],
        "AttributeDefinitions": [
            {"AttributeName": "campaignId", "AttributeType": "S"},
            {"AttributeName": "date",       "AttributeType": "S"},
        ],
        # No GSIs for analytics
        "BillingMode": "PAY_PER_REQUEST",
    },
]


def create_tables(region: str):
    """Create all DynamoDB tables. Skips tables that already exist."""

    dynamodb = boto3.client("dynamodb", region_name=region)

    # Get list of existing tables to avoid errors
    existing = set()
    paginator = dynamodb.get_paginator("list_tables")
    for page in paginator.paginate():
        existing.update(page.get("TableNames", []))

    created = []
    skipped = []

    for table_def in TABLES:
        name = table_def["TableName"]

        if name in existing:
            print(f"  ⏭️  Table '{name}' already exists — skipping")
            skipped.append(name)
            continue

        try:
            # Build params — only include GSI key if the table has GSIs
            params = {
                "TableName":            table_def["TableName"],
                "KeySchema":            table_def["KeySchema"],
                "AttributeDefinitions": table_def["AttributeDefinitions"],
                "BillingMode":          table_def["BillingMode"],
            }
            if table_def.get("GlobalSecondaryIndexes"):
                params["GlobalSecondaryIndexes"] = table_def["GlobalSecondaryIndexes"]

            dynamodb.create_table(**params)
            print(f"  ✅ Created table '{name}'")
            created.append(name)
        except Exception as e:
            print(f"  ❌ Failed to create '{name}': {e}")

    # Wait for all newly created tables to become ACTIVE
    if created:
        print("\n⏳ Waiting for tables to become ACTIVE...")
        for name in created:
            waiter = dynamodb.get_waiter("table_exists")
            waiter.wait(
                TableName=name,
                WaiterConfig={"Delay": 3, "MaxAttempts": 30},
            )
            print(f"  ✅ '{name}' is ACTIVE")

    print(f"\n🎉 Done!  Created: {len(created)} | Skipped: {len(skipped)}")


def delete_tables(region: str):
    """Delete all Virale tables (useful for a clean reset)."""

    dynamodb = boto3.client("dynamodb", region_name=region)

    for table_def in TABLES:
        name = table_def["TableName"]
        try:
            dynamodb.delete_table(TableName=name)
            print(f"  🗑️  Deleting '{name}'...")
        except dynamodb.exceptions.ResourceNotFoundException:
            print(f"  ⏭️  '{name}' does not exist — skipping")
        except Exception as e:
            print(f"  ❌ Failed to delete '{name}': {e}")

    # Wait for deletions
    print("\n⏳ Waiting for deletions to complete...")
    for table_def in TABLES:
        name = table_def["TableName"]
        try:
            waiter = dynamodb.get_waiter("table_not_exists")
            waiter.wait(
                TableName=name,
                WaiterConfig={"Delay": 3, "MaxAttempts": 30},
            )
        except Exception:
            pass
    print("🎉 All tables deleted.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Virale DynamoDB table manager")
    parser.add_argument(
        "--region", default="ap-south-1",
        help="AWS region (default: ap-south-1)",
    )
    parser.add_argument(
        "--delete", action="store_true",
        help="Delete all Virale tables instead of creating them",
    )
    args = parser.parse_args()

    print(f"🗄️  Virale DynamoDB Setup  ·  Region: {args.region}\n")

    if args.delete:
        confirm = input("⚠️  This will DELETE all Virale tables. Type 'yes' to confirm: ")
        if confirm.strip().lower() != "yes":
            print("Aborted.")
            sys.exit(0)
        delete_tables(args.region)
    else:
        create_tables(args.region)
