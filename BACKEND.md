# ⚙️ Backend Documentation — Virale

## Overview

The Virale backend is fully **serverless**, powered by **AWS Lambda (Python 3.12)** functions behind **API Gateway**. All business logic runs as stateless functions with automatic scaling. Authentication is handled by **AWS Cognito**, and data is stored in **DynamoDB** using **boto3**.

---

## Architecture

```
Client Request
    │
    ▼
┌──────────────────────────────────┐
│         API Gateway (REST)       │
│  Base: /v1                       │
│  Cognito JWT Authorizer          │
│  Throttling: 10K req/s           │
│  CORS: Enabled                   │
└──────────┬───────────────────────┘
           │ Route to Lambda
           ▼
┌──────────────────────────────────┐
│         AWS Lambda               │
│  Runtime: Python 3.12            │
│  Memory: 256MB (default)         │
│  Timeout: 30s (default)          │
│  Concurrency: Unreserved         │
└──────────┬───────────────────────┘
           │
     ┌─────┼──────┬──────────┐
     ▼     ▼      ▼          ▼
 DynamoDB  Cognito  Bedrock  ElastiCache
```

---

## Project Structure

```
lambda/
├── shared/                         # Shared utilities across all Lambdas
│   ├── __init__.py
│   ├── db.py                       # DynamoDB helper (boto3 resource)
│   ├── response.py                 # Standard response builder + CORS
│   ├── auth_utils.py               # JWT validation helpers
│   └── cache.py                    # ElastiCache (Redis) helper
│
├── virale_auth/
│   ├── lambda_function.py          # Handler: signup, login, logout, refresh, me
│   └── requirements.txt            # boto3, python-jose
│
├── virale_campaigns/
│   ├── lambda_function.py          # Handler: CRUD, launch, pause
│   └── requirements.txt            # boto3, uuid
│
├── virale_trends/
│   ├── lambda_function.py          # Handler: list, detail, recommended
│   └── requirements.txt            # boto3
│
├── virale_influencers/
│   ├── lambda_function.py          # Handler: list, detail, recommended, compare
│   └── requirements.txt            # boto3
│
├── virale_content/
│   ├── lambda_function.py          # Handler: adapt, hashtags, alignment
│   └── requirements.txt            # boto3 (Bedrock SDK included)
│
├── virale_analytics/
│   ├── lambda_function.py          # Handler: dashboard, campaign, export
│   └── requirements.txt            # boto3
│
└── deploy.sh                       # Package & deploy script
```

---

## Shared Utilities

### `shared/response.py` — Standard Response Builder

```python
import json

CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
}


def success(body, status_code=200):
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body, default=str),
    }


def error(message, status_code=400, code="VALIDATION_ERROR"):
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps({"error": {"code": code, "message": message}}),
    }
```

### `shared/db.py` — DynamoDB Helper

```python
import boto3
import os

dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("REGION", "ap-south-1"))


def get_table(table_name):
    """Get a DynamoDB table resource by name."""
    return dynamodb.Table(table_name)


def query_items(table_name, key_condition, index_name=None, limit=None):
    """Query items from a DynamoDB table with optional GSI and limit."""
    table = get_table(table_name)
    params = {"KeyConditionExpression": key_condition}
    if index_name:
        params["IndexName"] = index_name
    if limit:
        params["Limit"] = limit
    response = table.query(**params)
    return response.get("Items", [])
```

---

## Lambda Functions

### 1. `virale-auth` — Authentication

| Property | Value |
|----------|-------|
| Runtime | Python 3.12 |
| Memory | 256 MB |
| Timeout | 30s |
| Handler | `lambda_function.lambda_handler` |
| Dependencies | boto3, python-jose |

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/auth/signup` | Register new user via Cognito |
| `POST` | `/auth/login` | Authenticate, return JWT tokens |
| `POST` | `/auth/logout` | Invalidate user session |
| `POST` | `/auth/refresh` | Refresh access token |
| `GET` | `/auth/me` | Get current user profile |

**Handler:**

```python
import json
import os
import uuid
from datetime import datetime

