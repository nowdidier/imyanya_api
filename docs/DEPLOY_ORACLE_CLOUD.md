# Deploy `imyanya_api` on Oracle Cloud Infrastructure (OCI)

This guide deploys the project to an **Oracle Linux 8/9 Compute VM** with:

- Docker + Docker Compose
- Nginx reverse proxy
- Let's Encrypt TLS certificate
- Systemd auto-start for the stack

It is written for this repository's current architecture (Django + MySQL + Redis + Celery + Docker Compose).

---

## 0) Architecture used in this deployment

- `backend` service (Django + Gunicorn) from `Dockerfile`
- `db` service (MySQL 8)
- `redis` service
- `celery-worker` service (worker + beat)
- Optional `ngrok` service (recommended to disable in production)

The main compose file already defines these services.

---

## 1) Prerequisites

Prepare these before you start:

1. **Oracle Cloud account** with permission to create Compute, VCN, and Block Volume resources.
2. **A domain name** you control (for HTTPS), for example `api.example.com`.
3. **Local SSH keypair** (`~/.ssh/id_rsa` + `id_rsa.pub`) to access the VM.
4. API credentials for required external services used by this app:
   - Cloudinary
   - Gmail SMTP app password
   - Facebook OAuth
   - Google OAuth
   - Firebase
   - SMS provider key

---

## 2) Create a VM in OCI

1. In OCI Console, open **Compute → Instances → Create instance**.
2. Name: `imyanya-api-prod`.
3. Image: **Oracle Linux 8** or **Oracle Linux 9**.
4. Shape: at least `VM.Standard.E2.1.Micro` for testing, larger for production.
5. Networking:
   - Place it in a VCN/subnet with public internet access.
   - Ensure subnet route table has Internet Gateway route.
6. Add your **public SSH key** in the creation form.
7. Create instance.

After creation, note:

- Public IP of the instance
- Private IP of the instance

---

## 3) Configure OCI network security rules

Open required ports at the VCN/subnet security list or NSG level:

- TCP 22 (SSH)
- TCP 80 (HTTP)
- TCP 443 (HTTPS)

> Keep MySQL/Redis ports private (do not expose 3306/3307/6379 publicly).

---

## 4) Connect to VM and install base packages

From your local machine:

```bash
ssh -i ~/.ssh/<private-key> opc@<OCI_PUBLIC_IP>
```

On the VM:

```bash
sudo dnf -y update
sudo dnf -y install git curl wget vim
```

---

## 5) Install Docker Engine + Compose plugin

On Oracle Linux:

```bash
sudo dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo dnf -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo usermod -aG docker opc
```

Apply new group membership:

```bash
exit
ssh -i ~/.ssh/<private-key> opc@<OCI_PUBLIC_IP>
```

Validate:

```bash
docker --version
docker compose version
```

---

## 6) Clone repository on VM

```bash
cd ~
git clone https://github.com/BuiKhanhHuy/imyanya_api.git
cd imyanya_api
```

---

## 7) Create production `.env`

Create `.env` in repository root and set all required values.

Use this template and replace placeholders:

```env
APP_ENV=production
DEBUG=False
APPEND_SLASH=True

ALLOWED_HOSTS=api.example.com,<OCI_PUBLIC_IP>
CSRF_TRUSTED_ORIGINS=https://api.example.com

WEB_JOB_SEEKER_CLIENT_URL=https://www.imyanya.com
WEB_EMPLOYER_CLIENT_URL=https://www.imyanya.com

# MySQL (docker db service)
DB_NAME=imyanya_db
DB_USER=root
DB_PASSWORD=<strong-db-password>
DB_HOST=db
DB_PORT=3306

# Redis (docker redis service)
REDIS_URL=redis://:<redis-password>@redis:6379/0
SERVICE_REDIS_HOST=redis
SERVICE_REDIS_PORT=6379
SERVICE_REDIS_USERNAME=default
SERVICE_REDIS_PASSWORD=<redis-password>
SERVICE_REDIS_DB=0

# SMTP
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=<email@example.com>
EMAIL_HOST_PASSWORD=<gmail-app-password>

# Cloudinary
CLOUDINARY_CLOUD_NAME=<cloud-name>
CLOUDINARY_API_KEY=<api-key>
CLOUDINARY_API_SECRET=<api-secret>

# Social login
SOCIAL_AUTH_FACEBOOK_KEY=<facebook-app-id>
SOCIAL_AUTH_FACEBOOK_SECRET=<facebook-app-secret>
SOCIAL_AUTH_GOOGLE_OAUTH2_KEY=<google-client-id>
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET=<google-client-secret>

# Firebase web config
FIREBASE_API_KEY=<firebase-api-key>
FIREBASE_AUTH_DOMAIN=<firebase-auth-domain>
FIREBASE_PROJECT_ID=<firebase-project-id>
FIREBASE_STORAGE_BUCKET=<firebase-storage-bucket>
FIREBASE_MESSAGING_SENDER_ID=<firebase-messaging-sender-id>
FIREBASE_APP_ID=<firebase-app-id>
FIREBASE_MEASUREMENT_ID=<firebase-measurement-id>

# Firebase Admin JSON as one-line JSON string
FIREBASE_SERVER_CONFIG={"type":"service_account",...}

# SMS
SMS_API_KEY=<sms-api-key>

# If ngrok service is still enabled
NGROK_AUTHTOKEN=<ngrok-token>
```

