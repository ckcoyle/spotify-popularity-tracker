"""Scheduler for daily tasks."""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, date
import pytz
from config import Config
from database import Database
from spotify_client import SpotifyClient
from email_service import EmailService


class TaskScheduler:
    """Manages scheduled tasks for the application."""
    
    def __init__(self):
        """Initialize scheduler."""
        self.scheduler = BackgroundScheduler(timezone=pytz.timezone(Config.SCHEDULER_TIMEZONE))
        self.db = Database()
        self.spotify_client = SpotifyClient()
        self.email_service = EmailService()
    
    def fetch_all_tracks_popularity(self):
        """Fetch popularity for all tracks and store in database."""
        print(f"[{datetime.now()}] Starting popularity fetch for all tracks...")
        
        tracks = self.db.get_all_tracks()
        success_count = 0
        error_count = 0
        
        for track in tracks:
            try:
                popularity = self.spotify_client.get_track_popularity(track.spotify_id)
                self.db.add_popularity_entry(track.id, popularity)
                success_count += 1
                print(f"  ✓ Fetched popularity for {track.name}: {popularity}")
            except Exception as e:
                error_count += 1
                print(f"  ✗ Error fetching popularity for {track.name}: {e}")
        
        print(f"[{datetime.now()}] Completed popularity fetch. Success: {success_count}, Errors: {error_count}")
    
    def send_daily_reports(self):
        """Send daily reports to all clients."""
        print(f"[{datetime.now()}] Starting daily report sending...")
        
        results = self.email_service.send_reports_to_all_clients()
        
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        print(f"[{datetime.now()}] Completed report sending. Sent: {success_count}/{total_count}")
        
        for client_id, success in results.items():
            client = self.db.get_client(client_id)
            status = "✓" if success else "✗"
            print(f"  {status} {client.name} ({client.email})")
    
    def start(self):
        """Start the scheduler with configured jobs."""
        # Parse time strings (format: "HH:MM")
        fetch_hour, fetch_minute = map(int, Config.POPULARITY_FETCH_TIME.split(':'))
        report_hour, report_minute = map(int, Config.REPORT_SEND_TIME.split(':'))
        
        # Schedule daily popularity fetch
        self.scheduler.add_job(
            self.fetch_all_tracks_popularity,
            trigger=CronTrigger(hour=fetch_hour, minute=fetch_minute),
            id='fetch_popularity',
            name='Fetch Popularity for All Tracks',
            replace_existing=True
        )
        
        # Schedule daily report sending
        self.scheduler.add_job(
            self.send_daily_reports,
            trigger=CronTrigger(hour=report_hour, minute=report_minute),
            id='send_reports',
            name='Send Daily Reports to Clients',
            replace_existing=True
        )
        
        self.scheduler.start()
        print(f"Scheduler started. Popularity fetch at {Config.POPULARITY_FETCH_TIME}, Reports at {Config.REPORT_SEND_TIME}")
    
    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()
        print("Scheduler stopped.")
    
    def get_jobs(self):
        """Get list of scheduled jobs."""
        return self.scheduler.get_jobs()

