from python_a2a import A2AClient, client, TextContent, Message, MessageRole
import uuid, json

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
    agent_card = connection.get_agent_card()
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
    
    request_data = {
        "action": "get_events",
        "start_date": "2025-06-01",
        "end_date": "2025-06-30",
        "message": "Can you get me events from January to June 2025?"
    }
    
    '''
    JA2A content type specifically for JSON data
    Passes the request variable as the JSON payload
    Creates structured content wraping data in proper A2A JSON format
    '''
    content = TextContent(text=json.dumps(request_data))
    
    '''
    Define message structure as defined on A2A specification
    More details on https://a2a-protocol.org/dev/specification/#64-message-object
    '''
    message = Message(
        role=MessageRole.USER,
        message_id=str(uuid.uuid4()),
        content=content
    )

    response = connection.send_message(message)
    print(response)
    print(response.content)

if __name__ == "__main__":
    main()