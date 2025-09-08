from flask import Flask
import threading, time
from prometheus_client import Counter, start_http_server

from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter

app = Flask(__name__)

# Prometheus metric
REQUESTS = Counter("app_requests_total", "Total number of requests")

# OpenTelemetry metrics
OTLP_ENDPOINT = "http://otel-collector:4317"
otlp_exporter = OTLPMetricExporter(endpoint=OTLP_ENDPOINT, insecure=True)
reader = PeriodicExportingMetricReader(otlp_exporter, export_interval_millis=5000)
provider = MeterProvider(metric_readers=[reader])
metrics.set_meter_provider(provider)
meter = metrics.get_meter("app-python")
otlp_requests = meter.create_counter("app_requests_total_otlp")

@app.route("/")
def hello():
    REQUESTS.inc()
    otlp_requests.add(1)
    return "Hello OpenTelemetry + Prometheus!"

def start_metrics_server():
    start_http_server(8000)  # Prometheus scrape sul container Flask
    while True:
        time.sleep(1)

if __name__ == "__main__":
    threading.Thread(target=start_metrics_server, daemon=True).start()
    app.run(host="0.0.0.0", port=5000)
