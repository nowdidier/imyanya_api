# Use the official Python image
FROM python:3.10-slim

# Update and install necessary packages
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential libssl-dev libffi-dev \
        libopenblas-dev default-libmysqlclient-dev \
        pkg-config curl netcat-traditional \
        gcc g++ gfortran && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /imyanya_api

# Copy the requirements file and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the code into the container
COPY . .

# Create entrypoint script
RUN echo '#!/bin/bash\n\
python manage.py migrate --noinput || true\n\
python manage.py collectstatic --noinput || true\n\
gunicorn --bind 0.0.0.0:8000 --workers 3 --timeout 120 imyanya_api.wsgi:application' > /entrypoint.sh && \
    chmod +x /entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]