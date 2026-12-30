# Small Debian image with Python 3.12 installed
FROM python:3.12-slim

# Working folder for the steps below and for the running app
WORKDIR /app

# Copy the dependency list first, so code changes don't trigger a reinstall
COPY requirements.txt ./

# Install packages without keeping pip's download cache
RUN pip install --no-cache-dir -r requirements.txt

# Copy the code, keeping the app folder so app.main can be imported
COPY app ./app

# Create a non-root user that owns /app, so SQLite can write its file there
RUN useradd appuser && chown -R appuser /app

# Run everything from here on as that user
USER appuser

# Document the port (publish it with -p or in compose.yaml)
EXPOSE 8000

# Start the server, listening on all of the container's network interfaces
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
