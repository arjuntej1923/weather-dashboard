# Architecture Notes

## DynamoDB Table Design

**Table name:** `weather-records`

| Key | Type | Value |
|-----|------|-------|
| Partition key | String | `city` (e.g. "Mumbai") |
| Sort key | String | `timestamp` (ISO 8601, e.g. "2024-11-01T14:30:00+00:00") |

This design lets you query all records for a city efficiently, and range-query by time using the sort key.

## Lambda IAM Permissions

### Fetcher Lambda needs:
```json
{
  "Effect": "Allow",
  "Action": [
    "dynamodb:PutItem"
  ],
  "Resource": "arn:aws:dynamodb:REGION:ACCOUNT:table/weather-records"
},
{
  "Effect": "Allow",
  "Action": [
    "s3:GetObject",
    "s3:PutObject"
  ],
  "Resource": "arn:aws:s3:::your-weather-bucket/*"
}
```

### Query Lambda needs:
```json
{
  "Effect": "Allow",
  "Action": [
    "dynamodb:Query"
  ],
  "Resource": "arn:aws:dynamodb:REGION:ACCOUNT:table/weather-records"
}
```

## API Gateway Endpoints

| Method | Path | Query Params | Returns |
|--------|------|-------------|---------|
| GET | /weather | `city=Mumbai` | Latest record |
| GET | /weather | `city=Mumbai&mode=history&hours=24` | Last 24h records |

## EventBridge Rule

- **Schedule:** `rate(10 minutes)`
- **Target:** Fetcher Lambda ARN
- **Enabled:** Yes

## S3 Structure

```
your-weather-bucket/
├── history/
│   ├── Mumbai/
│   │   ├── 2024-11-01.csv
│   │   └── 2024-11-02.csv
│   ├── Delhi/
│   │   └── ...
│   └── ...
└── frontend/
    └── index.html
```

## Cost Estimate (Free Tier)

| Service | Free Tier | Expected Usage |
|---------|-----------|---------------|
| Lambda | 1M requests/month | ~43,200/month (7 cities × 144/day) |
| DynamoDB | 25 GB storage, 25 RCU/WCU | < 1 GB |
| S3 | 5 GB storage, 20K GET | Minimal |
| API Gateway | 1M calls/month | Depends on traffic |

**Estimated cost: $0/month within free tier** ✅
