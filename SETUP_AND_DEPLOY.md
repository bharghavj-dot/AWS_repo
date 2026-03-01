# 🚀 Virale — Setup, Testing & Deployment Guide

## Part 1: Testing if the Backend Works

### Prerequisites

```bash
# Verify installations
python --version        # 3.9+ required
pip install boto3       # AWS SDK
aws --version           # AWS CLI v2
aws sts get-caller-identity  # Verify credentials are configured
```

---

### Step 1: Create DynamoDB Tables

```bash
cd c:\Users\Laxmikant Joshi\Desktop\AWS

# Create all 5 tables (uses ap-south-1 by default)
python create_tables.py

# Verify tables exist
aws dynamodb list-tables --region ap-south-1
```

Expected output: 5 tables — `virale-users`, `virale-campaigns`, `virale-trends`, `virale-influencers`, `virale-analytics`.

---

### Step 2: Seed Mock Data

```bash
# Populate tables with realistic demo data
python seed_data.py

# Verify data was written (spot-check one table)
aws dynamodb scan --table-name virale-trends --region ap-south-1 --max-items 2
```

You should see trend items with fields like `state`, `trendId`, `category`, `alignmentScore`, etc.

---

### Step 3: Test Lambda Functions Locally (via Serverless Framework)

```bash
# Install Serverless Framework
npm install -g serverless

# Test a function locally with a mock event
sls invoke local -f trends --data '{"requestContext":{"http":{"method":"GET"}},"rawPath":"/trends","queryStringParameters":{"state":"maharashtra","limit":"3"}}'
```

Expected: JSON response with `statusCode: 200` and a `trends` array.

**Test other functions:**

```bash
# Campaigns — list
sls invoke local -f campaigns --data '{"requestContext":{"http":{"method":"GET"}},"rawPath":"/campaigns","queryStringParameters":{"userId":"demo-user-001"}}'

# Influencers — recommended
sls invoke local -f influencers --data '{"requestContext":{"http":{"method":"GET"}},"rawPath":"/influencers/recommended","queryStringParameters":{"state":"maharashtra","budget":"25000"}}'

# Analytics — dashboard
sls invoke local -f analytics --data '{"requestContext":{"http":{"method":"GET"}},"rawPath":"/analytics/dashboard","queryStringParameters":{"userId":"demo-user-001"}}'
```

---

### Step 4: Test Content/Bedrock AI (requires Bedrock model access)

> ⚠️ **Bedrock must be enabled first** — see Part 2, Step 3 below.

```bash
# Content adaptation
sls invoke local -f content --data '{"requestContext":{"http":{"method":"POST"}},"rawPath":"/content/adapt","body":"{\"originalContent\":\"Crush your summer goals!\",\"targetState\":\"maharashtra\",\"category\":\"fitness\"}"}'

# Alignment scoring
sls invoke local -f content --data '{"requestContext":{"http":{"method":"POST"}},"rawPath":"/content/alignment","body":"{\"brandContent\":\"Premium protein shakes for athletes\",\"trendDescription\":\"Mumbai fitness summer challenge\"}"}'
```

---

### Step 5: Test After Deployment (via curl)

Once deployed (see Part 2), test the live API:

```bash
# Replace <API_URL> with the URL from 'sls deploy' output
API_URL=https://xxxxxxxxxx.execute-api.ap-south-1.amazonaws.com

# List trends
curl "$API_URL/trends?state=maharashtra&limit=3"

# Get recommended influencers
curl "$API_URL/influencers/recommended?state=maharashtra&budget=25000"

# Dashboard
curl "$API_URL/analytics/dashboard?userId=demo-user-001"

# Content adaptation (POST)
curl -X POST "$API_URL/content/adapt" \
  -H "Content-Type: application/json" \
  -d '{"originalContent":"Summer fitness goals!","targetState":"maharashtra","category":"fitness"}'
```

---

### Step 6: Check Logs (if something fails)

```bash
# View recent Lambda logs
aws logs tail /aws/lambda/virale-dev-trends --follow --region ap-south-1
aws logs tail /aws/lambda/virale-dev-content --follow --region ap-south-1
```

---

## Part 2: Deploying as a Full Project

### Step 1: Prerequisites Checklist

- [ ] AWS Account with admin access
- [ ] AWS CLI v2 installed and configured (`aws configure`)
- [ ] Python 3.9+ installed
- [ ] Node.js 18+ installed
- [ ] Serverless Framework installed (`npm install -g serverless`)
- [ ] boto3 installed (`pip install boto3`)

---

### Step 2: Configure AWS Credentials

```bash
aws configure
# AWS Access Key ID:     <YOUR_KEY>
# AWS Secret Access Key: <YOUR_SECRET>
# Default region:        ap-south-1
# Default output format: json

# Verify
aws sts get-caller-identity
```

---

### Step 3: Enable Bedrock Models

1. Go to **AWS Console → Amazon Bedrock → Model access**
2. Click **"Manage model access"**
3. Enable:
   - ✅ **Anthropic Claude 3.5 Sonnet** (content generation)
   - ✅ **Amazon Titan Embeddings V2** (alignment scoring)
4. Accept terms and submit (usually instant)

> If Bedrock is not available in `ap-south-1`, change `BEDROCK_REGION` in `serverless.yml` to `us-east-1`.

---

### Step 4: Set Up Cognito (Authentication)