import boto3
from shared.response import success, error
from shared.db import get_table

cognito = boto3.client("cognito-idp", region_name=os.environ["REGION"])
USERS_TABLE = os.environ["USERS_TABLE"]
USER_POOL_ID = os.environ["COGNITO_USER_POOL_ID"]
CLIENT_ID = os.environ["COGNITO_CLIENT_ID"]


def lambda_handler(event, context):
    method = event["httpMethod"]
    path = event["path"]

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


def handle_login(event):
    body = json.loads(event["body"])
    try:
        response = cognito.initiate_auth(
            ClientId=CLIENT_ID,
            AuthFlow="USER_PASSWORD_AUTH",
            AuthParameters={
                "USERNAME": body["email"],
                "PASSWORD": body["password"],
            },
        )
        tokens = response["AuthenticationResult"]

        # Get or create user profile
        table = get_table(USERS_TABLE)
        user_resp = table.get_item(Key={"userId": body["email"]})
        user = user_resp.get("Item", {})

        return success({
            "accessToken": tokens["AccessToken"],
            "idToken": tokens["IdToken"],
            "refreshToken": tokens["RefreshToken"],
            "user": {
                "id": user.get("userId", body["email"]),
                "name": user.get("name", ""),
                "email": body["email"],
                "avatar": user.get("avatarUrl", ""),
            },
        })
    except cognito.exceptions.NotAuthorizedException:
        return error("Invalid email or password", 401, "UNAUTHORIZED")
    except Exception as e:
        return error(str(e), 500, "INTERNAL_ERROR")


def handle_signup(event):
    body = json.loads(event["body"])
    try:
        cognito.sign_up(
            ClientId=CLIENT_ID,
            Username=body["email"],
            Password=body["password"],
            UserAttributes=[
                {"Name": "email", "Value": body["email"]},
                {"Name": "name", "Value": body.get("name", "")},
            ],
        )

        # Auto-confirm for hackathon (remove in production)
        cognito.admin_confirm_sign_up(
            UserPoolId=USER_POOL_ID,
            Username=body["email"],
        )

        # Create user profile in DynamoDB
        table = get_table(USERS_TABLE)
        table.put_item(Item={
            "userId": body["email"],
            "email": body["email"],
            "name": body.get("name", ""),
            "avatarUrl": "",
            "createdAt": datetime.utcnow().isoformat(),
            "updatedAt": datetime.utcnow().isoformat(),
        })

        return success({"message": "User created successfully"}, 201)
    except cognito.exceptions.UsernameExistsException:
        return error("Email already registered", 409, "CONFLICT")
    except Exception as e:
        return error(str(e), 500, "INTERNAL_ERROR")
```

---

### 2. `virale-campaigns` — Campaign Management

| Property | Value |
|----------|-------|
| Runtime | Python 3.12 |
| Memory | 256 MB |
| Timeout | 30s |
| Handler | `lambda_function.lambda_handler` |
| Dependencies | boto3 |

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/campaigns` | List user's campaigns |
| `GET` | `/campaigns/{id}` | Get campaign by ID |
| `POST` | `/campaigns` | Create new campaign |
| `PUT` | `/campaigns/{id}` | Update campaign |
| `DELETE` | `/campaigns/{id}` | Soft-delete campaign |
| `POST` | `/campaigns/{id}/launch` | Launch campaign |
| `POST` | `/campaigns/{id}/pause` | Pause campaign |

**Handler:**

