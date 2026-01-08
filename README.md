# Spotify History to Last.fm Scrobbler

A Python tool to import your Spotify listening history into Last.fm via scrobbling.

## Overview

This project helps you backfill your Last.fm profile with your Spotify listening history. It consists of two scripts:

1. **prepare_history.py** - Extracts and validates tracks from your Spotify data export, splitting them into manageable batches
2. **scrobble_json.py** - Sends the prepared batches to Last.fm using their API

## Setup

### Requirements
- Python 3.x
- `pylast` library: `pip install pylast`

### Last.fm API Credentials

You'll need Last.fm API credentials:
1. Go to https://www.last.fm/api/account/create
2. Fill in the application details
3. Accept the terms and submit
4. You'll receive an **API Key** and **API Secret**
5. Keep these secure (you'll use them when running the scrobbler)

### Spotify Data Export

1. Go to https://www.spotify.com/account/privacy/
2. Select "Request your extended streaming history" and click "Request data"
3. Wait for the export (can take a few days)
4. Download the zip file. It should be called `my_spotify_history.zip` when you download it.

## Usage

### Step 1: Prepare Your History

Extract and batch your Spotify data:

```bash
python prepare_history.py my_spotify_history.zip [limit]
```

**Arguments:**
- `my_spotify_history.zip` - Path to your Spotify data export
- `limit` (optional) - Maximum tracks per batch file (default: 2600)

**Output:**
Creates a `scrobble_batches/` folder with JSON files containing cleaned track data. Only tracks played for 30+ seconds are included.

**Example:**
```bash
python prepare_history.py my_spotify_history.zip 1000
```

### Step 2: Scrobble to Last.fm

Send each batch to Last.fm:

```bash
python scrobble_json.py scrobble_batches/batch_001.json <API_KEY> <API_SECRET>
```

**Arguments:**
- Batch file path
- Last.fm API Key
- Last.fm API Secret

The script will prompt you for your Last.fm username and password.

**Example:**
```bash
python scrobble_json.py scrobble_batches/batch_001.json abc123def456 xyz789abc123
```

## Important: Daily Scrobble Limit

⚠️ **Last.fm imposes a daily scrobbling limit.** The exact limit is not publicly documented, but it's typically **2000-3000 scrobbles per day**. 

If you exceed this limit:
- Excess scrobbles may be silently dropped
- Your account may be temporarily rate-limited
- It's recommended to:
  - Space out your batches over multiple days
  - Use smaller batch sizes
  - Run batches during different times/days

## How It Works

### prepare_history.py

1. **Extracts** your Spotify data from the provided zip file
2. **Normalizes** track data (Spotify has multiple JSON formats over time)
3. **Filters** tracks played for less than 30 seconds (likely skips)
4. **Batches** tracks into manageable chunks (default 2600 per file)
5. **Outputs** clean JSON files ready for scrobbling

### scrobble_json.py

1. **Authenticates** with Last.fm using your credentials
2. **Loads** the prepared JSON batch
3. **Sends** tracks in 50-track chunks (Last.fm API limit)
4. **Removes** successfully scrobbled tracks from the JSON file
5. **Deletes** the JSON file when all tracks are successfully scrobbled
6. **Handles** errors gracefully with automatic retry delays

## Notes

- All tracks are scrobbled with the current timestamp
- The script automatically removes successfully scrobbled entries from the JSON file
- When a batch is completely scrobbled, the JSON file is deleted
- If scrobbling is interrupted, you can resume by running the script again - remaining tracks stay in the file
- Requires internet connection for Last.fm API calls
- Can take several hours to scrobble a full history depending on batch sizes and rate limits

## License

MIT
