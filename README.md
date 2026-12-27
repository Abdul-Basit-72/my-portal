# Assignment Submission Portal

CSC418 DevOps - Lab Final. A Flask portal that runs in containers and is built, tested and deployed by Jenkins.

Students submit their name, registration number, assignment title and submission URL. Valid submissions are stored in `submissions.json` inside the data directory.

| Variable | Purpose | Value in the container |
|---|---|---|
| `DATA_DIR` | Directory that stores submissions | `/data` |
| `PORT` | Port the portal listens on | `5000` |

## Method 1: Dockerfile

```bash
docker build -t my-portal .
docker run -d --name portal -p 5000:5000 -v portal-data:/data my-portal
docker run --rm my-portal python -m pytest -v
```

Persistence check: save a submission, then run

```bash
docker rm -f portal
docker run -d --name portal -p 5000:5000 -v portal-data:/data my-portal
```

The submission is still listed. Remove this container before using Method 2, because both use port 5000:

```bash
docker rm -f portal
```

## Method 2: Docker Compose

```bash
docker compose up -d --build
docker compose run --rm test
```

Persistence check: save a submission, then run

```bash
docker compose down
docker compose up -d
```

The submission is still listed. `docker compose down -v` also deletes the volume, so all submissions would be lost.

```bash
docker volume ls
docker volume inspect my-portal-submissions
```

## Jenkins

GitHub cannot reach a Jenkins server on localhost, so a smee.io channel relays the webhook. Create a channel at https://smee.io/new and save its address in `jenkins/.env`:

```
WEBHOOK_URL=https://smee.io/your-channel
```

Then start Jenkins and the relay:

```bash
docker compose -f jenkins/compose.yaml up -d --build
```

In the GitHub repository, add a webhook with the channel address as the Payload URL and `application/json` as the content type.

Jenkins opens at http://localhost:8090. The job is a Pipeline that reads the `Jenkinsfile` from this repository. A GitHub webhook starts a build on every push.

| Stage | What it does |
|---|---|
| Versions | Prints the Docker and Compose versions |
| Build | Builds the image, tagged with the build number |
| Test with Docker | Runs the tests with `docker run` |
| Test with Compose | Runs the tests with the Compose `test` service |
| Deploy | Updates the portal, only when both test stages pass |
| Health Check | Waits until the portal is healthy and answers an HTTP request |
| Push Image | Pushes the image to Docker Hub, tagged with the commit SHA |

The Docker Hub login uses the Jenkins credential `dockerhub`. It is never stored in this repository.

If a test fails, Deploy is skipped and the running portal and its data do not change. Test results are published as a JUnit report and test containers are removed after every run.
