"""Pydantic schemas for data structures used across agents."""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class FunctionInfo(BaseModel):
    """Information about a function in the code."""
    name: str
    parameters: List[str] = Field(default_factory=list)
    return_type: Optional[str] = None


class CodeAnalysis(BaseModel):
    """Output from Agent 1: Code Analyzer."""
    language: str
    version: Optional[str] = None
    frameworks: List[str] = Field(default_factory=list)
    libraries: List[str] = Field(default_factory=list)
    built_in_functions: List[str] = Field(default_factory=list)
    custom_functions: List[FunctionInfo] = Field(default_factory=list)
    classes: List[str] = Field(default_factory=list)
    methods: List[str] = Field(default_factory=list)
    design_patterns: List[str] = Field(default_factory=list)
    complexity: Optional[str] = None
    control_structures: List[str] = Field(default_factory=list)
    data_structures: List[str] = Field(default_factory=list)


class LineExplanation(BaseModel):
    """Explanation for a single line of code."""
    line_number: int
    code: str
    explanation: str


class CodeExplanation(BaseModel):
    """Output from Agent 2: Explanation Generator."""
    overview: str
    line_by_line_explanation: List[LineExplanation] = Field(default_factory=list)
    key_concepts: List[str] = Field(default_factory=list)
    difficulty_appropriate_analogies: List[str] = Field(default_factory=list)
    common_pitfalls: List[str] = Field(default_factory=list)


class QuizQuestion(BaseModel):
    """A single quiz question."""
    type: Literal["multiple_choice", "fill_in_blank", "code_completion", "conceptual"]
    question: str
    options: Optional[List[str]] = None
    correct_answer: str
    explanation: str
    difficulty: str
    tests_concept: str


class Quiz(BaseModel):
    """Output from Agent 4: Quiz Generator."""
    questions: List[QuizQuestion] = Field(default_factory=list)


class CodeLearningResult(BaseModel):
    """Complete result from the code learning pipeline."""
    original_code: str
    difficulty_level: str
    analysis: CodeAnalysis
    explanation: CodeExplanation
    quiz: Quiz
