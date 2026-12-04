# VisionAI — Image Recognition & Model Serving Platform

[Live demo](https://visionai-model-serving-platform-fro.vercel.app/) · [Interactive API docs](https://visionai-api-8yu1.onrender.com/docs) · [API health](https://visionai-api-8yu1.onrender.com/health)

Upload an image to detect objects with YOLOv8n, view the annotated result, and browse recent detections. Vercel serves the HTML, CSS, and JavaScript frontend. Render runs the FastAPI container and PostgreSQL database.

## Overview

VisionAI allows users to upload an image through a browser-based interface and submit it to a FastAPI backend.

The backend:

1. Decodes the upload into a temporary RGB JPEG for inference.
2. Passes the image to the YOLOv8 inference service.
3. Processes the returned detections.
4. Generates an annotated image.
5. Persists prediction records in PostgreSQL.
6. Returns structured JSON to the frontend.
7. Exposes a history endpoint for retrieving previously stored results.

The frontend consumes the REST API and presents the results through a simple web interface.

This architecture separates the presentation, application/API, inference, and persistence layers, making the project suitable for further deployment and extension.

## Application Preview

The following screenshot shows the application after an image has been processed, including the annotated image, detected objects, confidence values, and prediction history.


![VisionAI Application Preview](visionai-preview.png)

## Key Features

### Image Upload and Processing

- Browser-based image selection and preview
- Multipart file upload through the REST API
- Temporary input processing and server-side annotated image storage
- Support for common image formats
- Annotated output image generation

### REST API

FastAPI provides the application's backend API layer.

The API exposes endpoints for:

- Health checks
- Image prediction
- Prediction history

The API can also be tested interactively through automatically generated Swagger documentation.

### Object Detection Integration

YOLOv8 is integrated as the inference engine.

The application receives model detections and converts them into application-level prediction records containing the detected class and confidence score.

### Persistent Data Storage

PostgreSQL stores prediction history so that application results remain available after refreshing or reopening the frontend.

SQLAlchemy provides the ORM layer between the Python application and PostgreSQL.

### Dynamic Frontend

The frontend communicates with the backend using the browser Fetch API and dynamically updates the interface without requiring a full page reload.

It provides:

- Image preview
- Detection result cards
- Confidence indicators
- Annotated image display
- Historical prediction table
- Manual history refresh

### Containerized Deployment

The project is structured for Docker-based deployment, allowing the backend and PostgreSQL database to run as isolated services.

Docker Compose can be used to orchestrate the application and database together.

## System Architecture

```text
                         Client Browser
                              |
                              | HTTP / REST
                              v
                    +----------------------+
                    |      Frontend        |
                    | HTML / CSS / JS      |
                    +----------+-----------+
                               |
                               | REST API
                               v
                    +----------------------+
                    |     FastAPI API      |
                    |  Application Layer   |
                    +----------+-----------+
                               |
                    +----------+-----------+
                    |                      |
                    v                      v
          +----------------+      +----------------+
          |   YOLOv8       |      |   PostgreSQL   |
          | Inference      |      |   Persistence  |
          +-------+--------+      +----------------+
                  |
                  v
          Annotated Image
                  |
                  +----------------------+
                                         |
                                         v
                              JSON Response / UI
```

## Request Flow

```text
User uploads image
        |
        v
Frontend creates multipart/form-data request
        |
        v
POST /predict
        |
        v
FastAPI receives request
        |
        v
Input converted to a temporary JPEG
        |
        v
YOLOv8 performs inference
        |
        v
Detections processed by backend
        |
        +----------------------+
        |                      |
        v                      v
Annotated image          Prediction records
                              |
                              v
                         PostgreSQL
        |
        v
JSON response
        |
        v
Frontend renders results
        |
        v
GET /history
        |
        v
Historical records displayed
```

## Technology Stack

| Layer | Technology |
|---|---|
| Backend Language | Python |
| API Framework | FastAPI |
| Application Server | Uvicorn |
| ORM | SQLAlchemy |
| Database | PostgreSQL |
| Database Driver | psycopg2 |
| Inference Engine | YOLOv8 / Ultralytics |
| Frontend | HTML, CSS, JavaScript |
| HTTP Communication | Fetch API / REST |
| Configuration | python-dotenv |
| API Documentation | Swagger UI / OpenAPI |
| Containerization | Docker |
| Service Orchestration | Docker Compose |

## Project Structure

```text
visionai-model-serving-platform/
├── backend/             # FastAPI routes, inference, and database models
├── frontend/            # Static UI, Vercel build script and config
├── uploads/             # Sample images and local annotated results
├── visionai-preview.png
├── yolov8n.pt           # Model weights used by the API
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── render.yaml          # API and PostgreSQL Blueprint
```

The `uploads/` directory contains application-generated image files. For a public repository, avoid committing sensitive or unnecessary uploaded user data.

## Backend Architecture

The backend is organized around clear responsibilities.

### `backend/main.py`

Responsible for:

- FastAPI application initialization
- API route definitions
- Startup database initialization
- Image upload handling
- Prediction request processing
- Prediction history retrieval
- Static serving of uploaded/annotated images
- CORS configuration

### `backend/model.py`

Responsible for:

- Loading the YOLOv8 model
- Running inference
- Processing detections
- Producing annotated image output

### `backend/database.py`

Responsible for:

- PostgreSQL connection configuration
- SQLAlchemy engine creation
- Session management
- ORM model definition
- Database table initialization

This separation keeps API routing, inference logic, and persistence concerns independent from one another.

## API Endpoints

### `GET /`

Returns a basic application status response.

Example:

```json
{
  "message": "AI Vision Platform API is running",
  "status": "healthy"
}
```

### `POST /predict`

Accepts an image using multipart form data and performs object detection.

Example request:

```text
POST /predict
Content-Type: multipart/form-data
```

Example response:

```json
{
  "filename": "example.jpg",
  "predictions": [
    {
      "class": "cat",
      "confidence": 0.87
    },
    {
      "class": "person",
      "confidence": 0.56
    }
  ],
  "annotated_image": "uploads/predicted_ef5be680fe544cf988b4944db1391941.jpg",
  "status": "success"
}
```

### `GET /history`

Returns the latest 50 detections in descending timestamp order. Each detected object produces a row. An image with no detections adds no rows. The demo shares this history, including filenames, across visitors.

Example response:

```json
{
  "status": "success",
  "count": 2,
  "data": [
    {
      "id": 2,
      "filename": "example.jpg",
      "prediction": "cat",
      "confidence": 0.87,
      "timestamp": "2026-05-30T11:29:35.062451"
    },
    {
      "id": 1,
      "filename": "example.jpg",
      "prediction": "person",
      "confidence": 0.56,
      "timestamp": "2026-05-30T11:29:35.062451"
    }
  ]
}
```

### `GET /health`

Provides a service health check.

Example:

```json
{
  "status": "healthy",
  "service": "AI Vision Platform"
}
```

## API Documentation

FastAPI automatically generates OpenAPI documentation.

Once the backend is running, Swagger UI is available at:

```text
http://127.0.0.1:8000/docs
```

The documentation can be used to test endpoints independently of the frontend.

## Database Design

The application uses PostgreSQL for persistent prediction storage.

The primary table is:

```text
predictions
```

### Schema

| Column | Type | Purpose |
|---|---|---|
| `id` | Integer | Primary key |
| `filename` | String | Uploaded image filename |
| `prediction` | String | Detected object class |
| `confidence` | Float | Detection confidence |
| `timestamp` | DateTime | Prediction creation time |

The application uses SQLAlchemy's ORM to represent this table as a Python model.

At application startup, the database initialization logic creates the required table if it does not already exist.

## Frontend Architecture

The frontend is intentionally lightweight and does not require a JavaScript framework.

### HTML

Defines the application structure:

- Navigation
- Upload interface
- Image preview
- Results section
- History section
- Footer

### CSS

Provides:

- Layout
- Responsive behavior
- Buttons
- Cards
- Tables
- Confidence indicators
- Navigation styling

### JavaScript

Provides the client-side application logic.

Responsibilities include:

- File selection
- Image preview
- API communication
- Loading states
- Rendering prediction results
- Rendering prediction history
- Timestamp formatting
- Error handling
- Manual history refresh

## Data Persistence

Prediction results are persisted independently of the frontend.

For every detected object, the backend creates a database record containing the filename, detected class, confidence score, and timestamp.

This means refreshing the browser does not remove application history.

The persistence flow is:

```text
Prediction
    |
    v
FastAPI
    |
    v
SQLAlchemy Session
    |
    v
PostgreSQL
    |
    v
GET /history
    |
    v
Frontend
```

## Error Handling

The application includes error handling at both the backend and frontend layers.

### Backend

Database operations use transaction handling:

```text
Database operation
       |
       +---- success ----> commit
       |
       +---- failure ----> rollback
```

Database sessions are closed after requests to avoid leaving connections open.

### Frontend

The frontend checks HTTP responses and catches failed requests. When an API request fails, an appropriate error message is displayed instead of leaving the interface in an inconsistent state.

## Run locally

Install Git, Docker with Compose, and Python 3 for the static file server. The API image uses Python 3.11 and CPU builds of PyTorch and torchvision.

```sh
git clone https://github.com/VIKASSAGAR891/visionai-model-serving-platform.git
cd visionai-model-serving-platform
```

Create a local `.env` file in the repository root. Choose a local database password.

```dotenv
DB_USER=postgres
DB_PASSWORD=replace_with_a_local_password
DB_NAME=aivision
DB_PORT=5432
```

Start PostgreSQL and the API, then serve the frontend from the same directory.

```sh
docker compose up --build -d
python -m http.server 5500 --bind 127.0.0.1 --directory frontend
```

Open the [local frontend](http://127.0.0.1:5500/) or [local API docs](http://127.0.0.1:8000/docs). Compose waits for PostgreSQL, and the API creates its table on startup. Stop the frontend with Ctrl+C and run `docker compose down` to stop the containers. The named volume retains the database.

## Hosted deployment

| Component | Source | Configuration |
|---|---|---|
| Vercel frontend | `main`, root directory `frontend` | Set `API_BASE_URL` to the Render HTTPS origin. [vercel.json](frontend/vercel.json) runs `node build.mjs` and publishes `dist/`. Rebuild after changing the variable. |
| Render API | `deploy/vercel-render`, repository root | [render.yaml](render.yaml) builds the Docker image, configures `/health`, and supplies the database connection. Set `ALLOWED_ORIGINS` to the exact Vercel origin without a trailing slash. |
| Render PostgreSQL | `visionai-db` in the same Blueprint | The API uses the internal `DATABASE_URL`. Each row stores the original filename, class, numeric confidence, and timestamp. |

To reproduce the deployment, create the Render Blueprint first and copy the API URL into the Vercel project. Once Vercel assigns the frontend domain, save that origin on Render and redeploy the API. Publish future changes to the branch each service tracks.

The free API can take about a minute to wake after inactivity. Annotated JPEGs use the service filesystem and can disappear on restart, redeploy, or spin-down. Free Render PostgreSQL expires 30 days after creation. [Render free-tier details](https://render.com/docs/free)

## Verify a deployment

Run this from the repository root. In Windows PowerShell, use `curl.exe` for the command.

```sh
curl -F "file=@uploads/car-967387_1280.png" https://visionai-api-8yu1.onrender.com/predict
```

The response includes a list of detections and an `annotated_image` path relative to the API origin. Open that path to view the JPEG, then refresh the live demo's history to see the filename and class. The API accepts decodable images up to 16 megapixels.

## Testing Strategy

The API can be tested independently using Swagger UI.

Recommended testing areas include:

### API Tests

- `GET /`
- `GET /health`
- `POST /predict`
- `GET /history`

### Database Tests

- Successful prediction insertion
- Transaction rollback
- History retrieval
- Timestamp persistence

### Frontend Tests

- Image selection
- Image preview
- Successful API request
- Prediction rendering
- History rendering
- Refresh functionality
- API error handling

### Integration Testing

A complete integration test should verify:

```text
Upload image
    ↓
FastAPI
    ↓
YOLOv8 inference
    ↓
PostgreSQL insertion
    ↓
API response
    ↓
Frontend rendering
    ↓
History retrieval
```

## Design Decisions

### FastAPI

FastAPI was selected to provide a lightweight, high-performance Python API layer with automatic OpenAPI documentation and straightforward request handling.

### PostgreSQL

PostgreSQL provides reliable persistent storage for prediction records and represents a production-oriented alternative to storing application state only in local files.

### SQLAlchemy

SQLAlchemy separates application-level database operations from raw SQL and provides structured ORM-based database access.

### Vanilla JavaScript

The frontend uses standard JavaScript and the Fetch API rather than introducing a frontend framework. This keeps the application lightweight while demonstrating direct REST API integration.

### Docker

Docker provides a consistent runtime environment and makes the application easier to reproduce across development and deployment environments.

## Future Improvements

The architecture can be extended with:

1. Authentication and authorization
2. API versioning
3. Pagination for prediction history
4. Search and filtering of historical predictions
5. Batch image processing
6. Configurable confidence thresholds
7. Model selection and model versioning
8. Automated unit and integration testing
9. CI/CD using GitHub Actions
10. API rate limiting
11. Application monitoring and structured logging
12. Automated deployment smoke tests
13. Object storage for uploaded images
14. Background task processing for large inference workloads
15. Database migrations using Alembic

## Engineering Highlights

This project demonstrates software engineering concepts across multiple layers:

- Separation of application responsibilities
- RESTful API design
- ORM-based persistence
- Relational database integration
- Client-server communication
- File handling
- Transaction management
- Error handling
- Environment-based configuration
- API documentation
- Containerization
- Service orchestration
- Deployment-oriented application structure

The machine learning model is therefore treated as one component within a broader software system rather than as the entire application.

## Project Objective

The objective of VisionAI is to build a practical, maintainable software system around an image inference service.

The project combines:

```text
Frontend
   +
REST API
   +
Inference Service
   +
Relational Database
   +
Containerized Runtime
```

This provides a foundation that can be extended into a production-style computer vision service.



## Author

**Vikas Narlakanti**
