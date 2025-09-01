import re
from spotipy.oauth2 import SpotifyClientCredentials
import spotipy
import pandas as pd
import matplotlib.pyplot as plt
import mysql.connector


# Set up Client Credentials
sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
    client_id='87a7237d8f954150aff06a52fa3b45e4',  # Replace with your Client ID
    client_secret='b96bac43be364acc9289899c1e14d1db'  # Replace with your Client Secret
))


# MySQL Database Connection
db_config = {
    'host': 'localhost',           # Change to your MySQL host
    'user': 'root',       # Replace with your MySQL username
    'password': 'root',   # Replace with your MySQL password
    'database': 'spotify_db'       # Replace with your database name
}

# Connect to the database
connection = mysql.connector.connect(**db_config)
cursor = connection.cursor()

track_url = "https://open.spotify.com/track/5mxLT0waWCfhqZlfAo21Wm?utm_source=chatgpt.com"
# extract playlist ID
track_id = re.search(r'track/([a-zA-Z0-9_-]+)', track_url).group(1)

# fetch track details
track = sp.track(track_id)
#print(track)


# Extract metadata
track_data = {
    'Track Name': track['name'],
    'Artist': track['artists'][0]['name'],
    'Album': track['album']['name'],
    'Popularity': track['popularity'],
    'Duration (minutes)': track['duration_ms'] / 60000
}

insert_query = """
INSERT INTO spotify_tracks (track_id, track_name, artist, album, duration_minutes)
VALUES (%s, %s, %s, %s, %s)
"""

cursor.execute(insert_query, (
    track_data['Track Name'],
    track_data['Artist'],
    track_data['Album'],
    track_data['Popularity'],
    track_data['Duration (minutes)']
))
connection.commit()


print(f"Track '{track_data['Track Name']}' by {track_data['Artist']} inserted into the database.")

# Close the connection
cursor.close()
connection.close()

