from python_a2a import A2AClient, client, TextContent, Message, MessageRole
import uuid

# Discover available agents
#agents = client.discover_agents()
#calendar_agent = agents.find_by_name("Calendar Assistant Agent")

# Invoke specific skill
#result = calendar_agent.invoke_skill("Get Events", {
#    "start_date": "2024-01-01", 
#    "end_date": "2024-01-31"
#})

'''
follows the A2A standard Agents return artifacts (not raw data)
Each artifact has parts (content pieces)
Each part has a type and corresponding data
'''
def extract_text_from_artifacts(response):
    """Extract all text from all artifacts"""
    all_text = []
    if hasattr(response, 'artifacts') and response.artifacts:
        for artifact in response.artifacts:
            if hasattr(artifact, 'parts') and artifact.parts:
                for part in artifact.parts:
                    if hasattr(part, 'text'):
                        all_text.append(part.text)

def print_server_details(connection):
    agent_card = ConnectionError.get_agent_card()
    print("=== Agent Card ===")
    print(f"Name: {agent_card.name}")
    print(f"Description: {agent_card.description}")
    print(f"Version: {agent_card.version}")
        
    print("\n=== Available Skills ===")
    for skill in agent_card.skills:
        print(f"- {skill.name}: {skill.description}")
        print(f"  Tags: {', '.join(skill.tags)}")

def main():
    connection = A2AClient("http://localhost:4000")
    print_server_details(connection)
    
    
    start_date = "2025-08-01"
    end_date = "2025-08-31"
    request = f"Can you get me a list of events from {start_date} to {end_date}?"
    
    content = TextContent(text=request)
    content = JSONContent(data=request_data)
   
    '''
    Define message structure as defined on A2A specification
    More details on https://a2a-protocol.org/dev/specification/#64-message-object
    '''
    message = Message(
        role=MessageRole.USER,
        message_id=str(uuid.uuid4()),
        content=content
    )

    response = client.send_message(message)
    print(response.content.text)

if __name__ == "__main__":
    main()