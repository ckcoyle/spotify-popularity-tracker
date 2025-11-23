# Spotify Popularity Tracker

A Flask web application that tracks Spotify track popularity over time, stores historical data, and sends daily email reports to clients.

## Features

- **Track Management**: Add and remove tracks to monitor
- **Popularity Tracking**: Daily automatic fetching of popularity indices from Spotify API
- **Historical Data**: Store and view popularity history over time
- **Client Management**: Manage clients and associate tracks with them
- **Email Reports**: Automated daily email reports with popularity trends
- **Web UI**: Modern, responsive web interface for managing everything

## Prerequisites

- Python 3.8 or higher
- Spotify API credentials (Client ID and Client Secret)
- SMTP email account credentials (for sending reports)

## Setup

### 1. Clone or Download

Download the project files to your local machine.

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root directory. You can copy from `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```env
# Spotify API Credentials
SPOTIFY_CLIENT_ID=your_spotify_client_id_here
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret_here

# SMTP Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password_here
SMTP_FROM_EMAIL=your_email@gmail.com

# Flask Configuration
FLASK_SECRET_KEY=your_secret_key_here_change_this_in_production

# Database Configuration (optional - defaults to spotify_tracker.db)
DATABASE_PATH=spotify_tracker.db

# Scheduler Configuration (optional - defaults shown)
SCHEDULER_TIMEZONE=UTC
POPULARITY_FETCH_TIME=09:00
REPORT_SEND_TIME=10:00
```

### 4. Get Spotify API Credentials

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Copy your Client ID and Client Secret
4. Add them to your `.env` file

### 5. Configure Email (Gmail Example)

For Gmail:
1. Enable 2-Factor Authentication
2. Generate an App Password: [Google App Passwords](https://myaccount.google.com/apppasswords)
3. Use the app password in `SMTP_PASSWORD`
4. Set `SMTP_HOST=smtp.gmail.com` and `SMTP_PORT=587`

For other email providers, adjust `SMTP_HOST` and `SMTP_PORT` accordingly.

## Running the Application

### Development Mode

```bash
python app.py
```

The application will start on `http://localhost:5000`

### Production Mode

For production, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Usage

### Adding Tracks

1. Navigate to the **Tracks** page
2. Search for tracks using the search box, or
3. Add tracks directly using Spotify Track ID or URI
4. Tracks will automatically fetch their initial popularity

### Managing Clients

1. Navigate to the **Clients** page
2. Add clients with their name and email
3. Associate tracks with clients using the dropdown
4. Clients will receive daily reports for their associated tracks

### Viewing Reports

- **Dashboard**: Overview of all tracks and their current popularity
- **Tracks**: View individual track history
- **Reports**: Manually send reports to clients

### Scheduled Tasks

The application automatically:
- Fetches popularity for all tracks daily (default: 9:00 AM UTC)
- Sends email reports to clients daily (default: 10:00 AM UTC)

You can manually trigger these tasks from the Dashboard or Reports page.

## Project Structure

```
/
├── app.py                 # Main Flask application
├── config.py             # Configuration management
├── database.py           # Database models and operations
├── spotify_client.py     # Spotify API integration
├── scheduler.py          # Scheduled tasks
├── email_service.py      # Email report generation and sending
├── templates/            # Jinja2 HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── tracks.html
│   ├── clients.html
│   └── reports.html
├── static/               # CSS and static assets
│   └── style.css
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
└── README.md            # This file
```

## Database

The application uses SQLite by default. The database file (`spotify_tracker.db`) will be created automatically on first run.

### Database Schema

- **tracks**: Track information (id, spotify_id, name, artist, created_at)
- **clients**: Client information (id, name, email, created_at)
- **client_tracks**: Many-to-many relationship between clients and tracks
- **popularity_history**: Historical popularity data (id, track_id, popularity, date, timestamp)

## API Endpoints

### Tracks
- `GET /tracks` - List all tracks
- `POST /tracks/add` - Add a new track
- `GET /tracks/search?q=<query>` - Search for tracks
- `POST /tracks/<id>/delete` - Delete a track
- `GET /tracks/<id>/history` - Get popularity history
- `POST /tracks/<id>/refresh` - Manually refresh popularity

### Clients
- `GET /clients` - List all clients
- `POST /clients/add` - Add a new client
- `POST /clients/<id>/delete` - Delete a client
- `GET /clients/<id>/tracks` - Get client's tracks
- `POST /clients/<id>/tracks/<track_id>/add` - Associate track
- `POST /clients/<id>/tracks/<track_id>/remove` - Remove track association
- `POST /clients/<id>/send-report` - Send report to client

### Reports
- `POST /api/fetch-all-popularity` - Manually fetch all popularity
- `POST /api/send-all-reports` - Manually send all reports

## Troubleshooting

### Spotify API Errors

- Ensure your Client ID and Secret are correct
- Check that your Spotify app has the necessary permissions
- Verify your app is not rate-limited

### Email Sending Issues

- Verify SMTP credentials are correct
- For Gmail, ensure you're using an App Password, not your regular password
- Check firewall settings if using corporate email
- Verify SMTP port is not blocked

### Scheduler Not Running

- Check that the application is running continuously (not just once)
- Verify timezone settings match your server's timezone
- Check application logs for scheduler errors

## Security Notes

- Never commit your `.env` file to version control
- Use strong, unique values for `FLASK_SECRET_KEY` in production
- Keep your Spotify API credentials secure
- Use environment-specific configuration files for different deployments

## License

This project is provided as-is for personal or commercial use.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all environment variables are set correctly
3. Check application logs for error messages

