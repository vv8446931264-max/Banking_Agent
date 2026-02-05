# Pre-Deployment Checklist

## Google Cloud Setup
- [ ] Created Google Cloud account
- [ ] Created a new project (note the project ID)
- [ ] Enabled billing on the project
- [ ] Installed Google Cloud SDK
- [ ] Ran `gcloud auth login` successfully

## Environment Setup
- [ ] Created `.env` file from `.env.example`
- [ ] Set `GEMINI_API_KEY` in `.env`
- [ ] Set `GCP_PROJECT_ID` environment variable (or be ready to enter it when prompted)

## Files Ready
- [ ] `backend/` directory with Dockerfile
- [ ] `frontend/` directory with Dockerfile

## Deploy

**Windows:**
```cmd
easy-deploy.bat
```

**macOS/Linux:**
```bash
chmod +x deploy.sh
./deploy.sh
```

## Expected Timeline
- Setting project + enabling APIs: ~30 seconds
- Backend build: 3-5 minutes
- Frontend build: 2-3 minutes
- Backend deploy: 2-3 minutes
- Frontend deploy: 2-3 minutes
- **Total: ~10-15 minutes**

## Troubleshooting
- **Auth error** — Run `gcloud auth login` again
- **Project error** — Double-check your GCP project ID
- **API key error** — Verify your Gemini API key is valid
- **Build error** — Check Dockerfiles are in the correct folders
- **Permission error** — Run terminal as Administrator (Windows)
