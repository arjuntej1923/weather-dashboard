import json
import os
import boto3
from boto3.dynamodb.conditions import Key
from datetime import datetime, timezone, timedelta

dynamodb = boto3.resource('dynamodb')
TABLE_NAME = os.environ.get('DYNAMODB_TABLE', 'weather-records')
table = dynamodb.Table(TABLE_NAME)


def cors_headers():
    return {
        'Access-Control-Allow-Origin':  '*',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Allow-Methods': 'GET,OPTIONS',
        'Content-Type': 'application/json',
    }


def get_latest(city: str) -> dict | None:
    """Return the single most recent record for a city."""
    resp = table.query(
        KeyConditionExpression=Key('city').eq(city),
        ScanIndexForward=False,   # newest first
        Limit=1,
    )
    items = resp.get('Items', [])
    return items[0] if items else None


def get_history(city: str, hours: int = 24) -> list:
    """Return records for the last N hours for a city."""
    since = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
    resp = table.query(
        KeyConditionExpression=Key('city').eq(city) & Key('timestamp').gte(since),
        ScanIndexForward=True,
    )
    return resp.get('Items', [])


def lambda_handler(event, context):
    headers = cors_headers()

    # Handle CORS preflight
    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': headers, 'body': ''}

    params = event.get('queryStringParameters') or {}
    city   = params.get('city', 'Mumbai')
    mode   = params.get('mode', 'latest')   # 'latest' | 'history'
    hours  = int(params.get('hours', 24))

    try:
        if mode == 'history':
            data = get_history(city, hours)
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({'city': city, 'records': data}),
            }
        else:
            record = get_latest(city)
            if not record:
                return {
                    'statusCode': 404,
                    'headers': headers,
                    'body': json.dumps({'error': f'No data found for {city}'}),
                }
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps(record),
            }

    except Exception as e:
        print(f'[ERR] {e}')
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)}),
        }
