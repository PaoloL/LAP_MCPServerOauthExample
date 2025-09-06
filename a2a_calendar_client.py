import asyncio
import httpx
from uuid import uuid4
from a2a.client import A2ACardResolver, ClientFactory, ClientConfig
from a2a.types import MessageSendParams, SendMessageRequest, Message, Role, Part, TextPart, DataPart

server_url = 'http://localhost:4000'

def print_agent_capabilities(agent_card):
    print(f"Agent Description: {agent_card.description}")
    print("Agent Skills:")
    for skill in agent_card.skills:
        print(f"  - {skill.name}: {skill.description}")

def send_text_message():
    message_payload = "Hello World"

    message = Message(
        kind="message",
        role=Role.user,
        parts=[Part(root=TextPart(kind="text", text=message_payload))],
        message_id=uuid4().hex
    )
    return message

def send_data_message():
    message_payload = {
        "action": "get_events",
        "start_date": "2025-06-01",
        "end_date": "2025-06-30",
        "message": "Can you get me events from January to June 2025?"
    }
    
    message = Message(
        kind="message",
        role=Role.user,
        parts = [Part(root=DataPart(data=message_payload))],
        message_id=uuid4().hex
    )
    return message
    
async def start_connection():

    agent_httpx_client = httpx.AsyncClient()
    
    resolver = A2ACardResolver(
            httpx_client=agent_httpx_client,
            base_url=server_url
        )
    server_agent_card = await resolver.get_agent_card()
    print_agent_capabilities(server_agent_card)

    client_config = ClientConfig(streaming=False,httpx_client=agent_httpx_client)
    client_factory = ClientFactory(client_config)
    client = client_factory.create(server_agent_card)
    
    message = send_text_message()
    async for update in client.send_message(message):
        print(update)

    return None

def main():
    print("Server Info")

    print("CLIENT-1: Get all events of this month")
    asyncio.run(start_connection())
    print("CLIENT-2: Get all events of previous month")
    asyncio.run(start_connection())
    
if __name__ == '__main__':
    main()
