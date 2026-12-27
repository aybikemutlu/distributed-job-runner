# Distributed Job Runner

**Software Engineering Internship at S4E · September 2025**

*Python · FastAPI · Celery · RabbitMQ · PostgreSQL · React · Docker*

I built this full-stack application during my internship at S4E, after my first year studying Computer Science with Artificial Intelligence at the University of Sussex. It lets you submit a job from a React interface, follow its progress and check the result once it finishes.

The main question I worked on was how to handle a job that takes longer than a normal API request. For example, if a website takes a minute to crawl, the user should still be able to leave the page and come back to the result. I used **FastAPI**, **RabbitMQ** and a separate **Celery worker** so the API can return a run ID while the job runs in the background.

[How it works](#how-it-works) · [Tech stack](#tech-stack) · [Local setup](#local-setup) · [What I learned](#what-i-learned)

## What I built

| Feature | How it works |
| --- | --- |
| Command execution | The worker runs a command from a small allowlist and saves standard output, standard error and the exit code. |
| Web crawling | The worker uses Katana to process a website and saves the target, URL count and exit code. |
| Job monitoring | Each run has a unique ID, status and timestamps. The details page checks for updates every two seconds while a job is active. |
| Run history | The browser keeps up to 100 recent run IDs in local storage. The UI uses those IDs to retrieve job details from PostgreSQL through the API. |

## How it works

```mermaid
flowchart TD
    UI["React UI"] -->|Submit job| API["FastAPI"]
    API -->|Save queued run| DB[("PostgreSQL")]
    API -->|Queue task with run ID| MQ["RabbitMQ"]
    MQ -->|Deliver task| W["Celery worker"]
    W -->|Update status and result| DB
    DB -->|Read run details| API
    API -->|Return run ID or result| UI
```

I kept the API and the worker in separate Docker containers. The API handles HTTP requests and the worker executes jobs. They share the same run record, so I can follow a job from `queued` to `running` and finally to `success` or `failed`.

### REST API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/v1/jobs/command` | Queue a command |
| POST | `/api/v1/jobs/crawl` | Queue a crawl |
| GET | `/api/v1/runs/{run_id}` | Check status, input, timestamps and errors |
| GET | `/api/v1/runs/{run_id}/result` | Retrieve the stored JSON result |
| GET | `/healthz` | Check API and database connectivity |

## Tech stack

| Area | Technologies |
| --- | --- |
| [Backend](backend/app/app/) | Python 3.11, FastAPI, Pydantic for request validation, Uvicorn |
| [Background jobs](backend/app/tasks/) | Celery for asynchronous task processing, RabbitMQ as the message broker, Katana |
| [Data storage](backend/app/db/) | PostgreSQL, SQLAlchemy ORM, psycopg2 |
| [Frontend](frontend/src/) | JavaScript, React, Vite, Material UI, MUI X Data Grid, React Router, React Hook Form |
| [API integration](frontend/src/api/) | Axios for HTTP requests, TanStack Query (React Query) for fetching and polling |
| [Development environment](backend/compose.yaml) | Docker, Docker Compose, npm, ESLint |

## Local setup

This is an internship prototype for local development. The API has no authentication and can run commands in the worker container. Keep the services on an isolated development machine and only use websites you have permission to crawl.

You will need Docker with Docker Compose, Node.js 22.12+ and npm. Start from the repository root.

### 1. Configure the backend

```bash
cd backend
cp -n .env.example .env
```

Open `backend/.env` and set separate values for `POSTGRES_PASSWORD` and `RABBITMQ_DEFAULT_PASS`. If you already have a local setup, keep your existing credentials. The [example file](backend/.env.example) shows the other settings.

### 2. Start the backend services

Use the same terminal in `backend/`.

```bash
docker compose up --build
```

Once the services are ready, check [API health](http://localhost:8000/healthz) and open the [Swagger UI](http://localhost:8000/docs) to explore the OpenAPI schema.

### 3. Start the frontend

Open a second terminal at the repository root.

```bash
cd frontend
npm ci
npm run dev
```

Open the local address printed by Vite. The [development proxy](frontend/vite.config.js) forwards requests under `/api` to FastAPI on port 8000. To create a frontend build, run `npm run build` in `frontend/`.

### 4. Follow one job

In the command form, enter `pwd`. The API returns a run ID and the UI opens the details page. Once the job finishes, look for the worker's working directory in `stdout` and an exit code of `0`. You can use the same run ID in Swagger UI to compare the status and result responses.

## What I learned

One of the biggest lessons for me came when I started building the URL table. During the backend part of my internship, I only needed to store **how many URLs** the crawler found. Later, when I started working on the frontend, I needed to show **which URLs** it found. I had the count and a summary of the run, but no list of URLs to put in the table.

This made me realise how much a small change in the UI can affect the database design and the API. If I started again, I would sketch the screens first and write an example JSON response for each one before deciding what to store.

### Current limitations and next steps

- **URL table** — The UI includes controls for server-side pagination and filtering. To make them work, I still need to store individual URLs and add a paginated API endpoint.
- **Command output** — The results page can show the raw JSON. The formatted view expects `output`, while the API returns `stdout` and `stderr` separately.
- **History** — The list of recent jobs is specific to the browser. A database-backed history endpoint would make it available across devices.
- **Development setup** — Docker Compose runs the backend services. The React frontend still runs separately with Vite.

---

I originally developed the [backend](https://github.com/aybikemutlu/distributed-job-runner/commit/9bdfa1d385ea4e4e2c9cbb53766d2ad68386a8a1) and [frontend](https://github.com/aybikemutlu/distributed-job-runner/commit/bfeabcd824e06a0e14b299eb4f25094c35ebb92d) in separate repositories. In December 2026, I brought them together here and kept the original Git history.
