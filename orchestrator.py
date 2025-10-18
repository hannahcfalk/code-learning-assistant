"""Orchestrator for the Code Learning Assistant using LangChain."""

import os
from typing import Literal, Optional
from dotenv import load_dotenv

from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel

from agents import CodeAnalyzerAgent, ExplanationGeneratorAgent, QuizGeneratorAgent
from schemas import CodeLearningResult


class CodeLearningAssistant:
    """Main orchestrator that coordinates all agents."""

    def __init__(
        self,
        llm: Optional[BaseChatModel] = None,
        llm_provider: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """
        Initialize the Code Learning Assistant.

        Args:
            llm: Pre-configured LLM instance (optional)
            llm_provider: "anthropic" or "openai" (optional, defaults to env var)
            api_key: API key for the LLM provider (optional, defaults to env var)
        """
        # Load environment variables
        load_dotenv()

        # Initialize LLM
        if llm is not None:
            self.llm = llm
        else:
            self.llm = self._initialize_llm(llm_provider, api_key)

        # Initialize agents
        self.code_analyzer = CodeAnalyzerAgent(self.llm)
        self.explanation_generator = ExplanationGeneratorAgent(self.llm)
        self.quiz_generator = QuizGeneratorAgent(self.llm)

    def _initialize_llm(
        self,
        provider: Optional[str] = None,
        api_key: Optional[str] = None
    ) -> BaseChatModel:
        """Initialize the LLM based on provider."""
        provider = provider or os.getenv("LLM_PROVIDER", "anthropic")

        if provider.lower() == "anthropic":
            api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError(
                    "ANTHROPIC_API_KEY not found. "
                    "Set it in .env file or pass it as an argument."
                )
            return ChatAnthropic(
                model="claude-sonnet-4-5-20250929",
                api_key=api_key,
                temperature=0.3
            )
        elif provider.lower() == "openai":
            api_key = api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError(
                    "OPENAI_API_KEY not found. "
                    "Set it in .env file or pass it as an argument."
                )
            return ChatOpenAI(
                model="gpt-4",
                api_key=api_key,
                temperature=0.3
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

    def analyze_and_explain(
        self,
        code: str,
        difficulty_level: Literal["beginner", "intermediate", "advanced", "expert"] = "beginner"
    ) -> CodeLearningResult:
        """
        Main pipeline: Analyze code, generate explanation, and create quiz.

        Args:
            code: The code snippet to analyze
            difficulty_level: Target difficulty level for explanations and quiz

        Returns:
            CodeLearningResult containing analysis, explanation, and quiz
        """
        print("Step 1/3: Analyzing code structure...")
        analysis = self.code_analyzer.analyze(code)

        print("Step 2/3: Generating explanation...")
        explanation = self.explanation_generator.generate_explanation(
            code=code,
            analysis=analysis,
            difficulty_level=difficulty_level
        )

        print("Step 3/3: Creating quiz questions...")
        quiz = self.quiz_generator.generate_quiz(
            code=code,
            analysis=analysis,
            explanation=explanation,
            difficulty_level=difficulty_level
        )

        print("Done!")

        return CodeLearningResult(
            original_code=code,
            difficulty_level=difficulty_level,
            analysis=analysis,
            explanation=explanation,
            quiz=quiz
        )

    def analyze_only(self, code: str):
        """Run only code analysis."""
        return self.code_analyzer.analyze(code)

    def explain_only(
        self,
        code: str,
        difficulty_level: Literal["beginner", "intermediate", "advanced", "expert"] = "beginner"
    ):
        """Run only explanation generation."""
        analysis = self.code_analyzer.analyze(code)
        return self.explanation_generator.generate_explanation(
            code=code,
            analysis=analysis,
            difficulty_level=difficulty_level
        )
