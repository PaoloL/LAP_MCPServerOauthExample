from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
import uvicorn
from a2a_calendar_executor import GoogleCalendarExecutor
import argparse

server_host = '0.0.0.0'
server_port = 4000

def initialize_server(port):
    get_skill = AgentSkill(
        id='get_events',
        name='Google Calendar Get',
        description='Returns events from Google Calendar',
        tags=['Get Events']
    )
    set_skill = AgentSkill(
        id='set_events',
        name='Google Calendar Set',
        description='Creates events on Google Calendar',
        tags=['Set Events']
    )
    agent_card = AgentCard(
        name='Google Calendar Agent',
        description='Get and Set Google Calendar events',
        url=f'http://localhost:{port}/',
        version='1.0.0',
        default_input_modes=['text'],
        default_output_modes=['text'],
        capabilities=AgentCapabilities(streaming=False),
        skills=[get_skill, set_skill]
    )
    return agent_card

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", type=str, default="0.0.0.0")
    parser.add_argument("--port", type=int, default=4000)
    args = parser.parse_args()
    port = args.port
    return port

if __name__ == "__main__":
    server_port = parse_args()
    print(f"Starting Calendar Assistant Agent server on {server_host} port {server_port}")
    my_agent_card = initialize_server(server_port)

    agent_executor = GoogleCalendarExecutor()
    
    request_handler = DefaultRequestHandler(
        agent_executor=GoogleCalendarExecutor(),
        task_store=InMemoryTaskStore(),
    )

    server = A2AStarletteApplication(
        agent_card=my_agent_card,
        http_handler=request_handler
    )

    uvicorn.run(server.build(), host=server_host, port=server_port)