```python
import json
import os
import uuid
from datetime import datetime
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key
from shared.response import success, error
from shared.db import get_table

CAMPAIGNS_TABLE = os.environ["CAMPAIGNS_TABLE"]


def lambda_handler(event, context):
    method = event["httpMethod"]
    path = event["path"]
    user_id = event["requestContext"]["authorizer"]["claims"]["sub"]

    if method == "GET" and path == "/v1/campaigns":
        return list_campaigns(user_id)
    elif method == "POST" and path == "/v1/campaigns":
        return create_campaign(user_id, event)
    elif method == "GET":
        campaign_id = event["pathParameters"]["id"]
        return get_campaign(user_id, campaign_id)
    elif method == "PUT":
        campaign_id = event["pathParameters"]["id"]
        return update_campaign(user_id, campaign_id, event)
    elif method == "DELETE":
        campaign_id = event["pathParameters"]["id"]
        return delete_campaign(user_id, campaign_id)

    return error("Not found", 404, "NOT_FOUND")


def list_campaigns(user_id):
    table = get_table(CAMPAIGNS_TABLE)
    response = table.query(
        KeyConditionExpression=Key("userId").eq(user_id)
    )
    return success({"campaigns": response["Items"]})


def create_campaign(user_id, event):
    body = json.loads(event["body"])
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

    return success({"campaignId": campaign_id, **item}, 201)
```

---

### 3. `virale-trends` — Trend Discovery

| Property | Value |
|----------|-------|
| Runtime | Python 3.12 |
| Memory | 256 MB |
| Timeout | 30s |
| Handler | `lambda_function.lambda_handler` |
| Dependencies | boto3 |

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/trends` | List trends with filters |
| `GET` | `/trends/{id}` | Get trend details |
| `GET` | `/trends/recommended` | AI-matched trends for campaign |

**Query Parameters:**

| Parameter | Type | Required | Default |
|-----------|------|----------|---------|
| `state` | string | Yes | — |
| `category` | string | No | all |
| `minAlignment` | number | No | 0 |
| `limit` | number | No | 10 |

**Handler:**

```python
import os
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key, Attr
from shared.response import success, error
from shared.db import get_table

TRENDS_TABLE = os.environ["TRENDS_TABLE"]


def lambda_handler(event, context):
    method = event["httpMethod"]
    params = event.get("queryStringParameters") or {}

    if method == "GET" and "recommended" in event["path"]:
        return get_recommended(params)

    if method == "GET" and event.get("pathParameters"):
        return get_trend_detail(params.get("state", "maharashtra"),
                                event["pathParameters"]["id"])

    if method == "GET":
        return list_trends(params)

    return error("Not found", 404, "NOT_FOUND")


def list_trends(params):
    state = params.get("state", "maharashtra")
    category = params.get("category")
    limit = int(params.get("limit", 10))
    min_alignment = int(params.get("minAlignment", 0))

    table = get_table(TRENDS_TABLE)

    if category:
        response = table.query(
            IndexName="category-index",
            KeyConditionExpression=Key("category").eq(category),
            FilterExpression=Attr("alignmentScore").gte(min_alignment),
            Limit=limit,
            ScanIndexForward=False,  # Highest alignment first
        )
    else:
        response = table.query(
            KeyConditionExpression=Key("state").eq(state),
            FilterExpression=Attr("alignmentScore").gte(min_alignment),
            Limit=limit,
        )

    return success({"trends": response["Items"]})
```

---

### 4. `virale-influencers` — Influencer Marketplace

| Property | Value |
|----------|-------|
| Runtime | Python 3.12 |
| Memory | 256 MB |
| Timeout | 30s |
| Handler | `lambda_function.lambda_handler` |
| Dependencies | boto3 |

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/influencers` | List influencers with filters |
| `GET` | `/influencers/{id}` | Get influencer details |
| `GET` | `/influencers/recommended` | Budget-matched recommendations |
| `POST` | `/influencers/compare` | Compare up to 3 influencers |

**Query Parameters:**

| Parameter | Type | Required | Default |
|-----------|------|----------|---------|
| `state` | string | Yes | — |
| `minBudget` | number | No | 0 |
| `maxBudget` | number | No | ∞ |
| `niche` | string | No | all |
| `minFollowers` | number | No | 0 |
| `limit` | number | No | 10 |

