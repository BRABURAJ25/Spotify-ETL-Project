import re
import csv
from spotipy.oauth2 import SpotifyClientCredentials
import spotipy
import mysql.connector


# Set up Client Credentials
sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
    client_id='87a7237d8f954150aff06a52fa3b45e4',  # Replace with your Client ID
    client_secret='b96bac43be364acc9289899c1e14d1db'  # Replace with your Client Secret
))

# MySQL Database Connection
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'spotify_db'
}

# Connect to the database
connection = mysql.connector.connect(**db_config)
cursor = connection.cursor()
file_path = r"E:\Spotify Project\spotify_url.txt"
with open(file_path, 'r') as file:
    spotify_urls = file.readlines()


# Open CSV file for writing
csv_file = "spotify_tracks.csv"
with open(csv_file, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    # Write CSV header
    writer.writerow(["Track ID", "Track Name", "Artist", "Album", "Popularity", "Duration (minutes)"])

    # Process each URL
    for track_url in spotify_urls:
        track_url = track_url.strip()
        try:
            # Extract track ID from URL
            track_id = re.search(r'track/([a-zA-Z0-9]+)', track_url).group(1)

            # Fetch track details
            track = sp.track(track_id)

            # Extract metadata
            track_data = {
                'Track ID': track['id'],
                'Track Name': track['name'],
                'Artist': track['artists'][0]['name'],
                'Album': track['album']['name'],
                'Popularity': track['popularity'],
                'Duration (minutes)': round(track['duration_ms'] / 60000, 2)
            }

            # Insert into MySQL
            insert_query = """
                INSERT INTO spotify_tracks (track_id, track_name, artist, album, popularity, duration_minutes)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_query, (
                track_data['Track ID'],
                track_data['Track Name'],
                track_data['Artist'],
                track_data['Album'],
                track_data['Popularity'],
                track_data['Duration (minutes)']
            ))
            connection.commit()

            # Write to CSV
            writer.writerow(track_data.values())

            print(f"Inserted & saved: {track_data['Track Name']} by {track_data['Artist']}")

        except Exception as e:
            print(f"Error processing URL: {track_url}, Error: {e}")

# Close DB connection
cursor.close()
connection.close()

print(f"All tracks processed ✅. Data saved into MySQL and also in {csv_file}")
