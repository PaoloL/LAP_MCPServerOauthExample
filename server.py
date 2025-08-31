import logging
import signal
import sys
from typing import Any
from mcp.server.fastmcp import FastMCP
from utils import list_active_projects_name as lapn


# Initialize FastMCP server
mcp = FastMCP("youtrack")
fastmcp_logger = logging.getLogger('mcp.server.fastmcp')

import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]

def get_credentials():
    try:
        creds = None
        if os.path.exists("secrets/token.json"):
            creds = Credentials.from_authorized_user_file("secrets/token.json", SCOPES)
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file("secrets/credentials.json", SCOPES)
                creds = flow.run_local_server(port=0)
                # Save the credentials for the next run
            with open("secrets/token.json", "w") as token:
                token.write(creds.to_json())
        return creds
    except Exception as error:
        print(f"An error occurred: {error}")

def get_events(start_date, end_date):
    """ 
    Get events from Google Calendar starting from start_Date and for the specified number of days
    """
    creds = get_credentials()
    if not creds.valid and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    try:
        service = build("calendar", "v3", credentials=creds)
        # Handle different date formats
        try:
            start_date = datetime.datetime.fromisoformat(start_date)
            end_date = datetime.datetime.fromisoformat(end_date)
        except ValueError:
            # Try parsing as YYYY-MM-DD format
            start_date = datetime.datetime.strptime(start_date, '%Y-%m-%d')
            end_date = datetime.datetime.strptime(end_date, '%Y-%m-%d')
        # Convert date in Gcal required format
        start_iso = start_date.isoformat() + 'Z'
        end_iso = end_date.isoformat() + 'Z'
        # Call the Calendar API
        events_result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=start_iso,
                timeMax=end_iso,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events = events_result.get("items", [])
        filtered_events = []
        for event in events:
            filtered_event = {
                'title': event.get('summary', 'No Title'),
                'start': event['start'].get('dateTime', event['start'].get('date')),
                'end': event['end'].get('dateTime', event['end'].get('date')),
                'participants': [attendee.get('email', '') for attendee in event.get('attendees', [])]
            }
            filtered_events.append(filtered_event)
        return filtered_events
    except HttpError as error:
        print(f"An error occurred: {error}")


@mcp.tool()
async def list_active_projects_name(limit: int = 10):
    """Get all active YouTrack project names.
    
    Returns a list of active (non-archived) project names from YouTrack.
    Use this when you need to see what projects are available for work logging.
    
    Returns:
        List of dictionaries with 'name' key containing project names
    """
    fastmcp_logger.debug("Tools invoked") 
    return lapn(limit)
   

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.DEBUG,
        filename='logs/server.log',
        format='%(asctime)s - %(name)s - %(levelname)s - %(funcName)s - %(message)s'
    )
    
    fastmcp_logger.setLevel(logging.DEBUG)
    fastmcp_logger.debug("Server starting ...")
    mcp.run(transport='stdio')