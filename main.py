"""Main CLI interface for the Code Learning Assistant."""

import argparse
import json
import sys
from typing import Optional

from orchestrator import CodeLearningAssistant
from schemas import CodeLearningResult


def format_output(result: CodeLearningResult, format_type: str = "pretty") -> str:
    """Format the result for display."""
    if format_type == "json":
        return result.model_dump_json(indent=2)

    # Pretty format
    output = []
    output.append("=" * 80)
    output.append("CODE LEARNING ASSISTANT - ANALYSIS COMPLETE")
    output.append("=" * 80)
    output.append("")

    # Code Analysis
    output.append("📊 CODE ANALYSIS")
    output.append("-" * 80)
    output.append(f"Language: {result.analysis.language}")
    if result.analysis.libraries:
        output.append(f"Libraries: {', '.join(result.analysis.libraries)}")
    if result.analysis.custom_functions:
        func_names = [f.name for f in result.analysis.custom_functions]
        output.append(f"Functions: {', '.join(func_names)}")
    if result.analysis.classes:
        output.append(f"Classes: {', '.join(result.analysis.classes)}")
    if result.analysis.complexity:
        output.append(f"Complexity: {result.analysis.complexity}")
    output.append("")

    # Explanation
    output.append("📖 EXPLANATION")
    output.append("-" * 80)
    output.append(f"Level: {result.difficulty_level.upper()}")
    output.append("")
    output.append("Overview:")
    output.append(result.explanation.overview)
    output.append("")

    if result.explanation.line_by_line_explanation:
        output.append("Line-by-Line Breakdown:")
        for line_exp in result.explanation.line_by_line_explanation:
            output.append(f"  Line {line_exp.line_number}: {line_exp.code}")
            output.append(f"    → {line_exp.explanation}")
        output.append("")

    if result.explanation.key_concepts:
        output.append("Key Concepts:")
        for concept in result.explanation.key_concepts:
            output.append(f"  • {concept}")
        output.append("")

    if result.explanation.difficulty_appropriate_analogies:
        output.append("Analogies:")
        for analogy in result.explanation.difficulty_appropriate_analogies:
            output.append(f"  • {analogy}")
        output.append("")

    if result.explanation.common_pitfalls:
        output.append("Common Pitfalls:")
        for pitfall in result.explanation.common_pitfalls:
            output.append(f"  ⚠️  {pitfall}")
        output.append("")

    # Quiz
    output.append("❓ QUIZ")
    output.append("-" * 80)
    output.append(f"Test your understanding with {len(result.quiz.questions)} questions:")
    output.append("")

    for i, question in enumerate(result.quiz.questions, 1):
        output.append(f"Question {i} [{question.type}]:")
        output.append(f"  {question.question}")
        if question.options:
            for option in question.options:
                output.append(f"    {option}")
        output.append(f"  Answer: {question.correct_answer}")
        output.append(f"  Explanation: {question.explanation}")
        output.append(f"  Tests: {question.tests_concept}")
        output.append("")

    output.append("=" * 80)
    return "\n".join(output)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Code Learning Assistant - Understand code through AI-powered analysis"
    )
    parser.add_argument(
        "code_file",
        nargs="?",
        help="Path to file containing code to analyze (or use --code)"
    )
    parser.add_argument(
        "--code",
        type=str,
        help="Code snippet as a string (alternative to code_file)"
    )
    parser.add_argument(
        "--level",
        choices=["beginner", "intermediate", "advanced", "expert"],
        default="beginner",
        help="Difficulty level for explanations (default: beginner)"
    )
    parser.add_argument(
        "--format",
        choices=["pretty", "json"],
        default="pretty",
        help="Output format (default: pretty)"
    )
    parser.add_argument(
        "--provider",
        choices=["anthropic", "openai"],
        help="LLM provider to use (default: from .env)"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output file path (default: print to stdout)"
    )

    args = parser.parse_args()

    # Get code from file or command line
    if args.code_file:
        try:
            with open(args.code_file, 'r') as f:
                code = f.read()
        except FileNotFoundError:
            print(f"Error: File '{args.code_file}' not found.", file=sys.stderr)
            sys.exit(1)
    elif args.code:
        code = args.code
    else:
        print("Error: Please provide code via --code or a file path.", file=sys.stderr)
        parser.print_help()
        sys.exit(1)

    if not code.strip():
        print("Error: Code is empty.", file=sys.stderr)
        sys.exit(1)

    # Initialize assistant
    try:
        assistant = CodeLearningAssistant(llm_provider=args.provider)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    # Run analysis
    try:
        result = assistant.analyze_and_explain(
            code=code,
            difficulty_level=args.level
        )
    except Exception as e:
        print(f"Error during analysis: {e}", file=sys.stderr)
        sys.exit(1)

    # Format output
    formatted_output = format_output(result, args.format)

    # Write or print output
    if args.output:
        with open(args.output, 'w') as f:
            f.write(formatted_output)
        print(f"Results written to {args.output}")
    else:
        print(formatted_output)


if __name__ == "__main__":
    main()
