# 🚀 JobSearchBackend - BE
---
## 📋 Table of Contents

- [📦 Installation Guide](#-installation-guide)
- [⚙️ Service Configuration](#️-service-configuration)

---

## 📦 Installation Guide

### 🔽 Step 1: Clone Project

```bash
# Clone repository
git clone https://github.com/Tam-Vu/JobSearchBackend.git

# Navigate to project directory
cd JobSearchBackend

# Create environment configuration file
cp .env.example .env
```

### ⚙️ Step 2: Environment Configuration

1. Open `.env` file 
2. Fill in all information from the services configured above
3. Save file

### 🚀 Step 3: Launch Application

```bash
# Build and run containers
docker-compose up -d --build
```

### ✅ Step 4: Verification

- 🌐 **Application**: `https://<your-ngrok-domain>/`
- 📖 **API Documentation**: `https://<your-ngrok-domain>/swagger/`
---

## ⚙️ Service Configuration

> ⚠️ **Important Note**: You need to configure all the services below before running the application.

### 📧 1. Email Service (Gmail)

**Required environment variables:**
```env
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=<Your email address>
EMAIL_HOST_PASSWORD=<App Password>
EMAIL_PORT=587
```

**📝 Configuration steps:**

1. **Access Google Account**: Go to [myaccount.google.com](https://myaccount.google.com/)
2. **Enable 2-Factor Authentication**: 
   - Select **Security** 
   - Enable **2-Step Verification**
3. **Create App Password**:
   - In **Security** section, find **App passwords**
   - Create new password for application
   - Use this password for `EMAIL_HOST_PASSWORD`

---

### ☁️ 2. Cloudinary (File Storage)

**Required environment variables:**
```env
CLOUDINARY_CLOUD_NAME=<Cloud Name>
CLOUDINARY_API_KEY=<API Key>
CLOUDINARY_API_SECRET=<API Secret>
```

**📝 Configuration steps:**

1. **Register account**: Visit [cloudinary.com](https://cloudinary.com/)
2. **Get API information**: 
   - Go to **Settings → API Keys**
   - Copy the information: Cloud Name, API Key, API Secret
3. **⚠️ Security configuration**:
   - Go to **Settings → Security**
   - ✅ Enable: **Allow delivery of PDF and ZIP files**

---

### 👥 3. Facebook Login

**Required environment variables:**
```env
SOCIAL_AUTH_FACEBOOK_KEY=<App ID>
SOCIAL_AUTH_FACEBOOK_SECRET=<App Secret>
```

**📝 Configuration steps:**

1. **Create Facebook App**: 
   - Visit [developers.facebook.com](https://developers.facebook.com/)
   - Login and select **My Apps → Create App**
2. **Configure OAuth**:
   - Add **Facebook Login** product
   - Configure **Valid OAuth Redirect URIs** (frontend URL)
3. **Get credentials**:
   - Copy **App ID** and **App Secret**
   - Add to `.env` file

---

### 🔍 4. Google Login

**Required environment variables:**
```env
SOCIAL_AUTH_GOOGLE_OAUTH2_KEY=<Client ID>
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET=<Client Secret>
```

**📝 Configuration steps:**

1. **Create Google Project**: 
   - Visit [console.cloud.google.com](https://console.cloud.google.com/)
   - Create new project
2. **Configure OAuth Consent Screen**:
   - Fill in application information (name, logo, contact email, etc.)
3. **Create OAuth 2.0 Client ID**:
   - Go to **APIs & Services → Credentials → Create credentials → OAuth client ID**
   - Select **Application type**: Web application
   - **Authorized JavaScript origins**: your frontend URL
   - **Authorized redirect URIs**: your frontend redirect URLs
4. **Save credentials**: Copy Client ID and Client Secret to `.env`

---

### 🔥 5. Firebase (Push Notification)

**Required environment variables:**
```env
FIREBASE_API_KEY=<API Key>
FIREBASE_AUTH_DOMAIN=<Auth Domain>
FIREBASE_PROJECT_ID=<Project ID>
FIREBASE_STORAGE_BUCKET=<Storage Bucket>
FIREBASE_MESSAGING_SENDER_ID=<Sender ID>
FIREBASE_APP_ID=<App ID>
FIREBASE_CREDENTIALS_PATH=tmp/firebase-config.json
```

**📝 Configuration steps:**

1. **Create Firebase Project**: 
   - Visit [console.firebase.google.com](https://console.firebase.google.com/)
   - Create new project
2. **Create Service Account** (for Backend):
   - Go to **Project settings → Service accounts → Firebase Admin SDK**
   - Click **Generate new private key** → download JSON file
   - Save file to `tmp/firebase-config.json`
3. **Get Web App Config** (for Frontend):
   - Go to **Project settings → General → Your apps**
   - Click **Web (</>)** icon → **Register app**
   - Copy `firebaseConfig` information to environment variables

> 💡 **Note**: Service Account (step 2) is for server, Web App Config (step 3) is for frontend.

---

### 🌐 6. Ngrok (Development Tunnel)

**Required environment variables:**
```env
NGROK_AUTHTOKEN=<Auth Token>
```

**📝 Configuration steps:**

1. **Register Ngrok**: Visit [dashboard.ngrok.com](https://dashboard.ngrok.com/)
2. **Get Auth Token**: 
   - Go to **Your Authtoken** → copy token
   - Add to `NGROK_AUTHTOKEN` in `.env` file
3. **Get Domain**:
   - Go to **Domains** → copy assigned domain
   - Replace `<ngrok-domain>` in `ngrok.yml` file

---

## 📚 API Documentation

| Type | URL | Description |
|------|-----|-------------|
| 📊 **Swagger UI** | `https://<your-ngrok-domain>/swagger/` | Interactive API interface |
| 📋 **ReDoc** | `https://<your-ngrok-domain>/redoc/` | Detailed API documentation |

---

<div align="center">
  <p>🎉 <strong>Congratulations on successful installation!</strong> 🎉</p>
  <p>If you encounter issues, please check the service configuration steps again.</p>
</div>
