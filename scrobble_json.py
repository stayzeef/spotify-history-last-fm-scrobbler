import json
import pylast
import time
import argparse
import sys
import getpass

def scrobble_file(json_file, api_key, api_secret, username, password_hash):
    """Authenticate with Last.fm and scrobble tracks from a JSON batch file."""
    try:
        network = pylast.LastFMNetwork(
            api_key=api_key,
            api_secret=api_secret,
            username=username,
            password_hash=password_hash
        )
        user = network.get_authenticated_user()
        print(f"Authenticated as: {user.get_name()}")
    except Exception as e:
        print(f"Authentication failed: {e}")
        sys.exit(1)

    try:
        with open(json_file, 'r') as f:
            tracks = json.load(f)
    except FileNotFoundError:
        print("Error: JSON file not found.")
        sys.exit(1)

    print(f"Loaded {len(tracks)} tracks from {json_file}")
    
    # Prepare scrobbles with current timestamp
    current_time = int(time.time())
    
    payload = []
    for track in tracks:
        payload.append({
            'artist': track['artist'],
            'title': track['track'],
            'album': track['album'],
            'timestamp': current_time,
            'duration': int(track['duration_ms'] / 1000)
        })

    # Send in chunks (Last.fm API limit is 50 scrobbles per request)
    batch_size = 50
    total_sent = 0
    successful_indices = []

    print("Starting scrobble process (Ctrl+C to stop)...")

    for i in range(0, len(payload), batch_size):
        chunk = payload[i:i + batch_size]
        chunk_start_index = i
        
        try:
            network.scrobble_many(chunk)
            total_sent += len(chunk)
            successful_indices.extend(range(chunk_start_index, chunk_start_index + len(chunk)))
            print(f"[{total_sent}/{len(payload)}] Batch sent successfully.")
            
            time.sleep(2)
            
        except pylast.NetworkError as e:
            print(f"Network Error on batch starting at index {i}: {e}")
            time.sleep(5)
        except KeyboardInterrupt:
            print("\nAborted by user.")
            break

    # Remove successfully scrobbled tracks from the JSON file
    if successful_indices:
        remaining_tracks = [track for idx, track in enumerate(tracks) if idx not in successful_indices]
        
        if remaining_tracks:
            # Update the JSON file with remaining tracks
            with open(json_file, 'w') as f:
                json.dump(remaining_tracks, f, indent=2)
            print(f"Updated {json_file}: {len(remaining_tracks)} tracks remaining")
        else:
            # All tracks scrobbled successfully, delete the file
            import os
            os.remove(json_file)
            print(f"All tracks scrobbled! Deleted {json_file}")

def main():
    parser = argparse.ArgumentParser(description="Scrobble a prepared JSON file to Last.fm")
    parser.add_argument("file", help="Path to the JSON batch file")
    parser.add_argument("key", help="Last.fm API Key")
    parser.add_argument("secret", help="Last.fm API Secret")
    
    args = parser.parse_args()

    print("--- Last.fm Authentication Required ---")
    username = input("Username: ")
    password = getpass.getpass("Password: ")
    
    password_hash = pylast.md5(password)

    scrobble_file(args.file, args.key, args.secret, username, password_hash)

if __name__ == "__main__":
    main()