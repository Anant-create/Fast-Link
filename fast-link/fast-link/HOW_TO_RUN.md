# How to Run Fast Link Locally

## What was fixed
1. `requirements.txt` — removed broken/unnecessary packages (contourpy, matplotlib, numpy, etc. that were causing build errors)
2. `app.py` — added Redis fallback (app now works even WITHOUT Redis installed)
3. `config.py` — added safe default values so missing .env doesn't crash the app
4. Added `.env` file, `create_db.py` helper

---

## One-time Setup (do this once)

### Step 1 — Open terminal in the project folder
```
cd path\to\fast-link-master
```

### Step 2 — Create virtual environment
```
python -m venv .venv
```

### Step 3 — Activate virtual environment
```
.venv\Scripts\activate
```
You should see `(.venv)` at the start of your terminal line.

### Step 4 — Install packages
```
pip install -r requirements.txt
```
This will now install QUICKLY with no errors.

### Step 5 — Create the database (run only once)
```
python create_db.py
```
This creates a file called `fastlink.db` in your project folder. That's your database!

---

## Running the App (every time)

```
flask run
```

Open your browser and go to: http://127.0.0.1:5000

---

## Testing the App

### 1. Shorten a URL
Open a new terminal and run:
```
curl -X POST http://127.0.0.1:5000/shorten -H "Content-Type: application/json" -d "{\"url\": \"https://google.com\"}"
```

Or use Postman:
- Method: POST
- URL: http://127.0.0.1:5000/shorten
- Body (JSON): { "url": "https://google.com" }

### 2. Use the short URL
Copy the `short_url` from the response and paste it in your browser.

### 3. View analytics
```
GET http://127.0.0.1:5000/analytics/<short_url_code>
```

---

## Note about Redis
Redis is a caching tool. The app works perfectly WITHOUT Redis installed.
If you want to add Redis later, install it and update REDIS_URL in .env.
