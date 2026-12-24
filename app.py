import json
import logging
import os
import time
import uuid
from pathlib import Path
from flask import Flask, jsonify, render_template, request, g
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
app.logger.setLevel(logging.INFO)
metrics = PrometheusMetrics(app, group_by='endpoint')
DATA_FILE = Path(__file__).resolve().parent / 'data' / 'solar_data.json'
VERSION = os.getenv('APP_VERSION', 'v1.0.0')


def get_facilities():
    with DATA_FILE.open(encoding='utf-8') as file:
        return json.load(file)['facilities']


def summary(facilities):
    return {
        'total_facilities': len(facilities),
        'total_generation_kw': sum(item['generation_kw'] for item in facilities),
        'total_target_kw': sum(item['target_kw'] for item in facilities),
        'offline_facilities': sum(item['status'].lower() == 'offline' for item in facilities),
    }


@app.before_request
def start_request():
    g.started = time.monotonic()
    g.request_id = str(uuid.uuid4())


@app.after_request
def log_request(response):
    elapsed = (time.monotonic() - g.started) * 1000
    response.headers['X-Request-ID'] = g.request_id
    app.logger.info('request_id=%s method=%s path=%s status=%s duration_ms=%.2f',
                    g.request_id, request.method, request.path, response.status_code, elapsed)
    return response


@app.get('/')
def home():
    return render_template('index.html', version=VERSION)


@app.get('/api/facilities')
def facilities_api():
    facilities = get_facilities()
    return jsonify({'facilities': facilities, 'summary': summary(facilities), 'version': VERSION})


@app.get('/health')
def health():
    if os.getenv('SIMULATE_FAILURE', 'false').lower() == 'true':
        app.logger.error('Controlled failure simulation enabled')
        return jsonify({'status': 'unhealthy', 'version': VERSION}), 503
    try:
        get_facilities()
        return jsonify({'status': 'healthy', 'version': VERSION}), 200
    except (OSError, ValueError, KeyError) as exc:
        app.logger.error('Health check failed: %s', exc)
        return jsonify({'status': 'unhealthy', 'version': VERSION}), 503


@app.errorhandler(Exception)
def handle_error(error):
    from werkzeug.exceptions import HTTPException
    if isinstance(error, HTTPException):
        return jsonify({'error': error.description}), error.code
    app.logger.exception('Unhandled application error')
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5000')))
