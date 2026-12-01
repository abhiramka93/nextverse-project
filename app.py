import time
from flask import Flask, jsonify, request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# Prometheus Metrics
REQUEST_COUNT = Counter(
    'flask_http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'http_status']
)

REQUEST_LATENCY = Histogram(
    'flask_http_request_duration_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint']
)

@app.before_request
def start_timer():
    request.start_time = time.time()

@app.after_request
def record_metrics(response):
    # Skip recording metrics for the /metrics endpoint itself
    if request.path != '/metrics':
        latency = time.time() - request.start_time
        REQUEST_LATENCY.labels(method=request.method, endpoint=request.path).observe(latency)
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.path,
            http_status=response.status_code
        ).inc()
    return response

# API Routes
@app.route('/')
def home():
    return jsonify({
        "status": "running",
        "message": "Flask API is live and monitored by Prometheus!"
    })

@app.route('/api/health')
def health():
    return jsonify({"health": "OK"}), 200

@app.route('/api/data', methods=['GET', 'POST'])
def data():
    if request.method == 'POST':
        payload = request.get_json(silent=True) or {}
        return jsonify({"received": payload, "status": "created"}), 201
    return jsonify({"items": ["item1", "item2", "item3"]}), 200

# Prometheus Scrape Endpoint
@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
