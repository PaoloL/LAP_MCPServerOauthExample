from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.utils import new_agent_parts_message, new_agent_text_message
from utils import gcal_get
from a2a.types import DataPart, Part
import boto3


class GoogleCalendarExecutor(AgentExecutor):

    def __init__(self):
        self.bedrock_client = boto3.client('bedrock-runtime', region_name='eu-west-1')

    def _extract_data_message(self,context):
        message = context.message
        if message.parts:
            part = message.parts[0]
            if hasattr(part.root, 'data'):
                data = part.root.data
                return data
            elif hasattr(part.root, 'text'):
                text = part.root.text
                return text
        else:
            return None

    async def execute(self, context: RequestContext,event_queue: EventQueue) -> None:
        message = self._extract_data_message(context)
        if isinstance(message, dict):
            print("Received dict:", message)
            if message['action'] == 'get_events':
                print("Received get_events action")
                events = gcal_get.get_events(message['start_date'], message['end_date'])
                events_dict = {"events": events}
                parts = [Part(root=DataPart(data=events_dict))]
                await event_queue.enqueue_event(new_agent_parts_message(parts))
        elif isinstance(message, str):
            print("Received string:", message)
            result = self.bedrock_client.invoke_model(
                modelId="eu.anthropic.claude-3-7-sonnet-20250219-v1:0",
                body=message
            )
            await event_queue.enqueue_event(new_agent_text_message(result))
        return ""

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise Exception('cancel not supported')
