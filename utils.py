from youtrack_lap import Connection, ProjectsCollection, ProjectsResource, IssueResource, IssueCollection
import os
from mcp.server.fastmcp import FastMCP


YOUTRACK_URL = "https://r3recube.myjetbrains.com/youtrack/"

def set_url(url: str):
    YOUTRACK_URL = url
    return YOUTRACK_URL

def _read_token_from_file(file_path):
    try:
        with open(file_path, 'r') as file:
            return file.read().strip()
    except FileNotFoundError:
        print(f"Token file not found: {file_path}")
        exit(1)
        return None

def _get_session():
    token_file = os.path.expanduser("secrets/yt_token.txt")
    yt_token = _read_token_from_file(token_file)
    yt_client = Connection(base_url=YOUTRACK_URL, token=yt_token)
    return yt_client

def list_active_projects_name(limit=10):
    try:
        yt_client = _get_session()
        collection = ProjectsCollection(yt_client)
        projects_list = collection.list_projects(fields="id,name,archived,team(name)", top=limit, skip=0)
        active_projects = []
        for project in projects_list:
            if not project.get('archived', True):
                active_projects.append({'name': project.get('name')})
        return active_projects
    except Exception as e:
        return f"Error: {str(e)}"

