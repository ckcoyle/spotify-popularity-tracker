"""Database models and operations for Spotify Popularity Tracker."""
from datetime import datetime, date
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Date, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, selectinload
from config import Config

Base = declarative_base()

# Association table for many-to-many relationship between clients and tracks
client_tracks = Table(
    'client_tracks',
    Base.metadata,
    Column('client_id', Integer, ForeignKey('clients.id'), primary_key=True),
    Column('track_id', Integer, ForeignKey('tracks.id'), primary_key=True)
)


class Track(Base):
    """Track model."""
    __tablename__ = 'tracks'
    
    id = Column(Integer, primary_key=True)
    spotify_id = Column(String(255), unique=True, nullable=False)
    name = Column(String(500), nullable=False)
    artist = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    popularity_history = relationship('PopularityHistory', back_populates='track', cascade='all, delete-orphan')
    clients = relationship('Client', secondary=client_tracks, back_populates='tracks')
    
    def to_dict(self):
        """Convert track to dictionary."""
        return {
            'id': self.id,
            'spotify_id': self.spotify_id,
            'name': self.name,
            'artist': self.artist,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Client(Base):
    """Client model."""
    __tablename__ = 'clients'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    tracks = relationship('Track', secondary=client_tracks, back_populates='clients')
    
    def to_dict(self):
        """Convert client to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'track_count': len(self.tracks)
        }


class PopularityHistory(Base):
    """Popularity history model."""
    __tablename__ = 'popularity_history'
    
    id = Column(Integer, primary_key=True)
    track_id = Column(Integer, ForeignKey('tracks.id'), nullable=False)
    popularity = Column(Integer, nullable=False)
    date = Column(Date, nullable=False, default=date.today)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    track = relationship('Track', back_populates='popularity_history')
    
    def to_dict(self):
        """Convert popularity history entry to dictionary."""
        return {
            'id': self.id,
            'track_id': self.track_id,
            'popularity': self.popularity,
            'date': self.date.isoformat() if self.date else None,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


class Database:
    """Database operations manager."""
    
    def __init__(self):
        """Initialize database connection."""
        self.engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)
        self.SessionLocal = sessionmaker(bind=self.engine)
        Base.metadata.create_all(self.engine)
    
    def get_session(self):
        """Get a database session."""
        return self.SessionLocal()
    
    # Track operations
    def add_track(self, spotify_id, name, artist):
        """Add a new track."""
        session = self.get_session()
        try:
            # Check if track already exists
            existing = session.query(Track).filter_by(spotify_id=spotify_id).first()
            if existing:
                return existing
            
            track = Track(spotify_id=spotify_id, name=name, artist=artist)
            session.add(track)
            session.commit()
            session.refresh(track)
            return track
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_track(self, track_id):
        """Get a track by ID."""
        session = self.get_session()
        try:
            return session.query(Track).filter_by(id=track_id).first()
        finally:
            session.close()
    
    def get_track_by_spotify_id(self, spotify_id):
        """Get a track by Spotify ID."""
        session = self.get_session()
        try:
            return session.query(Track).filter_by(spotify_id=spotify_id).first()
        finally:
            session.close()
    
    def get_all_tracks(self):
        """Get all tracks."""
        session = self.get_session()
        try:
            return session.query(Track).all()
        finally:
            session.close()
    
    def delete_track(self, track_id):
        """Delete a track."""
        session = self.get_session()
        try:
            track = session.query(Track).filter_by(id=track_id).first()
            if track:
                session.delete(track)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    # Client operations
    def add_client(self, name, email):
        """Add a new client."""
        session = self.get_session()
        try:
            # Check if client already exists
            existing = session.query(Client).filter_by(email=email).first()
            if existing:
                return existing
            
            client = Client(name=name, email=email)
            session.add(client)
            session.commit()
            session.refresh(client)
            return client
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_client(self, client_id):
        """Get a client by ID with tracks eagerly loaded."""
        session = self.get_session()
        try:
            client = session.query(Client).options(selectinload(Client.tracks)).filter_by(id=client_id).first()
            if client:
                _ = list(client.tracks)  # Force load tracks while session is active
            return client
        finally:
            session.close()
    
    def get_all_clients(self):
        """Get all clients with tracks eagerly loaded."""
        session = self.get_session()
        try:
            # Eagerly load tracks to avoid lazy loading issues
            clients = session.query(Client).options(selectinload(Client.tracks)).all()
            # Access tracks while session is open to ensure they're loaded
            for client in clients:
                _ = list(client.tracks)  # Force load tracks while session is active
            return clients
        finally:
            session.close()
    
    def delete_client(self, client_id):
        """Delete a client."""
        session = self.get_session()
        try:
            client = session.query(Client).filter_by(id=client_id).first()
            if client:
                session.delete(client)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    # Client-Track association operations
    def associate_track_to_client(self, client_id, track_id):
        """Associate a track with a client."""
        session = self.get_session()
        try:
            client = session.query(Client).filter_by(id=client_id).first()
            track = session.query(Track).filter_by(id=track_id).first()
            
            if client and track and track not in client.tracks:
                client.tracks.append(track)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def remove_track_from_client(self, client_id, track_id):
        """Remove a track from a client."""
        session = self.get_session()
        try:
            client = session.query(Client).filter_by(id=client_id).first()
            track = session.query(Track).filter_by(id=track_id).first()
            
            if client and track and track in client.tracks:
                client.tracks.remove(track)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_client_tracks(self, client_id):
        """Get all tracks for a client."""
        session = self.get_session()
        try:
            client = session.query(Client).filter_by(id=client_id).first()
            return client.tracks if client else []
        finally:
            session.close()
    
    # Popularity history operations
    def add_popularity_entry(self, track_id, popularity, date_obj=None):
        """Add a popularity history entry."""
        session = self.get_session()
        try:
            if date_obj is None:
                date_obj = date.today()
            
            # Check if entry already exists for this track and date
            existing = session.query(PopularityHistory).filter_by(
                track_id=track_id,
                date=date_obj
            ).first()
            
            if existing:
                existing.popularity = popularity
                existing.timestamp = datetime.utcnow()
            else:
                entry = PopularityHistory(
                    track_id=track_id,
                    popularity=popularity,
                    date=date_obj
                )
                session.add(entry)
            
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_track_popularity_history(self, track_id, limit=None):
        """Get popularity history for a track."""
        session = self.get_session()
        try:
            query = session.query(PopularityHistory).filter_by(track_id=track_id).order_by(
                PopularityHistory.date.desc()
            )
            if limit:
                query = query.limit(limit)
            return query.all()
        finally:
            session.close()
    
    def get_latest_popularity(self, track_id):
        """Get the latest popularity for a track."""
        session = self.get_session()
        try:
            entry = session.query(PopularityHistory).filter_by(track_id=track_id).order_by(
                PopularityHistory.date.desc()
            ).first()
            return entry.popularity if entry else None
        finally:
            session.close()
    
    def get_all_tracks_with_latest_popularity(self):
        """Get all tracks with their latest popularity."""
        session = self.get_session()
        try:
            tracks = session.query(Track).all()
            result = []
            for track in tracks:
                latest_popularity = self.get_latest_popularity(track.id)
                track_dict = track.to_dict()
                track_dict['latest_popularity'] = latest_popularity
                result.append(track_dict)
            return result
        finally:
            session.close()

