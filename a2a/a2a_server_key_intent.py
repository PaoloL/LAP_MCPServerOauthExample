'''
Implement an A2A agent witk keyword based intent
Server don't invoke any LLM to decide the right skill for the request
'''
from python_a2a import A2AServer, skill, agent, run_server
from python_a2a import TaskStatus, TaskState
from utils import gcal_get
import boto3, botocore.exceptions
import logging, json 

logging.getLogger('botocore').setLevel(logging.INFO)

'''
This decorator configure A2A agent with discoverable metadata (cards and skills)
Automatically generates the AgentCard from class metadata and discovers skills
The @agent decorator is equivalent to defining an AgentCard and AgentSkills.
'''
@agent(
    name="Calendar Assistant Agent",
    description="A simple agent that responds to request about events in calendar",
    version="1.0.0"
)
class GreetingAgent(A2AServer):

    '''
    Defines the constructor method 
    This constructor initializes the AWS Bedrock client
    '''
    def __init__(self):
        super().__init__()
        self.bedrock_client = boto3.client('bedrock-runtime', region_name='eu-west-1')


    '''
    This decorator configures the agent with a skill.
    The @skill decorator is equivalent to defining an AgentSkill.
    '''
    @skill(
        name="Get Events",
        description="Get list of events from calendar",
        tags=["calendar", "events", "schedule"]
    )
    def get_events(self, start_date, end_date):
        print(f"Getting events from {start_date} to {end_date}")
        return gcal_get.get_events(start_date, end_date)

    '''
    The handle_task method name is part of the A2A protocol contract
    A2AServer has a base handle_task method (abstract)
    Your handle_task method replaces (override) the parent class implementation
    '''
    def handle_task(self, task):
        try:
            data = ""
            action = ""
            response = "No valid request received"
           
            task_message = task.message or {}
            message_content = task_message.get("content", {})
            message_content_text = message_content.get("text")

            '''
            python-a2a library at this moment suport only ContentText
            Client always send a text message, so you need to transform in json object
            '''
            if isinstance(message_content_text, dict):
                action = content_message.get("action", "")
                start_date = content_message.get("start_date", {})
                end_date = content_message.get("end_date", {})
                message = content_message.get("message", "")
            elif isinstance(message_content_text, str):
                content_message = json.loads(message_content_text)
                action = content_message.get("action", "")
                start_date = content_message.get("start_date", {})
                end_date = content_message.get("end_date", {})
                message = content_message.get("message", "")

            if  action == "get_events":
                print("Get events skill detected")
                events = self.get_events(start_date, end_date)
                response = f"Here are your calendar events: {events}"


            '''
            Create a task response, follows the A2A standard for structured responses where:
            - Agents return artifacts (not raw data)
            - Each artifact has parts (content pieces)
            - Each part has a type and corresponding data
            '''
            task.artifacts = [{
                    "parts": [{"type": "text", "text": response}]
                }]
            task.status = TaskStatus(state=TaskState.COMPLETED)
            print(f"Task completed with artifacts: {task.artifacts}")
        except Exception as e:
            print(f"Error in handle_task: {e}")
            task.artifacts = [{
                "parts": [{"type": "text", "text": f"Server error: {str(e)}"}]
            }]
            task.status = TaskStatus(state=TaskState.FAILED)
        return task

# Run the server
if __name__ == "__main__":
    print("Starting Calendar Assistant Agent server on port 4000")
    agent = GreetingAgent()
    run_server(agent, port=4000)