> Production tip: remove `ngrok` service from compose or keep it disabled.

---

## 8) Prepare production compose override (disable ngrok, no db public port)

Create `docker-compose.prod.yaml`:

```yaml
services:
  db:
    ports: []

  redis:
    ports: []

  ngrok:
    profiles: ["disabled"]
```

Run stack with both files (`docker-compose.yaml` + override):

```bash
docker compose -f docker-compose.yaml -f docker-compose.prod.yaml up -d --build
```

Check status:

```bash
docker compose -f docker-compose.yaml -f docker-compose.prod.yaml ps
```

Check logs:

```bash
docker compose -f docker-compose.yaml -f docker-compose.prod.yaml logs -f backend
```

---

## 9) Verify application health before exposing publicly

From VM:

```bash
curl -I http://127.0.0.1:8000/api/common/health/
```

Expected: HTTP 200/204 depending on endpoint implementation.

---

## 10) Install and configure Nginx reverse proxy

Install Nginx:

```bash
sudo dnf -y install nginx
sudo systemctl enable --now nginx
```

Create config:

```bash
sudo tee /etc/nginx/conf.d/imyanya_api.conf > /dev/null <<'NGINX'
server {
    listen 80;
    server_name api.example.com;

    client_max_body_size 50M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300;
    }
}
NGINX
```

Validate and reload:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

---

## 11) Point DNS to OCI VM

At your DNS provider, create:

- Type `A`
- Name `api` (or your chosen subdomain)
- Value `<OCI_PUBLIC_IP>`
- TTL `300`

Wait for DNS propagation, then check:

```bash
dig +short api.example.com
```

---

## 12) Enable HTTPS with Let's Encrypt

Install Certbot:

```bash
sudo dnf -y install certbot python3-certbot-nginx
```

Request certificate:

```bash
sudo certbot --nginx -d api.example.com
```

Choose redirect to HTTPS when prompted.

Test auto-renew:

```bash
sudo certbot renew --dry-run
```

---

## 13) Make containers auto-start on VM reboot (systemd)

Create unit file:

```bash
sudo tee /etc/systemd/system/imyanya-api.service > /dev/null <<'UNIT'
[Unit]
Description=imyanya api docker compose stack
Requires=docker.service
After=docker.service network-online.target

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/opc/imyanya_api
ExecStart=/usr/bin/docker compose -f docker-compose.yaml -f docker-compose.prod.yaml up -d
ExecStop=/usr/bin/docker compose -f docker-compose.yaml -f docker-compose.prod.yaml down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
UNIT
```

Enable service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now imyanya-api.service
sudo systemctl status imyanya-api.service
```

---

## 14) Post-deployment checklist

Run these checks:

```bash
# container status
docker compose -f docker-compose.yaml -f docker-compose.prod.yaml ps

# backend health endpoint
curl -I https://api.example.com/api/common/health/

# swagger
curl -I https://api.example.com/swagger/
```

Also verify:

1. OAuth callback URLs are updated to production domain.
2. `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` include real domain.
3. Firewall/security rules do not expose database/redis to internet.
4. Backups are configured for MySQL volume.

---

## 15) Update workflow (future deployments)

When you push new code:

```bash
cd ~/imyanya_api
git pull

docker compose -f docker-compose.yaml -f docker-compose.prod.yaml up -d --build

docker compose -f docker-compose.yaml -f docker-compose.prod.yaml ps
```

If migrations are needed, backend entrypoint already runs migration on start.

---

## 16) Optional: OCI managed alternatives

If you want managed services later:

- Move MySQL to **OCI MySQL Database Service**.
- Move Redis to **OCI Cache** (if available in your region) or managed Redis elsewhere.
- Deploy containers to **OCI Container Instances** or **OKE**.
- Store secrets in **OCI Vault** instead of plain `.env`.

This reduces ops burden and improves production resilience.
