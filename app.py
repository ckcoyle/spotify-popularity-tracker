"""Main Flask application for Spotify Popularity Tracker."""
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from datetime import datetime, date
from config import Config
from database import Database
from spotify_client import SpotifyClient
from scheduler import TaskScheduler
from email_service import EmailService

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize services
db = Database()
spotify_client = SpotifyClient()
email_service = EmailService()

# Note: Scheduler runs in separate worker process (worker.py)
# On Render, use the background worker service
# For local development, run: python worker.py (in separate terminal)


@app.route('/')
def dashboard():
    """Dashboard page showing overview of all tracks."""
    tracks = db.get_all_tracks_with_latest_popularity()
    clients = db.get_all_clients()
    
    # Calculate statistics
    total_tracks = len(tracks)
    total_clients = len(clients)
    tracks_with_data = sum(1 for t in tracks if t.get('latest_popularity') is not None)
    
    return render_template('dashboard.html', 
                         tracks=tracks, 
                         clients=clients,
                         total_tracks=total_tracks,
                         total_clients=total_clients,
                         tracks_with_data=tracks_with_data)


@app.route('/tracks')
def tracks():
    """Tracks management page."""
    tracks_list = db.get_all_tracks()
    return render_template('tracks.html', tracks=tracks_list)


@app.route('/tracks/add', methods=['POST'])
def add_track():
    """Add a new track."""
    data = request.get_json()
    spotify_id = data.get('spotify_id', '').strip()
    
    if not spotify_id:
        return jsonify({'success': False, 'error': 'Spotify ID is required'}), 400
    
    try:
        # Fetch track info from Spotify
        track_info = spotify_client.get_track(spotify_id)
        
        # Add to database
        track = db.add_track(
            spotify_id=track_info['spotify_id'],
            name=track_info['name'],
            artist=track_info['artist']
        )
        
        # Fetch initial popularity
        popularity = track_info['popularity']
        db.add_popularity_entry(track.id, popularity)
        
        return jsonify({
            'success': True,
            'track': track.to_dict(),
            'popularity': popularity
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/tracks/search', methods=['GET'])
def search_tracks():
    """Search for tracks on Spotify."""
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify({'success': False, 'error': 'Search query is required'}), 400
    
    try:
        results = spotify_client.search_track(query, limit=10)
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/tracks/<int:track_id>/delete', methods=['POST'])
def delete_track(track_id):
    """Delete a track."""
    try:
        success = db.delete_track(track_id)
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Track not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/tracks/<int:track_id>/history')
def track_history(track_id):
    """Get popularity history for a track."""
    track = db.get_track(track_id)
    if not track:
        return jsonify({'success': False, 'error': 'Track not found'}), 404
    
    history = db.get_track_popularity_history(track_id)
    history_data = [entry.to_dict() for entry in history]
    
    return jsonify({
        'success': True,
        'track': track.to_dict(),
        'history': history_data
    })


@app.route('/tracks/<int:track_id>/refresh', methods=['POST'])
def refresh_track_popularity(track_id):
    """Manually refresh popularity for a track."""
    track = db.get_track(track_id)
    if not track:
        return jsonify({'success': False, 'error': 'Track not found'}), 404
    
    try:
        popularity = spotify_client.get_track_popularity(track.spotify_id)
        db.add_popularity_entry(track.id, popularity)
        
        return jsonify({
            'success': True,
            'popularity': popularity
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/clients')
def clients():
    """Clients management page."""
    clients_list = db.get_all_clients()
    tracks_list = db.get_all_tracks()
    return render_template('clients.html', clients=clients_list, tracks=tracks_list)


@app.route('/clients/add', methods=['POST'])
def add_client():
    """Add a new client."""
    data = request.get_json()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    
    if not name or not email:
        return jsonify({'success': False, 'error': 'Name and email are required'}), 400
    
    try:
        client = db.add_client(name=name, email=email)
        return jsonify({'success': True, 'client': client.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/clients/<int:client_id>/delete', methods=['POST'])
def delete_client(client_id):
    """Delete a client."""
    try:
        success = db.delete_client(client_id)
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Client not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/clients/<int:client_id>/tracks', methods=['GET'])
def get_client_tracks(client_id):
    """Get tracks associated with a client."""
    client = db.get_client(client_id)
    if not client:
        return jsonify({'success': False, 'error': 'Client not found'}), 404
    
    tracks = db.get_client_tracks(client_id)
    tracks_data = [track.to_dict() for track in tracks]
    
    return jsonify({
        'success': True,
        'tracks': tracks_data
    })


@app.route('/clients/<int:client_id>/tracks/<int:track_id>/add', methods=['POST'])
def associate_track_to_client(client_id, track_id):
    """Associate a track with a client."""
    try:
        success = db.associate_track_to_client(client_id, track_id)
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Client or track not found, or already associated'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/clients/<int:client_id>/tracks/<int:track_id>/remove', methods=['POST'])
def remove_track_from_client(client_id, track_id):
    """Remove a track from a client."""
    try:
        success = db.remove_track_from_client(client_id, track_id)
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Association not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/clients/<int:client_id>/send-report', methods=['POST'])
def send_client_report(client_id):
    """Manually send a report to a client."""
    try:
        success = email_service.send_report_to_client(client_id)
        if success:
            return jsonify({'success': True, 'message': 'Report sent successfully'})
        else:
            return jsonify({'success': False, 'error': 'Failed to send report'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/reports')
def reports():
    """Reports page."""
    clients_list = db.get_all_clients()
    return render_template('reports.html', clients=clients_list)


@app.route('/api/fetch-all-popularity', methods=['POST'])
def fetch_all_popularity():
    """Manually trigger popularity fetch for all tracks."""
    try:
        # Create temporary scheduler instance for manual trigger
        temp_scheduler = TaskScheduler()
        temp_scheduler.fetch_all_tracks_popularity()
        return jsonify({'success': True, 'message': 'Popularity fetch completed'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/send-all-reports', methods=['POST'])
def send_all_reports():
    """Manually trigger sending reports to all clients."""
    try:
        results = email_service.send_reports_to_all_clients()
        success_count = sum(1 for success in results.values() if success)
        return jsonify({
            'success': True,
            'message': f'Reports sent to {success_count} clients',
            'results': results
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    try:
        Config.validate()
        app.run(debug=True, host='0.0.0.0', port=5001)
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please check your .env file and ensure all required variables are set.")
    except KeyboardInterrupt:
        print("\nApplication stopped.")