**Budget Matching:** Returns influencers whose cost is within **±20%** of the requested budget.

```python
def get_recommended(params):
    budget = int(params.get("budget", 25000))
    state = params.get("state", "maharashtra")
    min_cost = Decimal(str(int(budget * 0.8)))
    max_cost = Decimal(str(int(budget * 1.2)))

    table = get_table(INFLUENCERS_TABLE)
    response = table.query(
        IndexName="cost-index",
        KeyConditionExpression=(
            Key("state").eq(state) &
            Key("cost").between(min_cost, max_cost)
        ),
        Limit=int(params.get("limit", 3)),
    )

    return success({"influencers": response["Items"]})
```

---

### 5. `virale-content` — AI Content Adaptation

| Property | Value |
|----------|-------|
| Runtime | Python 3.12 |
| Memory | **512 MB** |
| Timeout | **60s** |
| Handler | `lambda_function.lambda_handler` |
| Dependencies | boto3 (Bedrock SDK included) |

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/content/adapt` | AI-powered content localization |
| `POST` | `/content/hashtags` | Trending hashtag suggestions |
| `POST` | `/content/alignment` | Trend-brand alignment score |

> Full AI implementation details in [AI_INTEGRATION.md](AI_INTEGRATION.md)

---

### 6. `virale-analytics` — Metrics & Reporting

| Property | Value |
|----------|-------|
| Runtime | Python 3.12 |
| Memory | 256 MB |
| Timeout | 30s |
| Handler | `lambda_function.lambda_handler` |
| Dependencies | boto3 |

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/analytics/dashboard` | Dashboard summary metrics |
| `GET` | `/analytics/campaign/{id}` | Campaign-specific analytics |
| `GET` | `/analytics/export` | Export data as CSV |

**Metrics Computed:**
- Total impressions, reach, engagement
- Click-through rate (CTR), Conversion rate
- ROI calculations
- Geographic distribution & audience demographics

```python
import csv
import io

def export_csv(campaign_id, date_range):
    """Export campaign analytics as CSV."""
    table = get_table(ANALYTICS_TABLE)
    response = table.query(
        KeyConditionExpression=(
            Key("campaignId").eq(campaign_id) &
            Key("date").between(date_range["start"], date_range["end"])
        )
    )

    output = io.StringIO()
    writer = csv.DictWriter(output,
        fieldnames=["date", "impressions", "reach", "engagement", "clicks", "conversions"])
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
```

---

## Error Handling

### Error Response Format

```python
{
    "statusCode": 400,
    "headers": CORS_HEADERS,
    "body": '{"error": {"code": "VALIDATION_ERROR", "message": "Budget must be between 5000 and 500000"}}'
}
```

### Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid input data |
| `UNAUTHORIZED` | 401 | Missing or invalid token |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Resource already exists |
| `RATE_LIMITED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Unexpected server error |
| `BEDROCK_ERROR` | 503 | AI service unavailable |

---

## Packaging & Deployment

### Lambda Layer for Shared Code

```bash
# Create a shared layer for common utilities
mkdir -p layer/python/shared
cp shared/*.py layer/python/shared/

cd layer
zip -r ../virale-shared-layer.zip python/

aws lambda publish-layer-version \
  --layer-name virale-shared \
  --zip-file fileb://../virale-shared-layer.zip \
  --compatible-runtimes python3.12 \
  --region ap-south-1
```

### Deploying a Lambda Function

```bash
# Example: Deploy virale-auth
cd lambda/virale_auth

# Install dependencies into package dir
pip install -r requirements.txt -t package/
cp lambda_function.py package/

cd package
zip -r ../../virale-auth.zip .

aws lambda create-function \
  --function-name virale-auth \
  --runtime python3.12 \
  --role arn:aws:iam::<ACCOUNT_ID>:role/virale-lambda-role \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://../../virale-auth.zip \
  --timeout 30 \
  --memory-size 256 \
  --layers arn:aws:lambda:ap-south-1:<ACCOUNT_ID>:layer:virale-shared:1 \
  --environment Variables='{
    "COGNITO_USER_POOL_ID":"<USER_POOL_ID>",
    "COGNITO_CLIENT_ID":"<CLIENT_ID>",
    "USERS_TABLE":"virale-users",
    "REGION":"ap-south-1"
  }' \
  --region ap-south-1
```

### Quick Deploy Script (`deploy.sh`)

```bash
#!/bin/bash
set -e

FUNCTIONS=("virale_auth" "virale_campaigns" "virale_trends" \
           "virale_influencers" "virale_content" "virale_analytics")

for FUNC in "${FUNCTIONS[@]}"; do
    echo "📦 Packaging $FUNC..."
    FUNC_NAME="${FUNC//_/-}"  # virale_auth → virale-auth

    cd lambda/$FUNC
    rm -rf package && mkdir package
    pip install -r requirements.txt -t package/ -q
    cp lambda_function.py package/
    cd package
    zip -r ../../../$FUNC_NAME.zip . -q
    cd ../../..

    echo "🚀 Deploying $FUNC_NAME..."
    aws lambda update-function-code \
        --function-name $FUNC_NAME \
        --zip-file fileb://$FUNC_NAME.zip \
        --region ap-south-1

    rm $FUNC_NAME.zip
    echo "✅ $FUNC_NAME deployed!"
done

echo "🎉 All Lambda functions deployed!"
```

---

## IAM Permissions

Each Lambda function operates under the `virale-lambda-role`:

| Policy | Purpose |
|--------|---------|
| `AWSLambdaBasicExecutionRole` | CloudWatch logging |
| `AmazonDynamoDBFullAccess` | Database operations |
| `AmazonBedrockFullAccess` | AI model invocation (content Lambda) |
| Custom ElastiCache policy | Redis cache access |

> ⚠️ **Production Note:** Replace `FullAccess` policies with least-privilege policies scoped to specific table ARNs and model IDs.

---

## Environment Variables

| Variable | Description | Used By |
|----------|-------------|---------|
| `REGION` | AWS region | All |
| `COGNITO_USER_POOL_ID` | Cognito pool ID | auth |
| `COGNITO_CLIENT_ID` | Cognito app client | auth |
| `USERS_TABLE` | `virale-users` | auth |
| `CAMPAIGNS_TABLE` | `virale-campaigns` | campaigns |
| `TRENDS_TABLE` | `virale-trends` | trends |
| `INFLUENCERS_TABLE` | `virale-influencers` | influencers |
| `ANALYTICS_TABLE` | `virale-analytics` | analytics |
| `BEDROCK_REGION` | Bedrock service region | content |
| `BEDROCK_MODEL_ID` | Claude model ID | content |
| `ELASTICACHE_ENDPOINT` | Redis endpoint | auth, trends, influencers |

---

## API Rate Limiting

| Endpoint Group | Rate Limit | Burst |
|---------------|------------|-------|
| `/auth/*` | 100 req/s | 200 |
| `/campaigns/*` | 500 req/s | 1000 |
| `/trends/*` | 1000 req/s | 2000 |
| `/influencers/*` | 1000 req/s | 2000 |
| `/content/*` | 50 req/s | 100 |
| `/analytics/*` | 200 req/s | 500 |

> Bedrock-backed endpoints (`/content/*`) have lower limits due to AI model cost and throughput constraints.

---

## Why Python for Lambda?

| Advantage | Detail |
|-----------|--------|
| **boto3 built-in** | No need to bundle AWS SDK — it's pre-installed in Lambda runtime |
| **Smaller packages** | Fewer dependencies = faster cold starts |
| **Bedrock native** | boto3 has first-class Bedrock support with `invoke_model` |
| **Team familiarity** | Python is widely known, easier for hackathon contributions |
| **Data processing** | Natural fit for analytics, CSV export, data transformations |
| **Rapid prototyping** | Less boilerplate, faster iteration during 24-hour hackathon |
