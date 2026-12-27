# Distributed Job Runner

**Software Engineering Internship at S4E · September 2025**  
University of Sussex · BSc Computer Science with Artificial Intelligence

![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-37814A?logo=celery&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-CC4E00?logo=rabbitmq&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![Docker](https://img.shields.io/badge/Docker-1675CC?logo=docker&logoColor=white)

I built this full-stack application during my internship at S4E, just after my first year at university. You can submit a command or a web crawl from the React interface, follow its progress and come back to check the result.

The main question I worked on was how to handle a job that takes longer than a normal API request. I used **FastAPI**, **RabbitMQ** and a separate **Celery worker** so the API can return a run ID while the job runs in the background.

**Project history** · I started the project in September 2025 and worked on the [backend](https://github.com/aybikemutlu/distributed-job-runner/commit/9bdfa1d385ea4e4e2c9cbb53766d2ad68386a8a1) and [frontend](https://github.com/aybikemutlu/distributed-job-runner/commit/bfeabcd824e06a0e14b299eb4f25094c35ebb92d) in separate repositories. In December 2026, I combined them here, keeping the original commits.

[How it works](#how-it-works) · [Tech stack](#tech-stack) · [What I learned](#what-i-learned)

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

## What I learned

This was my first serious software project. At the beginning, there were so many things I didn't know and I spent a lot of time trying to figure out where to start and learn the new concepts. What helped me was picking one small goal at a time. I still remember getting my first command to run in the worker and seeing the result come back through the API. It reminded me that I can learn most of the things I want to learn, even when I have no idea where to start.

Building the URL table taught me something more specific about designing an API. During the backend part of my internship, I only needed to store **how many URLs** the crawler found. Later, when I started working on the frontend, I needed to show **which URLs** it found. I had the count and a summary of the run, but no list of URLs to put in the table.

This made me realise how much a small change in the UI can affect the database design and the API. If I started again, I would sketch the screens first and write an example JSON response for each one before deciding what to store.

### Current limitations and next steps

- **Local use only** — The API can run commands in the worker container and has no authentication. Keep it isolated and only crawl sites you have permission to access.
- **URL table** — The UI includes controls for server-side pagination and filtering. To make them work, I still need to store individual URLs and add a paginated API endpoint.
- **Command output** — The results page can show the raw JSON. The formatted view expects `output`, while the API returns `stdout` and `stderr` separately.
- **History** — The list of recent jobs is specific to the browser. A database-backed history endpoint would make it available across devices.
- **Development setup** — Docker Compose runs the backend services. The React frontend still runs separately with Vite.

---

## Author

**Aybike Mutlu**  
[GitHub](https://github.com/aybikemutlu) · [LinkedIn](https://www.linkedin.com/in/aybike-mutlu-387213245/)
