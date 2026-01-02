# 📊 Prometheus & Grafana Monitoring Guide

## ✅ Metrics Exposed

Your FastAPI backend now exposes the following metrics at `http://localhost:8000/metrics`:

### 1. **Request Count** (`http_requests_total`)
Total number of HTTP requests
- Labels: `method`, `endpoint`, `status`
- Type: Counter

### 2. **Request Latency** (`http_request_duration_seconds`)
HTTP request duration in seconds
- Labels: `method`, `endpoint`
- Type: Histogram

### 3. **Error Count** (`http_errors_total`)
Total number of HTTP errors
- Labels: `method`, `endpoint`, `error_type`
- Type: Counter

---

## 🔍 Grafana Dashboard Queries

### Panel 1: Total Requests Per Minute
```promql
rate(http_requests_total[1m])
```
**Description:** Shows requests per second over 1-minute intervals

---

### Panel 2: Request Rate by Endpoint
```promql
sum(rate(http_requests_total[5m])) by (endpoint)
```
**Description:** Request rate grouped by API endpoint

---

### Panel 3: Average Response Time (Latency)
```promql
rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m])
```
**Description:** Average request latency in seconds

---

### Panel 4: 95th Percentile Latency
```promql
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))
```
**Description:** 95% of requests complete within this time

---

### Panel 5: Error Rate
```promql
rate(http_errors_total[5m])
```
**Description:** Errors per second over 5 minutes

---

### Panel 6: HTTP Status Code Distribution
```promql
sum(rate(http_requests_total[5m])) by (status)
```
**Description:** Breakdown of response status codes (200, 400, 500, etc.)

---

### Panel 7: Success Rate (%)
```promql
100 * sum(rate(http_requests_total{status=~"2.."}[5m])) / sum(rate(http_requests_total[5m]))
```
**Description:** Percentage of successful (2xx) responses

---

### Panel 8: Top 5 Slowest Endpoints
```promql
topk(5, 
  rate(http_request_duration_seconds_sum[5m]) 
  / 
  rate(http_request_duration_seconds_count[5m])
) by (endpoint)
```
**Description:** Identifies bottleneck endpoints

---

### Panel 9: Error Rate by Endpoint
```promql
sum(rate(http_errors_total[5m])) by (endpoint)
```
**Description:** Which endpoints have the most errors

---

### Panel 10: Request Volume Heatmap
```promql
sum(increase(http_requests_total[1h])) by (endpoint)
```
**Description:** Total requests per endpoint over 1 hour

---

## 🚀 Quick Setup

### 1. Check Metrics Endpoint
```bash
curl http://localhost:8000/metrics
```

You should see output like:
```
# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total{endpoint="/",method="GET",status="200"} 5.0
http_requests_total{endpoint="/diet/generate",method="POST",status="200"} 12.0

# HELP http_request_duration_seconds HTTP request latency
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{endpoint="/diet/generate",method="POST",le="0.005"} 2.0
http_request_duration_seconds_bucket{endpoint="/diet/generate",method="POST",le="0.01"} 8.0
...
```

### 2. Access Grafana Dashboard
```
URL: http://localhost:3001
Username: admin
Password: admin
```

### 3. Add Prometheus Data Source
1. Go to **Configuration → Data Sources**
2. Click **Add data source**
3. Select **Prometheus**
4. Set URL: `http://prometheus:9090`
5. Click **Save & Test**

### 4. Create Dashboard
1. Click **+ → Dashboard**
2. Add Panel
3. Use the queries above in the **Query** section
4. Set visualization type (Graph, Stat, Gauge, Table, etc.)

---

## 📈 Sample Grafana Dashboard JSON

Create a new dashboard and import this JSON:

```json
{
  "dashboard": {
    "title": "AI Diet Planner Metrics",
    "panels": [
      {
        "title": "Request Rate",
        "targets": [
          {
            "expr": "rate(http_requests_total[1m])"
          }
        ],
        "type": "graph"
      },
      {
        "title": "Average Latency",
        "targets": [
          {
            "expr": "rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m])"
          }
        ],
        "type": "stat"
      },
      {
        "title": "Error Rate",
        "targets": [
          {
            "expr": "rate(http_errors_total[5m])"
          }
        ],
        "type": "graph"
      }
    ]
  }
}
```

---

## 🎯 Alerts (Optional)

Set up alerts in Grafana:

### High Error Rate Alert
```promql
rate(http_errors_total[5m]) > 0.1
```
**Trigger:** More than 0.1 errors per second

### High Latency Alert
```promql
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2
```
**Trigger:** 95th percentile latency exceeds 2 seconds

### Low Success Rate Alert
```promql
100 * sum(rate(http_requests_total{status=~"2.."}[5m])) / sum(rate(http_requests_total[5m])) < 95
```
**Trigger:** Success rate drops below 95%

---

## 🔧 Testing Metrics

Generate some traffic:

```bash
# Health check
for i in {1..100}; do curl http://localhost:8000/; done

# Login requests
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123"}'

# Generate diet plan
curl -X POST http://localhost:8000/diet/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json"
```

Then check Grafana to see the metrics!

---

## 📊 What to Monitor

### Critical Metrics:
1. **Request Rate** - Traffic patterns
2. **Latency (p95, p99)** - User experience
3. **Error Rate** - System health
4. **Success Rate** - Service availability

### Business Metrics:
1. Diet generation requests
2. User registrations
3. Chatbot interactions
4. AI service calls

---

## 🎓 Interview Talking Points

**"We use Prometheus for metrics collection and Grafana for visualization:"**

1. **Real-time Monitoring**: Track request rates, latencies, and errors
2. **Performance Optimization**: Identify slow endpoints with histogram metrics
3. **Alerting**: Automated alerts for high error rates or latency spikes
4. **Capacity Planning**: Historical data helps predict scaling needs
5. **SLA Compliance**: Track uptime and response time SLAs

**Example:**
> "We expose Prometheus metrics at /metrics endpoint. Our middleware tracks every request - counting them, measuring latency with histograms, and recording errors. In Grafana, we have dashboards showing request rates by endpoint, p95 latency, error rates, and success percentages. This helps us quickly identify issues like slow database queries or API timeouts."
