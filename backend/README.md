## Amora backend (Django + DRF)

### Quickstart

#### Option A: Docker (recommended on Python 3.14)

```bash
cd backend
docker compose up --build
```

Then open:

- `http://127.0.0.1:8000/debug/survey`

#### Option B: Local (requires Python 3.13 recommended)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 manage.py migrate
python3 manage.py runserver
```

### Local debug pages

- Survey page: `http://127.0.0.1:8000/debug/survey`