```bash
# Create User Pool
aws cognito-idp create-user-pool \
  --pool-name virale-users \
  --auto-verified-attributes email \
  --username-attributes email \
  --policies '{"PasswordPolicy":{"MinimumLength":8,"RequireUppercase":true,"RequireLowercase":true,"RequireNumbers":true,"RequireSymbols":false}}' \
  --region ap-south-1

# Save the UserPoolId from output, then create app client:
aws cognito-idp create-user-pool-client \
  --user-pool-id <USER_POOL_ID> \
  --client-name virale-web \
  --no-generate-secret \
  --explicit-auth-flows ALLOW_USER_PASSWORD_AUTH ALLOW_REFRESH_TOKEN_AUTH ALLOW_USER_SRP_AUTH \
  --region ap-south-1

# Save the ClientId from output
```

---

### Step 5: Update Environment Variables

Set the Cognito IDs before deploying:

```bash
# Windows PowerShell
$env:COGNITO_USER_POOL_ID = "ap-south-1_XXXXXXX"
$env:COGNITO_CLIENT_ID = "xxxxxxxxxxxxxxxxxxxxxxxxx"

# Linux / macOS
export COGNITO_USER_POOL_ID="ap-south-1_XXXXXXX"
export COGNITO_CLIENT_ID="xxxxxxxxxxxxxxxxxxxxxxxxx"
```

---

### Step 6: Create Tables & Seed Data

```bash
cd c:\Users\Laxmikant Joshi\Desktop\AWS

python create_tables.py          # Create 5 DynamoDB tables
python seed_data.py              # Populate with mock data
```

---

### Step 7: Deploy with Serverless Framework

```bash
cd c:\Users\Laxmikant Joshi\Desktop\AWS

# Deploy all Lambda functions + API Gateway
sls deploy

# Or deploy to a specific stage
sls deploy --stage prod
```

The output will include your **API Gateway URL**, e.g.:
```
endpoints:
  POST - https://xxxxxxxxxx.execute-api.ap-south-1.amazonaws.com/auth/login
  GET  - https://xxxxxxxxxx.execute-api.ap-south-1.amazonaws.com/trends
  ...
```

> 📝 **Save this API URL** — you'll need it for the frontend `.env` file.

---

### Step 8: Verify Deployment

```bash
# Quick smoke test
API_URL=https://xxxxxxxxxx.execute-api.ap-south-1.amazonaws.com

curl "$API_URL/trends?state=maharashtra"
curl "$API_URL/influencers?state=maharashtra"
curl "$API_URL/analytics/dashboard?userId=demo-user-001"
```

---

### Step 9: Connect Frontend (when ready)

Create a `.env` file in your frontend project:

```env
VITE_API_URL=https://xxxxxxxxxx.execute-api.ap-south-1.amazonaws.com
VITE_COGNITO_USER_POOL_ID=ap-south-1_XXXXXXX
VITE_COGNITO_CLIENT_ID=xxxxxxxxxxxxxxxxxxxxxxxxx
VITE_REGION=ap-south-1
```

---

### Step 10: Clean Up (when done)

```bash
# Remove all Lambda functions + API Gateway
sls remove

# Delete DynamoDB tables
python create_tables.py --delete

# Or delete seeded data only (keep tables)
python seed_data.py --delete
```

---

## Quick Reference

| Command | Purpose |
|---------|---------|
| `python create_tables.py` | Create 5 DynamoDB tables |
| `python seed_data.py` | Seed mock data into tables |
| `sls invoke local -f trends --data '{...}'` | Test a Lambda locally |
| `sls deploy` | Deploy everything to AWS |
| `sls deploy -f content` | Deploy only the content Lambda |
| `sls logs -f content --tail` | Stream live logs |
| `sls remove` | Tear down all AWS resources |
| `python create_tables.py --delete` | Delete all tables |
| `python seed_data.py --delete` | Remove seeded data |

---

## Project Structure (after setup)

```
AWS/
├── serverless.yml             # Serverless Framework config (auto-creates API Gateway)
├── create_tables.py           # DynamoDB table creator
├── seed_data.py               # Mock data seeder
├── SETUP_AND_DEPLOY.md        # This file
│
├── lambda/
│   ├── shared/                # Shared utilities (packaged into every Lambda)
│   │   ├── __init__.py
│   │   ├── response.py        # API response builder + CORS
│   │   └── db.py              # DynamoDB helper
│   │
│   ├── virale_auth/
│   │   └── handler.py         # Auth: signup, login, logout, refresh, me
│   ├── virale_campaigns/
│   │   └── handler.py         # Campaigns: CRUD, launch, pause
│   ├── virale_trends/
│   │   └── handler.py         # Trends: list, detail, recommended
│   ├── virale_influencers/
│   │   └── handler.py         # Influencers: list, detail, recommended, compare
│   ├── virale_content/
│   │   └── handler.py         # Bedrock AI: content adapt, hashtags, alignment
│   └── virale_analytics/
│       └── handler.py         # Analytics: dashboard, campaign, CSV export
│
├── DATABASE.md                # Database schema docs
├── BACKEND.md                 # API endpoint docs
├── AI_INTEGRATION (1).md      # Bedrock AI integration docs
├── ARCHITECTURE.md            # System architecture docs
└── AWS_DEPLOYMENT.md          # Full AWS deployment docs
```
