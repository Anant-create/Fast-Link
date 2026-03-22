import random
import string
import redis
from flask import Flask, request, jsonify, redirect, render_template
from flask_sqlalchemy import SQLAlchemy
from config import Config
from models import db, URL, ClickAnalytics

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Redis connection - with fallback if Redis is not available
try:
    r = redis.Redis.from_url(app.config["REDIS_URL"], socket_connect_timeout=2)
    r.ping()  # Test connection
    REDIS_AVAILABLE = True
    print("✅ Redis connected successfully.")
except Exception:
    r = None
    REDIS_AVAILABLE = False
    print("⚠️  Redis not available. Running without cache (still works fine).")


def cache_get(key):
    """Get a value from Redis cache. Returns None if Redis is unavailable."""
    if REDIS_AVAILABLE and r:
        try:
            return r.get(key)
        except Exception:
            return None
    return None


def cache_set(key, value):
    """Set a value in Redis cache. Silently skips if Redis is unavailable."""
    if REDIS_AVAILABLE and r:
        try:
            r.set(key, value)
        except Exception:
            pass


def generate_short_url():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=7))


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/shorten', methods=['POST'])
def shorten_url():
    data = request.json
    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400

    original_url = data.get('url')
    if not original_url:
        return jsonify({'error': 'URL is required'}), 400

    # Make sure URL has a scheme
    if not original_url.startswith(('http://', 'https://')):
        original_url = 'https://' + original_url

    short_url = generate_short_url()
    while URL.query.filter_by(short_url=short_url).first():
        short_url = generate_short_url()

    new_url = URL(original_url=original_url, short_url=short_url)
    db.session.add(new_url)
    db.session.commit()

    cache_set(short_url, original_url)  # Cache the mapping

    return jsonify({
        'short_url': request.host_url + short_url,
        'original_url': original_url
    })


@app.route('/<short_url>')
def redirect_url(short_url):
    # Skip favicon requests
    if short_url == 'favicon.ico':
        return '', 204

    cached_url = cache_get(short_url)

    if cached_url:
        original_url = cached_url.decode()
    else:
        url_entry = URL.query.filter_by(short_url=short_url).first()
        if not url_entry:
            return jsonify({'error': 'URL not found'}), 404
        original_url = url_entry.original_url
        cache_set(short_url, original_url)

    # Track analytics
    click = ClickAnalytics(short_url=short_url, ip_address=request.remote_addr)
    db.session.add(click)

    # Update click count
    url_entry = URL.query.filter_by(short_url=short_url).first()
    if url_entry:
        url_entry.click_count += 1
    db.session.commit()

    return redirect(original_url)


@app.route('/analytics/<short_url>', methods=['GET'])
def get_analytics(short_url):
    url_entry = URL.query.filter_by(short_url=short_url).first()
    if not url_entry:
        return jsonify({'error': 'Short URL not found'}), 404

    analytics_data = ClickAnalytics.query.filter_by(short_url=short_url).all()
    analytics_list = [{
        'ip_address': click.ip_address,
        'timestamp': click.timestamp.strftime("%Y-%m-%d %H:%M:%S")
    } for click in analytics_data]

    return jsonify({
        'short_url': request.host_url + short_url,
        'original_url': url_entry.original_url,
        'click_count': url_entry.click_count,
        'click_details': analytics_list
    })


if __name__ == '__main__':
    app.run(debug=True)
