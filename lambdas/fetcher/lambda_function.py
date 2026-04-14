import json
import os
import boto3
import urllib.request
from datetime import datetime, timezone

# AWS clients
dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')

TABLE_NAME  = os.environ.get('DYNAMODB_TABLE', 'weather-records')
BUCKET_NAME = os.environ.get('S3_BUCKET', 'your-weather-bucket')
API_KEY     = os.environ.get('OPENWEATHER_API_KEY', '')

CITIES = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 'Pune']

table = dynamodb.Table(TABLE_NAME)


def fetch_weather(city: str) -> dict:
    url = (
        f'https://api.openweathermap.org/data/2.5/weather'
        f'?q={city},IN&appid={API_KEY}&units=metric'
    )
    with urllib.request.urlopen(url, timeout=10) as resp:
        return json.loads(resp.read())


def parse(raw: dict, city: str) -> dict:
    ts = datetime.now(timezone.utc).isoformat()
    return {
        'city':        city,
        'timestamp':   ts,
        'temp':        str(round(raw['main']['temp'], 1)),
        'feels_like':  str(round(raw['main']['feels_like'], 1)),
        'humidity':    str(raw['main']['humidity']),
        'pressure':    str(raw['main']['pressure']),
        'wind_speed':  str(round(raw['wind']['speed'] * 3.6, 1)),  # m/s → km/h
        'wind_deg':    str(raw['wind'].get('deg', 0)),
        'condition':   raw['weather'][0]['main'],
        'description': raw['weather'][0]['description'],
        'visibility':  str(raw.get('visibility', 0) // 1000),      # m → km
    }


def save_to_dynamodb(record: dict):
    table.put_item(Item=record)


def append_to_s3_csv(record: dict):
    """Append a row to a daily CSV in S3."""
    date_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    key      = f'history/{record["city"]}/{date_str}.csv'

    # Build the CSV row
    row = ','.join([
        record['timestamp'], record['city'],
        record['temp'], record['feels_like'],
        record['humidity'], record['pressure'],
        record['wind_speed'], record['wind_deg'],
        record['condition'], record['description'],
        record['visibility'],
    ]) + '\n'

    # Try to read existing file and append
    try:
        obj = s3.get_object(Bucket=BUCKET_NAME, Key=key)
        existing = obj['Body'].read().decode('utf-8')
    except s3.exceptions.NoSuchKey:
        header = 'timestamp,city,temp,feels_like,humidity,pressure,wind_speed,wind_deg,condition,description,visibility\n'
        existing = header

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=key,
        Body=(existing + row).encode('utf-8'),
        ContentType='text/csv',
    )


def lambda_handler(event, context):
    results = []

    for city in CITIES:
        try:
            raw    = fetch_weather(city)
            record = parse(raw, city)
            save_to_dynamodb(record)
            append_to_s3_csv(record)
            results.append({'city': city, 'status': 'ok', 'temp': record['temp']})
            print(f'[OK] {city}: {record["temp"]}°C')
        except Exception as e:
            results.append({'city': city, 'status': 'error', 'error': str(e)})
            print(f'[ERR] {city}: {e}')

    return {
        'statusCode': 200,
        'body': json.dumps(results),
    }
