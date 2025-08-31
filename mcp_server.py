# server.py
# This script runs a simple Flask web server that receives an access token,
# validates it with Google, and uses it to fetch a list of calendar events.

import requests
from flask import Flask, request, jsonify
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google.auth import exceptions
from googleapiclient.discovery import build
import datetime

# --- NOTE ON SECURITY ---
# The requested flow of receiving an access token from the client is
# generally not recommended for production applications. A more secure
# approach is for the client to send an authorization code to the server,
# and the server then performs the code-to-token exchange securely on
# the backend. This prevents the sensitive access token from being exposed
# to the client. This script is for demonstration purposes only.

app = Flask(__name__)

# Replace with your actual API key or other server-side credentials
# for direct Google API calls if needed. For this flow, the access token
# is what we primarily use.
# API_KEY = "YOUR_API_KEY"

@app.route('/events', methods=['POST'])
def get_events():
    """
    Receives a POST request with an access token, validates it, and
    returns a list of calendar events.
    """
    # 1. Get access token from the request body
    try:
        data = request.get_json()
        access_token = data.get('access_token')
        if not access_token:
            return jsonify({"error": "No access token provided"}), 400
    except Exception as e:
        return jsonify({"error": f"Invalid JSON in request: {e}"}), 400

    # 2. Validate the access token
    try:
        # We can validate the token using Google's tokeninfo endpoint.
        # This is a simple and effective way to ensure the token is valid
        # and not forged.
        token_info_url = f"https://www.googleapis.com/oauth2/v3/tokeninfo?access_token={access_token}"
        token_response = requests.get(token_info_url)
        token_response.raise_for_status() # Raise an exception for bad status codes
        
        # Create a Credentials object from the received access token.
        creds = Credentials(token=access_token)

        # The credentials object can now be used with the Google API client.
        service = build('calendar', 'v3', credentials=creds)

        # 3. Fetch calendar events
        now = datetime.datetime.utcnow().isoformat() + 'Z' # 'Z' indicates UTC time
        
        print("Fetching upcoming events from Google Calendar...")
        events_result = service.events().list(
            calendarId='primary',
            timeMin=now,
            maxResults=10,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        
        if not events:
            return jsonify({"message": "No upcoming events found."}), 200
        else:
            event_list = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                event_list.append({
                    "summary": event['summary'],
                    "start": start
                })
            return jsonify({"events": event_list}), 200

    except requests.exceptions.HTTPError as e:
        # This handles cases where the token is invalid or expired
        if e.response.status_code == 400:
            return jsonify({"error": "Invalid or expired access token."}), 401
        else:
            return jsonify({"error": f"Google API error: {e}"}), 500
    except exceptions.RefreshError as e:
        # This should not happen with this flow but is good practice to include
        return jsonify({"error": f"Token refresh failed: {e}"}), 401
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500

if __name__ == '__main__':
    try:
        print("Server starting. Listening on http://localhost:8080 ...")
        app.run(port=8080, debug=True)
    except Exception as e:
        print(f"An unexpected error occurred: {e}") 