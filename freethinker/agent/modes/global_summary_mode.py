from langchain_core.messages import HumanMessage, SystemMessage

from ..context import AgentContext
from .base_mode import BaseMode


class GlobalSummaryMode(BaseMode):
    def execute(self, context: AgentContext, latest_thought: str = "", **kwargs) -> str:
        system = self.prompt_builder.build_system("mode3_global_summary.md", context)
        user = self.prompt_builder.build_user_message(context)
        if latest_thought:
            user += f"\n\n## Latest thought (just produced)\n\n{latest_thought}"
        user += "\n\nWrite the updated Global Summary now."

        response = self.model.invoke([
            SystemMessage(content=system),
            HumanMessage(content=user),
        ])
        return response.content
