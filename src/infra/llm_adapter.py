from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage
from config import Config

class LLMClient:
    def __init__(self):
        self.llm = AzureChatOpenAI(
            azure_deployment=Config.AZURE_DEPLOYMENT,
            api_version=Config.AZURE_VERSION,
            azure_endpoint=Config.AZURE_ENDPOINT,
            api_key=Config.AZURE_KEY,
            temperature=0
        )

    def generate(self, prompt: str) -> str:
        response = self.llm.invoke([SystemMessage(content=prompt)])
        return response.content
