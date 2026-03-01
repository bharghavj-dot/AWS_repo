"""
Virale — DynamoDB Helper
=========================
Provides get_table() and query_items() for all Lambda handlers.
"""

import boto3
import os

dynamodb = boto3.resource(
    "dynamodb",
    region_name=os.environ.get("REGION", "ap-south-1"),
)


def get_table(table_name):
    """Get a DynamoDB table resource by name."""
    return dynamodb.Table(table_name)


def query_items(table_name, key_condition, index_name=None, limit=None,
                scan_forward=True, filter_expression=None):
    """Query items from a DynamoDB table with optional GSI, limit, and filter."""
    table = get_table(table_name)
    params = {
        "KeyConditionExpression": key_condition,
        "ScanIndexForward": scan_forward,
    }
    if index_name:
        params["IndexName"] = index_name
    if limit:
        params["Limit"] = limit
    if filter_expression:
        params["FilterExpression"] = filter_expression
    response = table.query(**params)
    return response.get("Items", [])
