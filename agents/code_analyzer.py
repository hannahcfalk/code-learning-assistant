"""Agent 1: Code Analyzer - Extracts code structure and metadata."""

import ast
import re
from typing import Dict, Any
from pygments.lexers import guess_lexer, get_lexer_by_name
from pygments.util import ClassNotFound

from langchain_core.language_models import BaseChatModel

from schemas import CodeAnalysis, FunctionInfo


class CodeAnalyzerAgent:
    """Analyzes code structure using AST parsing and LLM-based analysis."""

    def __init__(self, llm: BaseChatModel):
        self.llm = llm

    def analyze(self, code: str) -> CodeAnalysis:
        """Analyze code and extract metadata."""
        # Detect language
        language = self._detect_language(code)

        # Try AST parsing for Python
        if language.lower() == "python":
            analysis = self._analyze_python_ast(code)
        else:
            # Use LLM for other languages
            analysis = self._analyze_with_llm(code, language)

        return analysis

    def _detect_language(self, code: str) -> str:
        """Detect programming language using pygments."""
        try:
            lexer = guess_lexer(code)
            return lexer.name
        except ClassNotFound:
            return "Unknown"

    def _analyze_python_ast(self, code: str) -> CodeAnalysis:
        """Analyze Python code using AST."""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            # Fallback to LLM if parsing fails
            return self._analyze_with_llm(code, "Python")

        analysis_data = {
            "language": "Python",
            "libraries": [],
            "built_in_functions": [],
            "custom_functions": [],
            "classes": [],
            "methods": [],
            "control_structures": [],
            "data_structures": [],
        }

        # Extract imports
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                analysis_data["libraries"].extend([alias.name for alias in node.names])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    analysis_data["libraries"].append(node.module)

        # Extract functions
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                params = [arg.arg for arg in node.args.args]
                func_info = FunctionInfo(
                    name=node.name,
                    parameters=params,
                    return_type=None  # Could extract from type hints
                )
                analysis_data["custom_functions"].append(func_info)

        # Extract classes
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                analysis_data["classes"].append(node.name)
                # Extract methods
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        analysis_data["methods"].append(f"{node.name}.{item.name}")

        # Detect control structures
        for node in ast.walk(tree):
            if isinstance(node, ast.If):
                if "if/else" not in analysis_data["control_structures"]:
                    analysis_data["control_structures"].append("if/else")
            elif isinstance(node, (ast.For, ast.While)):
                if "loops" not in analysis_data["control_structures"]:
                    analysis_data["control_structures"].append("loops")
            elif isinstance(node, ast.Try):
                if "try/except" not in analysis_data["control_structures"]:
                    analysis_data["control_structures"].append("try/except")

        # Detect data structures
        for node in ast.walk(tree):
            if isinstance(node, ast.List):
                if "list" not in analysis_data["data_structures"]:
                    analysis_data["data_structures"].append("list")
            elif isinstance(node, ast.Dict):
                if "dict" not in analysis_data["data_structures"]:
                    analysis_data["data_structures"].append("dict")
            elif isinstance(node, ast.Set):
                if "set" not in analysis_data["data_structures"]:
                    analysis_data["data_structures"].append("set")
            elif isinstance(node, ast.Tuple):
                if "tuple" not in analysis_data["data_structures"]:
                    analysis_data["data_structures"].append("tuple")

        # Detect built-in functions
        builtin_functions = {
            'print', 'len', 'range', 'enumerate', 'zip', 'map', 'filter',
            'sorted', 'sum', 'max', 'min', 'abs', 'round', 'type', 'isinstance',
            'open', 'input', 'str', 'int', 'float', 'list', 'dict', 'set', 'tuple'
        }

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in builtin_functions:
                        if node.func.id not in analysis_data["built_in_functions"]:
                            analysis_data["built_in_functions"].append(node.func.id)

        return CodeAnalysis(**analysis_data)

    def _analyze_with_llm(self, code: str, language: str) -> CodeAnalysis:
        """Use LLM to analyze code when AST parsing is not available."""
        prompt = f"""Analyze the following {language} code and extract detailed metadata.

Code:
```
{code}
```

Please provide a comprehensive analysis including:
1. Language and version (if identifiable)
2. Frameworks and libraries used
3. Built-in functions/methods called
4. Custom functions defined (with parameters)
5. Classes and methods
6. Design patterns used
7. Time complexity (Big O notation)
8. Control structures (if/else, loops, try/catch, etc.)
9. Data structures used (arrays, objects, lists, etc.)

Return your analysis in the following JSON format:
{{
    "language": "{language}",
    "version": "version string or null",
    "frameworks": ["framework1", "framework2"],
    "libraries": ["lib1", "lib2"],
    "built_in_functions": ["func1", "func2"],
    "custom_functions": [{{"name": "funcName", "parameters": ["param1"], "return_type": "type or null"}}],
    "classes": ["Class1", "Class2"],
    "methods": ["method1", "method2"],
    "design_patterns": ["pattern1"],
    "complexity": "O(n) or description",
    "control_structures": ["if/else", "loops"],
    "data_structures": ["array", "object"]
}}

Only return the JSON, no additional text."""

        response = self.llm.invoke(prompt)

        # Parse response
        import json
        try:
            # Extract JSON from response
            content = response.content if hasattr(response, 'content') else str(response)
            # Remove markdown code blocks if present
            content = re.sub(r'```json\s*|\s*```', '', content).strip()
            analysis_dict = json.loads(content)

            # Convert custom_functions to FunctionInfo objects
            if "custom_functions" in analysis_dict:
                analysis_dict["custom_functions"] = [
                    FunctionInfo(**func) for func in analysis_dict["custom_functions"]
                ]

            return CodeAnalysis(**analysis_dict)
        except (json.JSONDecodeError, Exception) as e:
            # Fallback to basic analysis
            return CodeAnalysis(
                language=language,
                frameworks=[],
                libraries=[],
                built_in_functions=[],
                custom_functions=[],
                classes=[],
                methods=[],
                design_patterns=[],
                control_structures=[],
                data_structures=[]
            )
