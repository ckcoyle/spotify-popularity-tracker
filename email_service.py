"""Email service for sending daily popularity reports."""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, date, timedelta
from config import Config
from database import Database


class EmailService:
    """Service for generating and sending email reports."""
    
    def __init__(self):
        """Initialize email service."""
        self.smtp_host = Config.SMTP_HOST
        self.smtp_port = Config.SMTP_PORT
        self.smtp_user = Config.SMTP_USER
        self.smtp_password = Config.SMTP_PASSWORD
        self.from_email = Config.SMTP_FROM_EMAIL
        self.db = Database()
    
    def _generate_html_report(self, client, tracks_data, days=7):
        """
        Generate HTML email report for a client.
        
        Args:
            client: Client object
            tracks_data: List of dicts with track info and popularity history
            days: Number of days of history to include
        
        Returns:
            str: HTML content
        """
        today = date.today()
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                h1 {{
                    color: #1DB954;
                    border-bottom: 3px solid #1DB954;
                    padding-bottom: 10px;
                }}
                .track-card {{
                    background: #f9f9f9;
                    border-left: 4px solid #1DB954;
                    padding: 15px;
                    margin: 15px 0;
                    border-radius: 4px;
                }}
                .track-header {{
                    font-size: 18px;
                    font-weight: bold;
                    color: #1DB954;
                    margin-bottom: 5px;
                }}
                .track-artist {{
                    color: #666;
                    margin-bottom: 10px;
                }}
                .popularity-current {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #1DB954;
                    margin: 10px 0;
                }}
                .popularity-change {{
                    font-size: 14px;
                    margin-left: 10px;
                }}
                .popularity-change.positive {{
                    color: #28a745;
                }}
                .popularity-change.negative {{
                    color: #dc3545;
                }}
                .popularity-change.neutral {{
                    color: #6c757d;
                }}
                .history-table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 10px;
                }}
                .history-table th {{
                    background: #1DB954;
                    color: white;
                    padding: 8px;
                    text-align: left;
                }}
                .history-table td {{
                    padding: 8px;
                    border-bottom: 1px solid #ddd;
                }}
                .history-table tr:hover {{
                    background: #f5f5f5;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                    font-size: 12px;
                    color: #666;
                    text-align: center;
                }}
            </style>
        </head>
        <body>
            <h1>Spotify Popularity Report</h1>
            <p>Hello {client.name},</p>
            <p>Here is your daily popularity report for {today.strftime('%B %d, %Y')}.</p>
        """
        
        if not tracks_data:
            html += "<p><em>No tracks are currently associated with your account.</em></p>"
        else:
            for track_info in tracks_data:
                track = track_info['track']
                history = track_info['history']
                current_popularity = track_info['current_popularity']
                previous_popularity = track_info['previous_popularity']
                
                # Calculate change
                if previous_popularity is not None:
                    change = current_popularity - previous_popularity
                    if change > 0:
                        change_class = "positive"
                        change_symbol = "+"
                    elif change < 0:
                        change_class = "negative"
                        change_symbol = ""
                    else:
                        change_class = "neutral"
                        change_symbol = ""
                    change_html = f'<span class="popularity-change {change_class}">({change_symbol}{change})</span>'
                else:
                    change_html = '<span class="popularity-change neutral">(new)</span>'
                
                html += f"""
                <div class="track-card">
                    <div class="track-header">{track.name}</div>
                    <div class="track-artist">{track.artist}</div>
                    <div class="popularity-current">
                        Popularity: {current_popularity}/100 {change_html}
                    </div>
                """
                
                if history:
                    html += """
                    <table class="history-table">
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Popularity</th>
                            </tr>
                        </thead>
                        <tbody>
                    """
                    for entry in history[:days]:
                        html += f"""
                            <tr>
                                <td>{entry.date.strftime('%Y-%m-%d')}</td>
                                <td>{entry.popularity}</td>
                            </tr>
                        """
                    html += """
                        </tbody>
                    </table>
                    """
                
                html += "</div>"
        
        html += f"""
            <div class="footer">
                <p>This is an automated report from Spotify Popularity Tracker.</p>
                <p>Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _generate_text_report(self, client, tracks_data, days=7):
        """
        Generate plain text email report for a client.
        
        Args:
            client: Client object
            tracks_data: List of dicts with track info and popularity history
            days: Number of days of history to include
        
        Returns:
            str: Plain text content
        """
        today = date.today()
        
        text = f"""
Spotify Popularity Report
=========================

Hello {client.name},

Here is your daily popularity report for {today.strftime('%B %d, %Y')}.

"""
        
        if not tracks_data:
            text += "No tracks are currently associated with your account.\n"
        else:
            for track_info in tracks_data:
                track = track_info['track']
                history = track_info['history']
                current_popularity = track_info['current_popularity']
                previous_popularity = track_info['previous_popularity']
                
                text += f"\n{track.name}\n"
                text += f"Artist: {track.artist}\n"
                text += f"Current Popularity: {current_popularity}/100"
                
                if previous_popularity is not None:
                    change = current_popularity - previous_popularity
                    if change > 0:
                        text += f" (+{change})"
                    elif change < 0:
                        text += f" ({change})"
                else:
                    text += " (new)"
                
                text += "\n"
                
                if history:
                    text += "\nRecent History:\n"
                    text += "Date       | Popularity\n"
                    text += "-----------|-----------\n"
                    for entry in history[:days]:
                        text += f"{entry.date.strftime('%Y-%m-%d')} | {entry.popularity}\n"
                
                text += "\n" + "-" * 50 + "\n"
        
        text += f"\n\nReport generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC\n"
        
        return text
    
    def _get_client_tracks_data(self, client, days=7):
        """
        Get track data with popularity history for a client.
        
        Args:
            client: Client object
            days: Number of days of history to retrieve
        
        Returns:
            list of dicts with track info and history
        """
        tracks_data = []
        
        for track in client.tracks:
            history = self.db.get_track_popularity_history(track.id, limit=days)
            current_popularity = self.db.get_latest_popularity(track.id)
            
            # Get previous popularity (yesterday or most recent before today)
            previous_popularity = None
            if history:
                # Sort by date descending
                sorted_history = sorted(history, key=lambda x: x.date, reverse=True)
                if len(sorted_history) > 1:
                    previous_popularity = sorted_history[1].popularity
                elif sorted_history[0].date < date.today():
                    previous_popularity = sorted_history[0].popularity
            
            tracks_data.append({
                'track': track,
                'history': history,
                'current_popularity': current_popularity if current_popularity is not None else 0,
                'previous_popularity': previous_popularity
            })
        
        return tracks_data
    
    def send_report_to_client(self, client_id):
        """
        Send daily report to a specific client.
        
        Args:
            client_id: ID of the client
        
        Returns:
            bool: True if sent successfully
        """
        client = self.db.get_client(client_id)
        if not client:
            return False
        
        tracks_data = self._get_client_tracks_data(client)
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'Spotify Popularity Report - {date.today().strftime("%B %d, %Y")}'
        msg['From'] = self.from_email
        msg['To'] = client.email
        
        # Create text and HTML versions
        text_content = self._generate_text_report(client, tracks_data)
        html_content = self._generate_html_report(client, tracks_data)
        
        # Attach parts
        msg.attach(MIMEText(text_content, 'plain'))
        msg.attach(MIMEText(html_content, 'html'))
        
        # Send email
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Error sending email to {client.email}: {e}")
            return False
    
    def send_reports_to_all_clients(self):
        """
        Send daily reports to all clients.
        
        Returns:
            dict: Results with client_id as key and success status as value
        """
        clients = self.db.get_all_clients()
        results = {}
        
        for client in clients:
            if client.tracks:  # Only send if client has tracks
                success = self.send_report_to_client(client.id)
                results[client.id] = success
        
        return results

