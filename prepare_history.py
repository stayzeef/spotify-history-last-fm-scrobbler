import json
import zipfile
import argparse
import os
import math

def parse_spotify_json(data):
    """
    Normalizes Spotify's changing JSON format into a standard dictionary.
    Returns None if the track was played for less than 30 seconds.
    """
    # Normalize fields (Spotify has two main export formats)
    artist = data.get('master_metadata_album_artist_name') or data.get('artistName')
    track = data.get('master_metadata_track_name') or data.get('trackName')
    album = data.get('master_metadata_album_album_name') or data.get('albumName')
    
    # Normalize duration (ms_played vs msPlayed)
    ms_played = data.get('ms_played', data.get('msPlayed', 0))

    # Filter: Skip if missing data or played < 30 seconds
    if not artist or not track or ms_played < 30000:
        return None

    return {
        "artist": artist,
        "track": track,
        "album": album,
        "duration_ms": ms_played
    }

def main():
    parser = argparse.ArgumentParser(description="Extract and batch Spotify history for Last.fm.")
    parser.add_argument("zip_path", help="Path to the Spotify data zip file")
    parser.add_argument("limit", nargs="?", type=int, default=2600, help="Max tracks per output file (default: 2600)")
    
    args = parser.parse_args()
    
    clean_tracks = []
    
    print(f"--- Processing {args.zip_path} ---")

    try:
        with zipfile.ZipFile(args.zip_path, 'r') as z:
            # Look for both old ("Streaming_History") and new ("endsong_") formats
            files = [f for f in z.namelist() if f.endswith('.json') and 
                     ("Streaming_History_Audio" in f or "endsong_" in f)]

            print(f"Found {len(files)} history files inside zip.")

            for filename in files:
                with z.open(filename) as f:
                    try:
                        data = json.load(f)
                        if isinstance(data, list):
                            for entry in data:
                                processed = parse_spotify_json(entry)
                                if processed:
                                    clean_tracks.append(processed)
                    except json.JSONDecodeError:
                        print(f"Warning: Could not decode {filename}")

    except FileNotFoundError:
        print("Error: Zip file not found.")
        return

    total_tracks = len(clean_tracks)
    num_batches = math.ceil(total_tracks / args.limit)

    print(f"Total valid tracks found: {total_tracks}")
    print(f"Splitting into {num_batches} files of ~{args.limit} tracks each.")

    # Create output directory
    output_dir = "scrobble_batches"
    os.makedirs(output_dir, exist_ok=True)

    for i in range(num_batches):
        start = i * args.limit
        end = start + args.limit
        batch = clean_tracks[start:end]
        
        filename = os.path.join(output_dir, f"batch_{i+1:03d}.json")
        with open(filename, 'w') as out_f:
            json.dump(batch, out_f, indent=2)
        
        print(f"Created: {filename} ({len(batch)} tracks)")

    print("\nDone! Files are located in the 'scrobble_batches' folder.")

if __name__ == "__main__":
    main()