# Code Learning Assistant

A multi-agent system built with LangChain that helps users understand code snippets through detailed analysis, explanations, and interactive quizzes.

## Features

- **Agent 1: Code Analyzer** - Extracts language, functions, methods, frameworks, and code structure
- **Agent 2: Explanation Generator** - Provides level-appropriate explanations (beginner/intermediate/advanced/expert)
- **Agent 4: Quiz Generator** - Creates interactive questions to test understanding

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your API key
```

3. Run the assistant:
```bash
python3 main.py
```

## Usage

```python
from code_learning_assistant import CodeLearningAssistant

assistant = CodeLearningAssistant()

code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""

result = assistant.analyze_and_explain(code, difficulty_level="beginner")
print(result)
```

## Project Structure

- `agents/` - Individual agent implementations
  - `code_analyzer.py` - Code analysis agent
  - `explanation_generator.py` - Explanation generation agent
  - `quiz_generator.py` - Quiz generation agent
- `orchestrator.py` - LangChain pipeline orchestration
- `main.py` - CLI interface
- `schemas.py` - Pydantic models for data structures
