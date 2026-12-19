# UAE Tourism Intelligence

A Streamlit web app for exploring hotel bookings across the UAE. You can log in, view price and cancellation trends, search and manage booking records, watch login activity and suspected fraud, and ask an AI assistant questions about the data. It is built for the CST1510 coursework and for anyone who wants a small example of a login-protected data app.

**Data:** 2,000 simulated hotel bookings (synthetic, not real) made by `make_dataset.py` and saved in `DATA/raw.csv`. There is no outside source or link, because the data is generated.

**Live app:** _add the Streamlit Community Cloud link here after deploying_

## Run it

Needs Python 3.10 or newer.

```
python -m pip install -r requirements.txt
python load_data.py                 # put DATA/raw.csv into the database
python -m streamlit run main.py     # start the app
```


`DATA/raw.csv` is already in the repository. Run `python make_dataset.py` only if you want to rebuild it (the same seed gives the same data), then run `python load_data.py` again.

### The Ask the AI page

The assistant uses a free API key from [console.groq.com](https://console.groq.com).

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
2. Put your key between the quotes after `AI_API_KEY`.
3. Restart the app.

Never upload `secrets.toml`. It is listed in `.gitignore`. Without a key, the page just shows these instructions and the rest of the app works normally.

## What is in the app

| Sidebar section | Page | What it does |
|---|---|---|
| Home | Home | Welcome page with a short guide to each section |
| AI & Data Science | Dashboard | Filter by emirate, hotel class and booking channel; see bookings, prices, revenue, cancellations and fraud in charts |
| IT Operations | Data Explorer | Browse, search and sort the booking records |
| IT Operations | Manage Records | Add, edit and delete bookings |
| Cybersecurity | Security Monitor | Login attempts, locked-out usernames and suspected fraud by channel, payment method and booking lead time |
| AI Assistant | Ask the AI | Chatbot that answers questions about all of the above |

Pages are only visible after logging in. Logged-out visitors see only the login page.

## What is in the project

| File or folder | Job |
|---|---|
| `main.py` | Starts the app, builds the sidebar menu and the log out button |
| `views/` | One file per page: `login.py`, `home.py`, `dashboard.py`, `data.py`, `manage.py`, `security.py`, `ask_ai.py` |
| `app_model/db.py` | Opens the SQLite database |
| `app_model/schema.py` | Creates the tables |
| `app_model/users.py` | Registering, logging in, password hashing, login log and lockout |
| `app_model/records.py` | Reading, adding, editing and deleting bookings |
| `app_model/session.py` | Keeps track of who is logged in |
| `app_model/ai.py` | Builds the data summary and talks to the AI service |
| `make_dataset.py` | Generates the synthetic bookings into `DATA/raw.csv` |
| `load_data.py` | Copies `DATA/raw.csv` into the database (safe to run again) |
| `DATA/raw.csv` | The booking data |
| `tests/` | Automatic tests |
| `requirements.txt` | The packages the app needs |
| `.streamlit/secrets.toml.example` | Template for the private key file |

The database file `DATA/app.db` is created on your computer by `load_data.py`. It is not uploaded to GitHub.

## Security in short

- Passwords are hashed with bcrypt (with a salt) and never stored as text.
- After 5 failed logins within 15 minutes, that username is locked for 15 minutes.
- All database queries use `?` placeholders, which blocks SQL injection.
- The API key lives in `.streamlit/secrets.toml` (or an environment variable), never in the code.
- The AI only receives summary numbers: no usernames and no password hashes.

## Tests

```
python -m pytest
```

Run it from the project folder. The tests use a temporary in-memory database, so they never touch `DATA/app.db`.