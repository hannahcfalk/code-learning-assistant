"""Example usage of the Code Learning Assistant."""

from orchestrator import CodeLearningAssistant

# Example 1: Simple Python code
code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

for i in range(10):
    print(f"F({i}) = {fibonacci(i)}")
"""

# Initialize the assistant
assistant = CodeLearningAssistant()

# Analyze and explain the code
print("Analyzing code snippet...")
result = assistant.analyze_and_explain(code, difficulty_level="beginner")

# Display results
print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)

print("\nLanguage:", result.analysis.language)
print("Functions:", [f.name for f in result.analysis.custom_functions])
print("\nOverview:", result.explanation.overview)
print("\nKey Concepts:", result.explanation.key_concepts)
print(f"\nQuiz Questions: {len(result.quiz.questions)} questions generated")

# Example 2: Using different difficulty levels
print("\n" + "=" * 80)
print("TESTING DIFFERENT DIFFICULTY LEVELS")
print("=" * 80)

for level in ["beginner", "intermediate", "advanced", "expert"]:
    print(f"\n--- {level.upper()} Level ---")
    result = assistant.explain_only(code, difficulty_level=level)
    print(f"Overview: {result.overview[:100]}...")
