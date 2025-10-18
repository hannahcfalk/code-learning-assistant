"""Agent 4: Quiz Generator - Creates interactive quiz questions."""

import re
import json
from typing import Literal
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate

from schemas import CodeAnalysis, CodeExplanation, Quiz, QuizQuestion


class QuizGeneratorAgent:
    """Generates quiz questions to test code understanding."""

    def __init__(self, llm: BaseChatModel):
        self.llm = llm

    def generate_quiz(
        self,
        code: str,
        analysis: CodeAnalysis,
        explanation: CodeExplanation,
        difficulty_level: Literal["beginner", "intermediate", "advanced", "expert"]
    ) -> Quiz:
        """Generate quiz questions based on the code and explanation."""

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at creating educational quiz questions for programming.
Your goal is to test deep understanding of code, not just surface-level memorization.

Question Types to Use:
1. multiple_choice - Test conceptual understanding with 4 options
2. fill_in_blank - Test syntax and terminology knowledge
3. code_completion - Test ability to complete or modify code
4. conceptual - Test understanding of design decisions and trade-offs

Guidelines:
- Create 5-7 diverse questions
- Cover different aspects of the code (syntax, logic, output, concepts)
- Make questions challenging but fair for the {difficulty_level} level
- Ensure all questions have clear, unambiguous answers
- Provide detailed explanations for answers
- Include distractor options that reveal common misconceptions"""),
            ("user", """Based on the following code and explanation, generate quiz questions:

CODE:
```{language}
{code}
```

KEY CONCEPTS: {key_concepts}

OVERVIEW: {overview}

Return your quiz in the following JSON format:
{{
    "questions": [
        {{
            "type": "multiple_choice",
            "question": "Question text?",
            "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
            "correct_answer": "A) Option 1",
            "explanation": "Why this is correct and others are wrong",
            "difficulty": "{difficulty_level}",
            "tests_concept": "What concept this tests"
        }},
        {{
            "type": "fill_in_blank",
            "question": "Complete this code: def example(_____):",
            "options": null,
            "correct_answer": "param1, param2",
            "explanation": "Explanation of the answer",
            "difficulty": "{difficulty_level}",
            "tests_concept": "Function parameters"
        }},
        ...
    ]
}}

Only return the JSON, no additional text.""")
        ])

        # Format the prompt
        formatted_prompt = prompt.format_messages(
            difficulty_level=difficulty_level,
            language=analysis.language,
            code=code,
            key_concepts=", ".join(explanation.key_concepts),
            overview=explanation.overview
        )

        # Get response from LLM
        response = self.llm.invoke(formatted_prompt)

        # Parse response
        return self._parse_quiz_response(response)

    def _parse_quiz_response(self, response) -> Quiz:
        """Parse the LLM response into a Quiz object."""
        try:
            # Extract content
            content = response.content if hasattr(response, 'content') else str(response)

            # Remove markdown code blocks if present
            content = re.sub(r'```json\s*|\s*```', '', content).strip()

            # Parse JSON
            quiz_dict = json.loads(content)

            # Convert questions to QuizQuestion objects
            if "questions" in quiz_dict:
                quiz_dict["questions"] = [
                    QuizQuestion(**q) for q in quiz_dict["questions"]
                ]

            return Quiz(**quiz_dict)

        except (json.JSONDecodeError, Exception) as e:
            # Fallback to basic quiz
            return Quiz(
                questions=[
                    QuizQuestion(
                        type="conceptual",
                        question="What is the primary purpose of this code?",
                        options=None,
                        correct_answer="To perform a specific programming task.",
                        explanation="This is a general question about the code's purpose.",
                        difficulty="beginner",
                        tests_concept="Code comprehension"
                    )
                ]
            )
