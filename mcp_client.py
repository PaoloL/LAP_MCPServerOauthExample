# client.py
# This script handles the OAuth 2.0 flow to get an access token
# and then sends it to a local server for processing.

import requests
import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# IMPORTANT: Replace with your actual client_secrets.json file path
# This file contains your Google Cloud credentials.
CLIENT_SECRETS_FILE = 'secrets/client_secret.json'

# The scopes required to access Google Calendar events.
# Change this if you need different permissions.
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

def get_google_credentials():
    """
    Handles the authentication flow with Google and returns the credentials.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
    if os.path.exists('secrets/token.json'):
        creds = Credentials.from_authorized_user_file('secrets/token.json', SCOPES)

    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing existing token...")
            creds.refresh(Request())
        else:
            print("Launching browser for authentication...")
            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open('secrets/token.json', 'w') as token:
            token.write(creds.to_json())
    
    return creds

def send_token_to_server(access_token):
    """
    Sends the access token to the local server running on port 8080.
    """
    print("\nSending access token to the server...")
    
    try:
        print(access_token)
        # Define the server endpoint URL.
        server_url = "http://localhost:8080/events"
        
        # Prepare the data payload with the access token.
        payload = {"access_token": access_token}
        
        # Send a POST request to the server.
        response = requests.post(server_url, json=payload)
        
        # Check for a successful response.
        response.raise_for_status()
        
        # Print the events received from the server.
        print("Server response (calendar events):")
        print(response.json())
        
    except requests.exceptions.RequestException as e:
        print(f"Error communicating with the server: {e}")
        print("Please ensure server.py is running on port 8080.")

if __name__ == "__main__":
    # First, get the Google credentials.
    try:
        creds = get_google_credentials()
        # Extract the access token from the credentials object.
        token = creds.token
        
        # Second, send the access token to the server.
        send_token_to_server(token)
    except FileNotFoundError:
        print(f"Error: {CLIENT_SECRETS_FILE} not found.")
        print("Please download your client secrets file from the Google Cloud Console.")
        print("and save it as 'client_secrets.json' in the same directory.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
