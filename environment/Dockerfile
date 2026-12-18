FROM python:3.12-slim

WORKDIR /app
COPY app/ /app/

# The hidden tests are NOT part of the image. The harness copies tests/
# into the container only after the agent has finished.
