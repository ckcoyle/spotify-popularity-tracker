"""Background worker for scheduled tasks (runs separately from web app)."""
from config import Config
from database import Database
from scheduler import TaskScheduler
import time
import signal
import sys

def signal_handler(sig, frame):
    """Handle shutdown signals gracefully."""
    print("\nShutting down worker...")
    if 'scheduler' in globals():
        scheduler.stop()
    sys.exit(0)

# Register signal handlers
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

if __name__ == '__main__':
    print("Starting background worker for scheduled tasks...")
    
    try:
        Config.validate()
        
        # Initialize scheduler
        scheduler = TaskScheduler()
        scheduler.start()
        
        print("Worker started successfully!")
        print(f"Popularity fetch scheduled for: {Config.POPULARITY_FETCH_TIME}")
        print(f"Report sending scheduled for: {Config.REPORT_SEND_TIME}")
        print("Worker is running. Press Ctrl+C to stop.")
        
        # Keep the worker running
        while True:
            time.sleep(60)  # Sleep for 1 minute intervals
            
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please check your environment variables.")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nShutting down worker...")
        if 'scheduler' in locals():
            scheduler.stop()
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

