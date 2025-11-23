# Deployment Guide for Render

This guide will help you deploy the Spotify Popularity Tracker to Render.

## Prerequisites

- GitHub account with your code pushed
- Render account (sign up at https://render.com)
- Spotify API credentials
- SendGrid account (or other SMTP service)

## Step 1: Create PostgreSQL Database on Render

1. Go to your Render Dashboard: https://dashboard.render.com
2. Click "New +" → "PostgreSQL"
3. Configure:
   - **Name**: `spotify-tracker-db` (or any name you prefer)
   - **Database**: `spotify_tracker`
   - **User**: `spotify_tracker_user`
   - **Region**: Choose closest to you
   - **Plan**: Free
4. Click "Create Database"
5. **Important**: Copy the "Internal Database URL" - you'll need this later

## Step 2: Create Web Service

1. In Render Dashboard, click "New +" → "Web Service"
2. Connect your GitHub repository:
   - Click "Connect GitHub"
   - Authorize Render
   - Select your repository: `ckcoyle/spotify-popularity-tracker`
3. Configure the service:
   - **Name**: `spotify-popularity-tracker` (or any name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Plan**: Free

4. Add Environment Variables:
   Click "Advanced" → "Add Environment Variable" and add:

   ```
   FLASK_SECRET_KEY=<generate a random secret key>
   SPOTIFY_CLIENT_ID=<your spotify client id>
   SPOTIFY_CLIENT_SECRET=<your spotify client secret>
   SMTP_HOST=smtp.sendgrid.net
   SMTP_PORT=587
   SMTP_USER=apikey
   SMTP_PASSWORD=<your sendgrid api key>
   SMTP_FROM_EMAIL=<your verified email>
   SCHEDULER_TIMEZONE=UTC
   POPULARITY_FETCH_TIME=09:00
   REPORT_SEND_TIME=10:00
   DATABASE_URL=<paste the Internal Database URL from Step 1>
   ```

5. Click "Create Web Service"

## Step 3: Create Background Worker

1. In Render Dashboard, click "New +" → "Background Worker"
2. Connect the same GitHub repository
3. Configure:
   - **Name**: `spotify-popularity-tracker-worker`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python worker.py`
   - **Plan**: Free

4. Add the **same environment variables** as the web service (copy them over)

5. Click "Create Background Worker"

## Step 4: Link Database to Services

1. Go to your PostgreSQL database
2. Under "Connections", add both services:
   - Add the web service
   - Add the worker service
3. This automatically sets the `DATABASE_URL` environment variable

## Step 5: Deploy

1. Both services will automatically start building and deploying
2. Wait for deployment to complete (usually 2-5 minutes)
3. Your web service will have a URL like: `https://spotify-popularity-tracker.onrender.com`

## Step 6: Initialize Database

The database tables will be created automatically on first run. If you need to manually initialize:

1. Go to your web service
2. Click "Shell" tab
3. Run: `python -c "from database import Database; db = Database(); print('Database initialized')"`

## Troubleshooting

### Database Connection Issues
- Verify `DATABASE_URL` is set correctly in both services
- Check that the database is linked to both services
- Ensure you're using the "Internal Database URL" (not external)

### Worker Not Running
- Check the worker logs in Render dashboard
- Verify all environment variables are set
- Ensure the worker service is not paused

### Email Not Sending
- Verify SendGrid credentials are correct
- Check SendGrid dashboard for email logs
- Ensure `SMTP_FROM_EMAIL` is a verified sender

### Scheduler Not Working
- Check worker service logs
- Verify timezone settings match your needs
- Ensure worker service is running (not paused)

## Monitoring

- **Web Service Logs**: View in Render dashboard under your web service
- **Worker Logs**: View in Render dashboard under your worker service
- **Database**: View connection info and metrics in database dashboard

## Cost

- **Free Tier**: 
  - Web service: 750 hours/month (enough for 24/7)
  - Worker: 750 hours/month
  - PostgreSQL: 90 days free, then $7/month (or use free tier if available)
- **Total**: Free for first 90 days, then ~$7/month for database

## Updating Your App

1. Push changes to GitHub
2. Render will automatically detect and deploy
3. Both services will restart with new code

## Alternative: Manual Deployment (without render.yaml)

If you prefer to set up services manually instead of using `render.yaml`:

1. Follow steps 1-4 above
2. Manually configure each service as described
3. The `render.yaml` file can be used for future updates or as a reference

