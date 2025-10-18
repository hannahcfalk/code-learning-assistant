"""Agent 2: Explanation Generator - Creates level-appropriate code explanations."""

import re
import json
from typing import Literal
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate

from schemas import CodeAnalysis, CodeExplanation, LineExplanation


class ExplanationGeneratorAgent:
    """Generates code explanations tailored to difficulty level."""

    def __init__(self, llm: BaseChatModel):
        self.llm = llm

    def generate_explanation(
        self,
        code: str,
        analysis: CodeAnalysis,
        difficulty_level: Literal["beginner", "intermediate", "advanced", "expert"]
    ) -> CodeExplanation:
        """Generate a level-appropriate explanation of the code."""

        # Create context from analysis
        analysis_context = self._format_analysis_context(analysis)

        # Get level-specific instructions
        level_instructions = self._get_level_instructions(difficulty_level)

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert programming instructor who explains code clearly and accurately.
Your goal is to help students understand code at their skill level.

{level_instructions}

When explaining code:
1. Start with a high-level overview
2. Provide line-by-line explanations when helpful
3. Highlight key concepts and learning points
4. Use analogies appropriate to the skill level
5. Mention common pitfalls and gotchas

Code Analysis Context:
{analysis_context}"""),
            ("user", """Explain the following code:

```{language}
{code}
```

Return your explanation in the following JSON format:
{{
    "overview": "A 2-3 sentence overview of what the code does",
    "line_by_line_explanation": [
        {{"line_number": 1, "code": "line of code", "explanation": "what this line does"}},
        ...
    ],
    "key_concepts": ["concept1", "concept2", "concept3"],
    "difficulty_appropriate_analogies": ["analogy1", "analogy2"],
    "common_pitfalls": ["pitfall1", "pitfall2"]
}}

Only return the JSON, no additional text.""")
        ])

        # Format the prompt
        formatted_prompt = prompt.format_messages(
            level_instructions=level_instructions,
            analysis_context=analysis_context,
            language=analysis.language,
            code=code
        )

        # Get response from LLM
        response = self.llm.invoke(formatted_prompt)

        # Parse response
        return self._parse_explanation_response(response, code)

    def _format_analysis_context(self, analysis: CodeAnalysis) -> str:
        """Format the code analysis into a readable context."""
        context_parts = [
            f"Language: {analysis.language}",
        ]

        if analysis.libraries:
            context_parts.append(f"Libraries: {', '.join(analysis.libraries)}")

        if analysis.custom_functions:
            func_names = [f.name for f in analysis.custom_functions]
            context_parts.append(f"Custom Functions: {', '.join(func_names)}")

        if analysis.classes:
            context_parts.append(f"Classes: {', '.join(analysis.classes)}")

        if analysis.control_structures:
            context_parts.append(f"Control Structures: {', '.join(analysis.control_structures)}")

        if analysis.data_structures:
            context_parts.append(f"Data Structures: {', '.join(analysis.data_structures)}")

        if analysis.complexity:
            context_parts.append(f"Complexity: {analysis.complexity}")

        return "\n".join(context_parts)

    def _get_level_instructions(self, level: str) -> str:
        """Get instructions tailored to the difficulty level."""
        instructions = {
            "beginner": """Target Audience: Someone new to programming or this language.
- Use simple, everyday language
- Avoid jargon or explain technical terms when used
- Use real-world analogies (cooking recipes, following directions, etc.)
- Focus on WHAT the code does, not complex WHY questions
- Be encouraging and patient in tone
- Explain basic concepts that experienced programmers take for granted""",

            "intermediate": """Target Audience: Someone with programming experience who knows the basics.
- Use proper technical terminology
- Explain WHY certain approaches are used
- Discuss efficiency and best practices
- Compare alternative approaches when relevant
- Assume knowledge of basic concepts (variables, loops, functions)
- Focus on patterns and problem-solving strategies""",

            "advanced": """Target Audience: Experienced developer looking to deepen understanding.
- Focus on design patterns and architectural decisions
- Discuss performance implications and optimizations
- Explain edge cases and error handling
- Reference language-specific features and idioms
- Discuss trade-offs between different approaches
- Assume strong foundational knowledge""",

            "expert": """Target Audience: Expert developer seeking deep technical insights.
- Analyze algorithmic complexity and performance characteristics
- Discuss memory management and low-level considerations
- Reference language specifications and standards
- Explore advanced patterns and architectural implications
- Discuss scalability, maintainability, and production concerns
- Analyze potential security or concurrency issues"""
        }

        return instructions.get(level, instructions["intermediate"])

    def _parse_explanation_response(self, response, code: str) -> CodeExplanation:
        """Parse the LLM response into a CodeExplanation object."""
        try:
            # Extract content
            content = response.content if hasattr(response, 'content') else str(response)

            # Remove markdown code blocks if present
            content = re.sub(r'```json\s*|\s*```', '', content).strip()

            # Parse JSON
            explanation_dict = json.loads(content)

            # Convert line_by_line_explanation to LineExplanation objects
            if "line_by_line_explanation" in explanation_dict:
                explanation_dict["line_by_line_explanation"] = [
                    LineExplanation(**line) for line in explanation_dict["line_by_line_explanation"]
                ]

            return CodeExplanation(**explanation_dict)

        except (json.JSONDecodeError, Exception) as e:
            # Fallback to basic explanation
            code_lines = code.split('\n')
            return CodeExplanation(
                overview="This code performs a specific programming task.",
                line_by_line_explanation=[
                    LineExplanation(
                        line_number=i+1,
                        code=line,
                        explanation="This line contributes to the overall functionality."
                    )
                    for i, line in enumerate(code_lines) if line.strip()
                ],
                key_concepts=["Programming concepts"],
                difficulty_appropriate_analogies=[],
                common_pitfalls=[]
            )
