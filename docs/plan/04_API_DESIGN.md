# API Design

Base URL: /api/v1

## GET /weather/current

Query Params:
- lat: float
- lon: float

Response:
{
  "location": "Kuala Lumpur",
  "temperature": 30,
  "humidity": 78,
  "wind_speed": 10,
  "condition": "Cloudy"
}

Error Response:
{
  "error": "Weather service unavailable"
}
