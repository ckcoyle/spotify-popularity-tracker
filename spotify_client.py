"""Spotify API client for fetching track popularity."""
import requests
import time
from datetime import datetime
from config import Config


class SpotifyClient:
    """Client for interacting with Spotify Web API."""
    
    def __init__(self):
        """Initialize Spotify client."""
        self.client_id = Config.SPOTIFY_CLIENT_ID
        self.client_secret = Config.SPOTIFY_CLIENT_SECRET
        self.token_url = Config.SPOTIFY_TOKEN_URL
        self.api_base_url = Config.SPOTIFY_API_BASE_URL
        self.access_token = None
        self.token_expires_at = 0
    
    def _get_access_token(self):
        """Get or refresh access token using Client Credentials flow."""
        # Check if token is still valid
        if self.access_token and time.time() < self.token_expires_at:
            return self.access_token
        
        # Request new token
        auth_response = requests.post(
            self.token_url,
            data={
                'grant_type': 'client_credentials'
            },
            auth=(self.client_id, self.client_secret)
        )
        
        if auth_response.status_code != 200:
            raise Exception(f"Failed to authenticate with Spotify API: {auth_response.text}")
        
        token_data = auth_response.json()
        self.access_token = token_data['access_token']
        # Set expiration time (subtract 60 seconds for safety margin)
        expires_in = token_data.get('expires_in', 3600)
        self.token_expires_at = time.time() + expires_in - 60
        
        return self.access_token
    
    def _make_request(self, endpoint, params=None):
        """Make an authenticated request to Spotify API."""
        token = self._get_access_token()
        headers = {
            'Authorization': f'Bearer {token}'
        }
        
        url = f"{self.api_base_url}/{endpoint}"
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code == 429:
            # Rate limited - wait for retry-after header
            retry_after = int(response.headers.get('Retry-After', 60))
            time.sleep(retry_after)
            return self._make_request(endpoint, params)
        
        if response.status_code != 200:
            raise Exception(f"Spotify API error: {response.status_code} - {response.text}")
        
        return response.json()
    
    def get_track(self, track_id):
        """
        Get track information including popularity.
        
        Args:
            track_id: Spotify track ID (can be full URI or just ID)
        
        Returns:
            dict with track information including popularity
        """
        # Extract ID from URI if needed
        if 'spotify.com' in track_id:
            track_id = track_id.split('/')[-1].split('?')[0]
        
        data = self._make_request(f'tracks/{track_id}')
        
        return {
            'spotify_id': data['id'],
            'name': data['name'],
            'artist': ', '.join([artist['name'] for artist in data['artists']]),
            'popularity': data['popularity']
        }
    
    def get_track_popularity(self, track_id):
        """
        Get popularity index for a track.
        
        Args:
            track_id: Spotify track ID (can be full URI or just ID)
        
        Returns:
            int: Popularity index (0-100)
        """
        track_data = self.get_track(track_id)
        return track_data['popularity']
    
    def search_track(self, query, limit=10):
        """
        Search for tracks.
        
        Args:
            query: Search query string
            limit: Maximum number of results
        
        Returns:
            list of track dictionaries
        """
        params = {
            'q': query,
            'type': 'track',
            'limit': limit
        }
        
        data = self._make_request('search', params=params)
        
        tracks = []
        for item in data['tracks']['items']:
            tracks.append({
                'spotify_id': item['id'],
                'name': item['name'],
                'artist': ', '.join([artist['name'] for artist in item['artists']]),
                'popularity': item['popularity']
            })
        
        return tracks

