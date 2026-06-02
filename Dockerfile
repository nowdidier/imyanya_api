
# Use the official Python image
FROM python:3.10-slim

# Update and install necessary packages

# Use official Python slim image
FROM python:3.10-slim

# Install system dependencies for mysqlclient + netcat (for DB health check)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential libssl-dev libffi-dev \
        libopenblas-dev default-libmysqlclient-dev \
        pkg-config curl netcat-traditional && \
    rm -rf /var/lib/apt/lists/*


# Set the working directory in the container
WORKDIR /myjob_api

# Copy the requirements file and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the code into the container
COPY . .

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

EXPOSE 8000

# Set working directory
WORKDIR /myjob_api

# Install Python dependencies first (Docker cache optimization)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project files
COPY . .

# Make entrypoint executable
RUN chmod +x entrypoint.sh

# Create tmp directory for Firebase credentials
RUN mkdir -p tmp

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
