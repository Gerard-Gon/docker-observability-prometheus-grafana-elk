from flask import Flask, request
from prometheus_client import Counter, Summary, generate_latest, CONTENT_TYPE_LATEST
import requests
import datetime

app = Flask(__name__)

REQUEST_COUNT = Counter('http_requests_total', 'Total de peticiones HTTP', ['method', 'endpoint'])
REQUEST_TIME = Summary('request_processing_seconds', 'Tiempo de procesamiento de peticiones')

LOGSTASH_URL = "http://logstash:5044"

def send_log(level, message):
    payload = {
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "level": level,
        "service": "flask-app",
        "message": message
    }
    try:
        requests.post(LOGSTASH_URL, json=payload, timeout=1)
    except Exception:
        pass

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/hello')
@REQUEST_TIME.time()
def hello():
    REQUEST_COUNT.labels(method='GET', endpoint='/hello').inc()
    name = request.args.get('name', 'Invitado')
    send_log("INFO", f"Petición recibida en /hello para usuario: {name}")
    return f"Hello, {name}!"

@app.route('/error')
def trigger_error():
    REQUEST_COUNT.labels(method='GET', endpoint='/error').inc()
    send_log("ERROR", "Error simulado en el endpoint /error")
    return "Error simulado registrado en ELK", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)