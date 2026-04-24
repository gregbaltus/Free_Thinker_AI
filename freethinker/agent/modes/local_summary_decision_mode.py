import re

from langchain_core.messages import HumanMessage, SystemMessage

from ..context import AgentContext
from .base_mode import BaseMode


class LocalSummaryDecisionMode(BaseMode):
    def execute(self, context: AgentContext, latest_thought: str = "", **kwargs) -> bool:
        system = self.prompt_builder.build_system("mode2_decision.md", context)
        user = self.prompt_builder.build_user_message(context)
        if latest_thought:
            user += f"\n\n## Latest thought (just produced)\n\n{latest_thought}"
        user += "\n\nProvide your decision now."

        response = self.model.invoke([
            SystemMessage(content=system),
            HumanMessage(content=user),
        ])
        return self._parse(response.content)

    def _parse(self, text: str) -> bool:
        m = re.search(r"DECISION:\s*(YES|NO)", text, re.IGNORECASE)
        if m:
            return m.group(1).upper() == "YES"
        return "YES" in text.upper()
