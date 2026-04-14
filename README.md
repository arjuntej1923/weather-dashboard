# WeatherOps — Weather Analytics Dashboard

A serverless weather analytics dashboard built on AWS as a Cloud Architecture (CA) project.

![Dashboard Preview](preview.png)

## 🏗️ AWS Architecture

```
OpenWeatherMap API
       │
       ▼
EventBridge Scheduler (every 10 min)
       │
       ▼
Lambda — Fetcher (Python)
       │
       ├──► DynamoDB  (real-time records)
       └──► S3 Bucket (historical CSV export)
                │
                ▼
        Lambda — Query
                │
                ▼
         API Gateway (REST)
                │
                ▼
        Frontend Dashboard
        (S3 Static Hosting)
```

## ⚙️ AWS Services Used

| Service | Role |
|---|---|
| **Lambda** | Fetch weather data + query/serve data |
| **API Gateway** | REST endpoint for frontend |
| **DynamoDB** | Stores weather records (city + timestamp keys) |
| **S3** | Hosts frontend + stores CSV exports |
| **EventBridge** | Triggers fetcher Lambda every 10 minutes |

## 📁 Project Structure

```
weather-dashboard/
├── frontend/
│   └── index.html          # Dashboard UI (Chart.js)
├── lambdas/
│   ├── fetcher/
│   │   └── lambda_function.py   # Fetch from OpenWeatherMap → DynamoDB
│   └── query/
│       └── lambda_function.py   # Read DynamoDB → return JSON
├── docs/
│   └── architecture.md     # Detailed architecture notes
├── .gitignore
└── README.md
```

## 🚀 Setup Guide

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/weather-dashboard.git
cd weather-dashboard
```

### 2. AWS Setup (in order)
1. Create DynamoDB table — partition key: `city`, sort key: `timestamp`
2. Deploy `lambdas/fetcher/lambda_function.py` as a Lambda function
3. Set Lambda env var: `OPENWEATHER_API_KEY=your_key_here`
4. Create EventBridge rule: rate(10 minutes) → trigger fetcher Lambda
5. Deploy `lambdas/query/lambda_function.py` as a second Lambda
6. Create API Gateway REST API → connect `GET /weather` to query Lambda
7. Enable CORS on API Gateway
8. Update `API_ENDPOINT` in `frontend/index.html` with your API Gateway URL

### 3. Get OpenWeatherMap API Key
- Sign up free at [openweathermap.org](https://openweathermap.org/api)
- Free tier: 60 calls/minute, 1,000,000 calls/month

## 🌐 Cities Tracked
Mumbai · Delhi · Bangalore · Chennai · Kolkata · Hyderabad · Pune

## 📊 Dashboard Features
- Real-time temperature, humidity, wind, pressure
- 24-hour temperature trend (line chart)
- Humidity trend (bar chart)
- 12-hour hourly forecast strip
- Air Quality Index gauge
- Wind direction compass
- AWS pipeline status panel

## 🛠️ Tech Stack
- **Frontend**: HTML, CSS, JavaScript, Chart.js
- **Backend**: Python 3.11 (Lambda)
- **Database**: DynamoDB (NoSQL)
- **Infrastructure**: AWS (Lambda, API Gateway, DynamoDB, S3, EventBridge)
- **Data Source**: OpenWeatherMap API

## 👨‍💻 Author
Your Name — CA Project 2024
