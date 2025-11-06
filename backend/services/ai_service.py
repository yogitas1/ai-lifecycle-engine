from anthropic import Anthropic
import os

class AIService:
    def __init__(self):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-3-5-sonnet-20241022"

    async def generate_workflow(self, use_cases: list) -> str:
        """Generate workflow diagram from use cases"""
        prompt = self._build_workflow_prompt(use_cases)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    async def generate_prd(self, use_cases: list) -> str:
        """Generate Product Requirements Document"""
        prompt = self._build_prd_prompt(use_cases)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    async def generate_code(self, use_cases: list, prd: str) -> str:
        """Generate implementation code"""
        prompt = self._build_code_prompt(use_cases, prd)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=8192,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    async def generate_tests(self, use_cases: list, code: str) -> str:
        """Generate test cases"""
        prompt = self._build_test_prompt(use_cases, code)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    async def generate_traceability_matrix(self, use_cases: list, artifacts: dict) -> str:
        """Generate traceability matrix"""
        prompt = self._build_traceability_prompt(use_cases, artifacts)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    def _build_workflow_prompt(self, use_cases: list) -> str:
        use_case_text = "\n".join([
            f"UC{uc['use_case_number']}: {uc['title']} - {uc['description']}"
            for uc in use_cases
        ])
        return f"""Generate a detailed workflow diagram in Mermaid format for the following use cases:

{use_case_text}

Create a comprehensive workflow that shows the flow between these use cases, including decision points, processes, and data flows."""

    def _build_prd_prompt(self, use_cases: list) -> str:
        use_case_text = "\n".join([
            f"UC{uc['use_case_number']}: {uc['title']} - {uc['description']}"
            for uc in use_cases
        ])
        return f"""Create a comprehensive Product Requirements Document (PRD) for the following use cases:

{use_case_text}

Include: Overview, Objectives, User Stories, Functional Requirements, Non-Functional Requirements, Technical Specifications, and Success Metrics."""

    def _build_code_prompt(self, use_cases: list, prd: str) -> str:
        use_case_text = "\n".join([
            f"UC{uc['use_case_number']}: {uc['title']} - {uc['description']}"
            for uc in use_cases
        ])
        return f"""Generate implementation code based on these use cases and PRD:

Use Cases:
{use_case_text}

PRD:
{prd}

Provide complete, production-ready code with proper structure, error handling, and documentation."""

    def _build_test_prompt(self, use_cases: list, code: str) -> str:
        use_case_text = "\n".join([
            f"UC{uc['use_case_number']}: {uc['title']} - {uc['description']}"
            for uc in use_cases
        ])
        return f"""Generate comprehensive test cases for these use cases:

Use Cases:
{use_case_text}

Implementation Code:
{code}

Include unit tests, integration tests, and test scenarios covering all use cases."""

    def _build_traceability_prompt(self, use_cases: list, artifacts: dict) -> str:
        use_case_text = "\n".join([
            f"UC{uc['use_case_number']}: {uc['title']}"
            for uc in use_cases
        ])
        return f"""Create a traceability matrix linking use cases to requirements, code, and tests:

Use Cases:
{use_case_text}

Artifacts: {', '.join(artifacts.keys())}

Format as a markdown table showing the relationships between all artifacts."""
