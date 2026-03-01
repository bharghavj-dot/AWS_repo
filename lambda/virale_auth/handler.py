"""
Virale — Auth Lambda Handler
==============================
Endpoints:
  POST /auth/signup   — Register new user via Cognito
  POST /auth/login    — Authenticate, return JWT tokens
  POST /auth/logout   — Invalidate user session
  POST /auth/refresh  — Refresh access token
  GET  /auth/me       — Get current user profile
"""

import json
import os
import uuid
from datetime import datetime

import boto3

# Shared utilities — packaged via Serverless Framework
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.response import success, error
from shared.db import get_table

cognito = boto3.client("cognito-idp", region_name=os.environ.get("REGION", "ap-south-1"))
USERS_TABLE = os.environ.get("USERS_TABLE", "virale-users")
USER_POOL_ID = os.environ.get("COGNITO_USER_POOL_ID", "PLACEHOLDER")
CLIENT_ID = os.environ.get("COGNITO_CLIENT_ID", "PLACEHOLDER")


def lambda_handler(event, context):
    """Route auth API requests."""
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    path = event.get("rawPath", "")

    # Handle OPTIONS preflight
    if method == "OPTIONS":
        return success({"message": "OK"})

    if method == "POST" and path.endswith("/login"):
        return handle_login(event)
    elif method == "POST" and path.endswith("/signup"):
        return handle_signup(event)
    elif method == "POST" and path.endswith("/logout"):
        return handle_logout(event)
    elif method == "POST" and path.endswith("/refresh"):
        return handle_refresh(event)
    elif method == "GET" and path.endswith("/me"):
        return handle_me(event)

    return error("Not found", 404, "NOT_FOUND")


# ─── Handlers ────────────────────────────────────────────────


def handle_login(event):
    """Authenticate user via Cognito and return JWT tokens."""
    body = json.loads(event.get("body", "{}"))
    email = body.get("email", "")
    password = body.get("password", "")

    if not email or not password:
        return error("Email and password are required")

    try:
        response = cognito.initiate_auth(
            ClientId=CLIENT_ID,
            AuthFlow="USER_PASSWORD_AUTH",
            AuthParameters={
                "USERNAME": email,
                "PASSWORD": password,
            },
        )
        tokens = response["AuthenticationResult"]

        # Fetch user profile from DynamoDB
        table = get_table(USERS_TABLE)
        user_resp = table.query(
            IndexName="email-index",
            KeyConditionExpression=boto3.dynamodb.conditions.Key("email").eq(email),
            Limit=1,
        )
        user = user_resp["Items"][0] if user_resp["Items"] else {}

        return success({
            "accessToken": tokens["AccessToken"],
            "idToken": tokens["IdToken"],
            "refreshToken": tokens["RefreshToken"],
            "user": {
                "id": user.get("userId", ""),
                "name": user.get("name", ""),
                "email": email,
                "avatar": user.get("avatarUrl", ""),
            },
        })
    except cognito.exceptions.NotAuthorizedException:
        return error("Invalid email or password", 401, "UNAUTHORIZED")
    except cognito.exceptions.UserNotFoundException:
        return error("User not found", 404, "NOT_FOUND")
    except Exception as e:
        print(f"Login error: {e}")
        return error(str(e), 500, "INTERNAL_ERROR")


def handle_signup(event):
    """Register a new user via Cognito and create DynamoDB profile."""
    body = json.loads(event.get("body", "{}"))
    email = body.get("email", "")
    password = body.get("password", "")
    name = body.get("name", "")

    if not email or not password:
        return error("Email and password are required")

    try:
        # Create user in Cognito
        cognito.sign_up(
            ClientId=CLIENT_ID,
            Username=email,
            Password=password,
            UserAttributes=[
                {"Name": "email", "Value": email},
                {"Name": "name", "Value": name},
            ],
        )

        # Auto-confirm for hackathon (remove in production)
        cognito.admin_confirm_sign_up(
            UserPoolId=USER_POOL_ID,
            Username=email,
        )

        # Create user profile in DynamoDB
        user_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()
        table = get_table(USERS_TABLE)
        table.put_item(Item={
            "userId": user_id,
            "email": email,
            "name": name,
            "avatarUrl": "",
            "createdAt": now,
            "updatedAt": now,
        })

        return success({"message": "User created successfully", "userId": user_id}, 201)

    except cognito.exceptions.UsernameExistsException:
        return error("Email already registered", 409, "CONFLICT")
    except Exception as e:
        print(f"Signup error: {e}")
        return error(str(e), 500, "INTERNAL_ERROR")


def handle_logout(event):
    """Invalidate user session (global sign-out)."""
    body = json.loads(event.get("body", "{}"))
    access_token = body.get("accessToken", "")

    if not access_token:
        return error("Access token is required")

    try:
        cognito.global_sign_out(AccessToken=access_token)
        return success({"message": "Logged out successfully"})
    except Exception as e:
        print(f"Logout error: {e}")
        return error(str(e), 500, "INTERNAL_ERROR")


def handle_refresh(event):
    """Refresh access token using refresh token."""
    body = json.loads(event.get("body", "{}"))
    refresh_token = body.get("refreshToken", "")

    if not refresh_token:
        return error("Refresh token is required")

    try:
        response = cognito.initiate_auth(
            ClientId=CLIENT_ID,
            AuthFlow="REFRESH_TOKEN_AUTH",
            AuthParameters={
                "REFRESH_TOKEN": refresh_token,
            },
        )
        tokens = response["AuthenticationResult"]
        return success({
            "accessToken": tokens["AccessToken"],
            "idToken": tokens["IdToken"],
        })
    except Exception as e:
        print(f"Refresh error: {e}")
        return error("Invalid refresh token", 401, "UNAUTHORIZED")


def handle_me(event):
    """Get current user profile from JWT claims."""
    # Extract user info from authorizer claims or query params
    claims = (event.get("requestContext", {})
                   .get("authorizer", {})
                   .get("jwt", {})
                   .get("claims", {}))

    email = claims.get("email", "")
    if not email:
        # Fallback: check query params (for testing)
        params = event.get("queryStringParameters") or {}
        email = params.get("email", "")

    if not email:
        return error("Not authenticated", 401, "UNAUTHORIZED")

    try:
        table = get_table(USERS_TABLE)
        response = table.query(
            IndexName="email-index",
            KeyConditionExpression=boto3.dynamodb.conditions.Key("email").eq(email),
            Limit=1,
        )

        if not response["Items"]:
            return error("User not found", 404, "NOT_FOUND")

        user = response["Items"][0]
        return success({
            "user": {
                "id": user["userId"],
                "name": user.get("name", ""),
                "email": user.get("email", ""),
                "avatar": user.get("avatarUrl", ""),
                "createdAt": user.get("createdAt", ""),
            }
        })
    except Exception as e:
        print(f"Me error: {e}")
        return error(str(e), 500, "INTERNAL_ERROR")
