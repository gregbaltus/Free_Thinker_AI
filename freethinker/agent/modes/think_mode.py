from langchain_core.messages import HumanMessage, SystemMessage

from ..context import AgentContext
from .base_mode import BaseMode


class ThinkMode(BaseMode):
    def execute(self, context: AgentContext, **kwargs) -> str:
        system = self.prompt_builder.build_system("mode1_think.md", context)
        user = self.prompt_builder.build_user_message(context) + "\n\nContinue."
        response = self.model.invoke([
            SystemMessage(content=system),
            HumanMessage(content=user),
        ])
        return response.content
