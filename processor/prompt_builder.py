"""
Prompt Builder for LLM
Constructs prompts with organizational context
"""

from pathlib import Path


class PromptBuilder:
    """Builds LLM prompts with organizational context"""

    def __init__(self, org_handler):
        self.org_handler = org_handler
        self.template = self._load_template()

    def _load_template(self) -> str:
        """Load prompt template from prompts directory"""
        template_path = Path(__file__).parent.parent / 'prompts' / 'org_system_prompt.md'

        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()

    def build_system_prompt(self) -> str:
        """Build system prompt with organizational context"""
        org_info = self.org_handler.get_organization_info()
        org_data_json = self.org_handler.get_org_data_json()

        prompt = self.template.format(
            organization_name=org_info.get('name', 'Unknown'),
            organization_domain=org_info.get('domain', 'N/A'),
            total_employees=org_info.get('total_employees', 0),
            organizational_data=org_data_json
        )

        return prompt

    def build_user_prompt(self, user_question: str) -> str:
        """Build complete prompt with user question"""
        system_prompt = self.build_system_prompt()
        return f"{system_prompt}\n\n---\n\n**User Question:** {user_question}"