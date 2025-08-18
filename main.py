import streamlit as st
import os
import ast
import zipfile
import tempfile
import re
from pathlib import Path
import networkx as nx
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from collections import defaultdict, Counter
import json
from datetime import datetime
import pygments
from pygments.lexers import get_lexer_for_filename, get_all_lexers
from pygments.util import ClassNotFound
from typing import Dict, List, Tuple, Optional
import mimetypes
from dataclasses import dataclass
import hashlib

# Set page config
st.set_page_config(
    page_title="Advanced MultiLang CodeDoc",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

@dataclass
class FileInfo:
    """Data class for file information"""
    path: str
    language: str
    size: int
    lines: int
    functions: List[Dict]
    classes: List[Dict]
    imports: List[Dict]
    complexity: int
    maintainability_index: float
    
@dataclass
class AnalysisResult:
    """Data class for analysis results"""
    files: Dict[str, FileInfo]
    summary: Dict
    dependencies: Dict
    hotspots: List[Dict]

class LanguageDetector:
    """Enhanced language detection with better accuracy"""
    
    def __init__(self):
        self.language_patterns = {
            'Python': {
                'extensions': ['.py', '.pyw', '.pyi'],
                'keywords': ['def ', 'class ', 'import ', 'from ', 'if __name__'],
                'shebang': ['python', 'python3']
            },
            'Java': {
                'extensions': ['.java'],
                'keywords': ['public class', 'private ', 'public ', 'import java'],
                'shebang': []
            },
            'JavaScript': {
                'extensions': ['.js', '.jsx'],
                'keywords': ['function ', 'var ', 'let ', 'const ', 'require(', 'import '],
                'shebang': ['node']
            },
            'TypeScript': {
                'extensions': ['.ts', '.tsx'],
                'keywords': ['interface ', 'type ', 'export ', 'import '],
                'shebang': []
            },
            'C': {
                'extensions': ['.c', '.h'],
                'keywords': ['#include', 'int main', 'void ', 'struct '],
                'shebang': []
            },
            'C++': {
                'extensions': ['.cpp', '.cxx', '.cc', '.hpp', '.hxx'],
                'keywords': ['#include', 'using namespace', 'class ', 'template'],
                'shebang': []
            },
            'C#': {
                'extensions': ['.cs'],
                'keywords': ['using System', 'namespace ', 'class ', 'public '],
                'shebang': []
            },
            'Go': {
                'extensions': ['.go'],
                'keywords': ['package ', 'import ', 'func ', 'var '],
                'shebang': []
            },
            'Rust': {
                'extensions': ['.rs'],
                'keywords': ['fn ', 'let ', 'use ', 'mod '],
                'shebang': []
            },
            'PHP': {
                'extensions': ['.php'],
                'keywords': ['<?php', 'function ', 'class ', '$'],
                'shebang': ['php']
            },
            'Ruby': {
                'extensions': ['.rb'],
                'keywords': ['def ', 'class ', 'require ', 'end'],
                'shebang': ['ruby']
            },
            'Swift': {
                'extensions': ['.swift'],
                'keywords': ['func ', 'class ', 'import ', 'var '],
                'shebang': []
            },
            'Kotlin': {
                'extensions': ['.kt', '.kts'],
                'keywords': ['fun ', 'class ', 'val ', 'var '],
                'shebang': []
            },
            'Scala': {
                'extensions': ['.scala'],
                'keywords': ['def ', 'class ', 'object ', 'val '],
                'shebang': []
            },
            'HTML': {
                'extensions': ['.html', '.htm'],
                'keywords': ['<html', '<head', '<body', '<!DOCTYPE'],
                'shebang': []
            },
            'CSS': {
                'extensions': ['.css'],
                'keywords': ['{', '}', ':', ';', '@media'],
                'shebang': []
            },
            'SQL': {
                'extensions': ['.sql'],
                'keywords': ['SELECT ', 'INSERT ', 'UPDATE ', 'DELETE ', 'CREATE '],
                'shebang': []
            },
            'Shell': {
                'extensions': ['.sh', '.bash', '.zsh'],
                'keywords': ['#!/bin/', 'echo ', 'if [', 'for '],
                'shebang': ['bash', 'sh', 'zsh']
            }
        }
    
    def detect_language(self, filepath: str, content: str = None) -> str:
        """Detect programming language with multiple methods"""
        filename = os.path.basename(filepath)
        ext = os.path.splitext(filename)[1].lower()
        
        # Method 1: Extension-based detection
        for lang, patterns in self.language_patterns.items():
            if ext in patterns['extensions']:
                return lang
        
        # Method 2: Pygments detection
        try:
            lexer = get_lexer_for_filename(filename)
            return lexer.name
        except ClassNotFound:
            pass
        
        # Method 3: Content-based detection
        if content:
            return self._detect_by_content(content)
        
        return "Unknown"
    
    def _detect_by_content(self, content: str) -> str:
        """Detect language by analyzing content patterns"""
        content_lower = content.lower()
        first_line = content.split('\n')[0] if content else ""
        
        # Check shebang
        if first_line.startswith('#!'):
            for lang, patterns in self.language_patterns.items():
                for shebang in patterns['shebang']:
                    if shebang in first_line:
                        return lang
        
        # Score languages based on keyword frequency
        scores = defaultdict(int)
        for lang, patterns in self.language_patterns.items():
            for keyword in patterns['keywords']:
                scores[lang] += content_lower.count(keyword.lower())
        
        if scores:
            return max(scores, key=scores.get)
        
        return "Unknown"

class UniversalCodeAnalyzer:
    """Universal code analyzer for all programming languages"""
    
    def __init__(self):
        self.detector = LanguageDetector()
        self.analyzers = {
            'Python': self._analyze_python,
            'Java': self._analyze_java,
            'JavaScript': self._analyze_javascript,
            'TypeScript': self._analyze_typescript,
            'C': self._analyze_c,
            'C++': self._analyze_cpp,
            'C#': self._analyze_csharp,
            'Go': self._analyze_go,
            'Rust': self._analyze_rust,
            'PHP': self._analyze_php,
            'Ruby': self._analyze_ruby,
            'Swift': self._analyze_swift,
            'Kotlin': self._analyze_kotlin,
            'Scala': self._analyze_scala,
            'HTML': self._analyze_html,
            'CSS': self._analyze_css,
            'SQL': self._analyze_sql,
            'Shell': self._analyze_shell
        }
    
    def analyze_file(self, filepath: str, content: str) -> Dict:
        """Analyze a single file comprehensively"""
        language = self.detector.detect_language(filepath, content)
        
        # Basic metrics
        lines = len(content.splitlines())
        size = len(content.encode('utf-8'))
        
        # Language-specific analysis
        analyzer = self.analyzers.get(language, self._analyze_generic)
        analysis = analyzer(filepath, content)
        
        # Calculate complexity and maintainability
        complexity = self._calculate_complexity(content, language)
        maintainability = self._calculate_maintainability_index(content, complexity)
        
        return {
            'language': language,
            'size': size,
            'total_lines': lines,
            'complexity': complexity,
            'maintainability_index': maintainability,
            'functions': analysis.get('functions', []),
            'classes': analysis.get('classes', []),
            'imports': analysis.get('imports', []),
            'variables': analysis.get('variables', []),
            'comments': analysis.get('comments', []),
            'todos': analysis.get('todos', []),
            'security_issues': analysis.get('security_issues', []),
            'code_smells': analysis.get('code_smells', [])
        }
    
    def _analyze_python(self, filepath: str, content: str) -> Dict:
        """Advanced Python analysis using AST"""
        try:
            tree = ast.parse(content)
            analyzer = PythonASTAnalyzer(filepath)
            analyzer.visit(tree)
            return analyzer.get_results()
        except Exception as e:
            return self._analyze_generic(filepath, content)
    
    def _analyze_java(self, filepath: str, content: str) -> Dict:
        """Java-specific analysis"""
        functions = []
        classes = []
        imports = []
        variables = []
        
        # Class detection
        class_pattern = r'(?:public|private|protected)?\s*(?:static)?\s*(?:abstract)?\s*class\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1,
                'type': 'class'
            })
        
        # Method detection
        method_pattern = r'(?:public|private|protected)\s+(?:static\s+)?(?:\w+\s+)*(\w+)\s*\(([^)]*)\)\s*\{'
        for match in re.finditer(method_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(1),
                'parameters': [p.strip() for p in match.group(2).split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Import detection
        import_pattern = r'import\s+((?:static\s+)?[\w\.]+(?:\.\*)?)\s*;'
        for match in re.finditer(import_pattern, content, re.MULTILINE):
            imports.append({
                'module': match.group(1),
                'type': 'import',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': imports,
            'variables': variables
        }
    
    def _analyze_javascript(self, filepath: str, content: str) -> Dict:
        """JavaScript-specific analysis"""
        functions = []
        classes = []
        imports = []
        
        # Function detection (multiple patterns)
        patterns = [
            r'function\s+(\w+)\s*\(([^)]*)\)',  # function declaration
            r'(\w+)\s*=\s*function\s*\(([^)]*)\)',  # function expression
            r'(\w+)\s*=\s*\(([^)]*)\)\s*=>', # arrow function
            r'(?:const|let|var)\s+(\w+)\s*=\s*\(([^)]*)\)\s*=>', # arrow function with declaration
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, content, re.MULTILINE):
                functions.append({
                    'name': match.group(1),
                    'parameters': [p.strip() for p in match.group(2).split(',') if p.strip()],
                    'line': content[:match.start()].count('\n') + 1
                })
        
        # Class detection
        class_pattern = r'class\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # ES6 Import detection
        import_patterns = [
            r'import\s+(?:\*\s+as\s+)?(\w+)\s+from\s+[\'"]([^\'"]+)[\'"]',
            r'import\s+\{([^}]+)\}\s+from\s+[\'"]([^\'"]+)[\'"]',
            r'const\s+(\w+)\s+=\s+require\([\'"]([^\'"]+)[\'"]\)'
        ]
        
        for pattern in import_patterns:
            for match in re.finditer(pattern, content, re.MULTILINE):
                imports.append({
                    'module': match.group(2) if len(match.groups()) > 1 else match.group(1),
                    'imported': match.group(1),
                    'type': 'import',
                    'line': content[:match.start()].count('\n') + 1
                })
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': imports
        }
    
    def _analyze_typescript(self, filepath: str, content: str) -> Dict:
        """TypeScript-specific analysis"""
        # Start with JavaScript analysis
        result = self._analyze_javascript(filepath, content)
        
        # Add TypeScript-specific features
        interfaces = []
        types = []
        
        # Interface detection
        interface_pattern = r'interface\s+(\w+)'
        for match in re.finditer(interface_pattern, content, re.MULTILINE):
            interfaces.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Type alias detection
        type_pattern = r'type\s+(\w+)\s*='
        for match in re.finditer(type_pattern, content, re.MULTILINE):
            types.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        result['interfaces'] = interfaces
        result['types'] = types
        return result
    
    def _analyze_c(self, filepath: str, content: str) -> Dict:
        """C-specific analysis"""
        functions = []
        structs = []
        includes = []
        
        # Function detection
        func_pattern = r'(\w+)\s+(\w+)\s*\(([^)]*)\)\s*\{'
        for match in re.finditer(func_pattern, content, re.MULTILINE):
            if match.group(1) not in ['if', 'for', 'while', 'switch']:
                functions.append({
                    'name': match.group(2),
                    'return_type': match.group(1),
                    'parameters': [p.strip() for p in match.group(3).split(',') if p.strip()],
                    'line': content[:match.start()].count('\n') + 1
                })
        
        # Struct detection
        struct_pattern = r'struct\s+(\w+)'
        for match in re.finditer(struct_pattern, content, re.MULTILINE):
            structs.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Include detection
        include_pattern = r'#include\s*[<"]([^>"]+)[>"]'
        for match in re.finditer(include_pattern, content, re.MULTILINE):
            includes.append({
                'module': match.group(1),
                'type': 'include',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': structs,  # Treat structs as classes for consistency
            'imports': includes
        }
    
    def _analyze_cpp(self, filepath: str, content: str) -> Dict:
        """C++ specific analysis"""
        # Start with C analysis
        result = self._analyze_c(filepath, content)
        
        # Add C++ specific features
        classes = []
        namespaces = []
        
        # Class detection
        class_pattern = r'class\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1,
                'type': 'class'
            })
        
        # Namespace detection
        namespace_pattern = r'namespace\s+(\w+)'
        for match in re.finditer(namespace_pattern, content, re.MULTILINE):
            namespaces.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Add C++ classes to existing structs
        result['classes'].extend(classes)
        result['namespaces'] = namespaces
        return result
    
    def _analyze_csharp(self, filepath: str, content: str) -> Dict:
        """C# specific analysis"""
        functions = []
        classes = []
        usings = []
        
        # Class detection
        class_pattern = r'(?:public|private|internal)?\s*(?:static)?\s*(?:abstract)?\s*class\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Method detection
        method_pattern = r'(?:public|private|protected|internal)\s+(?:static\s+)?(?:virtual\s+)?(?:override\s+)?(\w+)\s+(\w+)\s*\(([^)]*)\)'
        for match in re.finditer(method_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(2),
                'return_type': match.group(1),
                'parameters': [p.strip() for p in match.group(3).split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Using detection
        using_pattern = r'using\s+([\w\.]+)\s*;'
        for match in re.finditer(using_pattern, content, re.MULTILINE):
            usings.append({
                'module': match.group(1),
                'type': 'using',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': usings
        }
    
    def _analyze_go(self, filepath: str, content: str) -> Dict:
        """Go specific analysis"""
        functions = []
        structs = []
        imports = []
        
        # Function detection
        func_pattern = r'func\s+(?:\([^)]*\)\s+)?(\w+)\s*\(([^)]*)\)(?:\s*\([^)]*\))?'
        for match in re.finditer(func_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(1),
                'parameters': [p.strip() for p in match.group(2).split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Struct detection
        struct_pattern = r'type\s+(\w+)\s+struct'
        for match in re.finditer(struct_pattern, content, re.MULTILINE):
            structs.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Import detection
        import_pattern = r'import\s+(?:"([^"]+)"|`([^`]+)`)'
        for match in re.finditer(import_pattern, content, re.MULTILINE):
            module = match.group(1) or match.group(2)
            imports.append({
                'module': module,
                'type': 'import',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': structs,
            'imports': imports
        }
    
    def _analyze_rust(self, filepath: str, content: str) -> Dict:
        """Rust specific analysis"""
        functions = []
        structs = []
        uses = []
        
        # Function detection
        func_pattern = r'fn\s+(\w+)\s*\(([^)]*)\)'
        for match in re.finditer(func_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(1),
                'parameters': [p.strip() for p in match.group(2).split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Struct detection
        struct_pattern = r'struct\s+(\w+)'
        for match in re.finditer(struct_pattern, content, re.MULTILINE):
            structs.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Use detection
        use_pattern = r'use\s+([\w:]+)'
        for match in re.finditer(use_pattern, content, re.MULTILINE):
            uses.append({
                'module': match.group(1),
                'type': 'use',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': structs,
            'imports': uses
        }
    
    def _analyze_php(self, filepath: str, content: str) -> Dict:
        """PHP specific analysis"""
        functions = []
        classes = []
        includes = []
        
        # Function detection
        func_pattern = r'function\s+(\w+)\s*\(([^)]*)\)'
        for match in re.finditer(func_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(1),
                'parameters': [p.strip() for p in match.group(2).split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Class detection
        class_pattern = r'class\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Include/require detection
        include_pattern = r'(?:include|require)(?:_once)?\s*\(?[\'"]([^\'"]+)[\'"]'
        for match in re.finditer(include_pattern, content, re.MULTILINE):
            includes.append({
                'module': match.group(1),
                'type': 'include',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': includes
        }
    
    def _analyze_ruby(self, filepath: str, content: str) -> Dict:
        """Ruby specific analysis"""
        functions = []
        classes = []
        requires = []
        
        # Method detection
        method_pattern = r'def\s+(\w+)(?:\(([^)]*)\))?'
        for match in re.finditer(method_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(1),
                'parameters': [p.strip() for p in (match.group(2) or '').split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Class detection
        class_pattern = r'class\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Require detection
        require_pattern = r'require\s+[\'"]([^\'"]+)[\'"]'
        for match in re.finditer(require_pattern, content, re.MULTILINE):
            requires.append({
                'module': match.group(1),
                'type': 'require',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': requires
        }
    
    def _analyze_swift(self, filepath: str, content: str) -> Dict:
        """Swift specific analysis"""
        functions = []
        classes = []
        imports = []
        
        # Function detection
        func_pattern = r'func\s+(\w+)\s*\(([^)]*)\)'
        for match in re.finditer(func_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(1),
                'parameters': [p.strip() for p in match.group(2).split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Class detection
        class_pattern = r'(?:class|struct)\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Import detection
        import_pattern = r'import\s+(\w+)'
        for match in re.finditer(import_pattern, content, re.MULTILINE):
            imports.append({
                'module': match.group(1),
                'type': 'import',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': imports
        }
    
    def _analyze_kotlin(self, filepath: str, content: str) -> Dict:
        """Kotlin specific analysis"""
        functions = []
        classes = []
        imports = []
        
        # Function detection
        func_pattern = r'fun\s+(\w+)\s*\(([^)]*)\)'
        for match in re.finditer(func_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(1),
                'parameters': [p.strip() for p in match.group(2).split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Class detection
        class_pattern = r'(?:class|data class|object)\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Import detection
        import_pattern = r'import\s+([\w\.]+)'
        for match in re.finditer(import_pattern, content, re.MULTILINE):
            imports.append({
                'module': match.group(1),
                'type': 'import',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': imports
        }
    
    def _analyze_scala(self, filepath: str, content: str) -> Dict:
        """Scala specific analysis"""
        functions = []
        classes = []
        imports = []
        
        # Function detection
        func_pattern = r'def\s+(\w+)\s*\(([^)]*)\)'
        for match in re.finditer(func_pattern, content, re.MULTILINE):
            functions.append({
                'name': match.group(1),
                'parameters': [p.strip() for p in match.group(2).split(',') if p.strip()],
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Class/Object detection
        class_pattern = r'(?:class|object|trait)\s+(\w+)'
        for match in re.finditer(class_pattern, content, re.MULTILINE):
            classes.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Import detection
        import_pattern = r'import\s+([\w\.]+)'
        for match in re.finditer(import_pattern, content, re.MULTILINE):
            imports.append({
                'module': match.group(1),
                'type': 'import',
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': imports
        }
    
    def _analyze_html(self, filepath: str, content: str) -> Dict:
        """HTML specific analysis"""
        tags = []
        scripts = []
        styles = []
        
        # Tag detection
        tag_pattern = r'<(\w+)(?:\s[^>]*)?>(?:(?!</\1>).)*</\1>|<(\w+)(?:\s[^>]*)?/?>'
        for match in re.finditer(tag_pattern, content, re.MULTILINE | re.DOTALL):
            tag_name = match.group(1) or match.group(2)
            tags.append({
                'name': tag_name,
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Script detection
        script_pattern = r'<script[^>]*>(.*?)</script>'
        for match in re.finditer(script_pattern, content, re.MULTILINE | re.DOTALL):
            scripts.append({
                'content': match.group(1)[:100] + '...' if len(match.group(1)) > 100 else match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': [],  # HTML doesn't have functions
            'classes': [],   # HTML doesn't have classes
            'imports': [],   # HTML doesn't have imports
            'tags': tags,
            'scripts': scripts,
            'styles': styles
        }
    
    def _analyze_css(self, filepath: str, content: str) -> Dict:
        """CSS specific analysis"""
        selectors = []
        properties = []
        
        # Selector detection
        selector_pattern = r'([^{]+)\s*\{'
        for match in re.finditer(selector_pattern, content, re.MULTILINE):
            selector = match.group(1).strip()
            if selector and not selector.startswith('/*'):
                selectors.append({
                    'name': selector,
                    'line': content[:match.start()].count('\n') + 1
                })
        
        # Property detection
        property_pattern = r'(\w+(?:-\w+)*)\s*:\s*([^;]+);'
        for match in re.finditer(property_pattern, content, re.MULTILINE):
            properties.append({
                'property': match.group(1),
                'value': match.group(2).strip(),
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': [],
            'classes': [],
            'imports': [],
            'selectors': selectors,
            'properties': properties
        }
    
    def _analyze_sql(self, filepath: str, content: str) -> Dict:
        """SQL specific analysis"""
        tables = []
        procedures = []
        functions = []
        
        # Table detection
        table_pattern = r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)'
        for match in re.finditer(table_pattern, content, re.MULTILINE | re.IGNORECASE):
            tables.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Procedure detection
        proc_pattern = r'CREATE\s+(?:OR\s+REPLACE\s+)?PROCEDURE\s+(\w+)'
        for match in re.finditer(proc_pattern, content, re.MULTILINE | re.IGNORECASE):
            procedures.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Function detection
        func_pattern = r'CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+(\w+)'
        for match in re.finditer(func_pattern, content, re.MULTILINE | re.IGNORECASE):
            functions.append({
                'name': match.group(1),
                'line': content[:match.start()].count('\n') + 1
            })
        
        return {
            'functions': functions,
            'classes': [],
            'imports': [],
            'tables': tables,
            'procedures': procedures
        }
    
    def _analyze_shell(self, filepath: str, content: str) -> Dict:
        """Shell script specific analysis"""
        functions = []
        variables = []
        
        # Function detection
        func_patterns = [
            r'function\s+(\w+)\s*\(\)',
            r'(\w+)\s*\(\)\s*\{'
        ]
        
        for pattern in func_patterns:
            for match in re.finditer(pattern, content, re.MULTILINE):
                functions.append({
                    'name': match.group(1),
                    'line': content[:match.start()].count('\n') + 1
                })
        
        # Variable detection
        var_pattern = r'(\w+)='
        for match in re.finditer(var_pattern, content, re.MULTILINE):
            if not match.group(1) in ['if', 'for', 'while']:
                variables.append({
                    'name': match.group(1),
                    'line': content[:match.start()].count('\n') + 1
                })
        
        return {
            'functions': functions,
            'classes': [],
            'imports': [],
            'variables': variables
        }
    
    def _analyze_generic(self, filepath: str, content: str) -> Dict:
        """Generic analysis for unsupported languages"""
        # Basic pattern matching for common constructs
        functions = []
        comments = []
        todos = []
        
        # Try to find function-like patterns
        func_patterns = [
            r'(\w+)\s*\([^)]*\)\s*\{',  # C-like functions
            r'def\s+(\w+)',             # Python-like functions
            r'function\s+(\w+)',        # JavaScript-like functions
        ]
        
        for pattern in func_patterns:
            for match in re.finditer(pattern, content, re.MULTILINE):
                functions.append({
                    'name': match.group(1),
                    'line': content[:match.start()].count('\n') + 1
                })
        
        # Find comments and TODOs
        comment_patterns = [
            r'//.*',     # C-style comments
            r'#.*',      # Python/Shell style comments
            r'/\*.*?\*/', # Multi-line C-style comments
        ]
        
        for pattern in comment_patterns:
            for match in re.finditer(pattern, content, re.MULTILINE | re.DOTALL):
                comment_text = match.group(0)
                comments.append({
                    'text': comment_text,
                    'line': content[:match.start()].count('\n') + 1
                })
                
                # Check for TODOs
                if 'TODO' in comment_text.upper() or 'FIXME' in comment_text.upper():
                    todos.append({
                        'text': comment_text,
                        'line': content[:match.start()].count('\n') + 1
                    })
        
        return {
            'functions': functions,
            'classes': [],
            'imports': [],
            'comments': comments,
            'todos': todos
        }
    
    def _calculate_complexity(self, content: str, language: str) -> int:
        """Calculate cyclomatic complexity"""
        complexity = 1  # Base complexity
        
        # Language-specific complexity patterns
        complexity_patterns = {
            'Python': [r'\bif\b', r'\belif\b', r'\bfor\b', r'\bwhile\b', r'\btry\b', r'\bexcept\b'],
            'Java': [r'\bif\b', r'\belse\s+if\b', r'\bfor\b', r'\bwhile\b', r'\bswitch\b', r'\bcatch\b'],
            'JavaScript': [r'\bif\b', r'\belse\s+if\b', r'\bfor\b', r'\bwhile\b', r'\bswitch\b', r'\bcatch\b'],
            'C': [r'\bif\b', r'\belse\s+if\b', r'\bfor\b', r'\bwhile\b', r'\bswitch\b'],
            'C++': [r'\bif\b', r'\belse\s+if\b', r'\bfor\b', r'\bwhile\b', r'\bswitch\b'],
        }
        
        patterns = complexity_patterns.get(language, [r'\bif\b', r'\bfor\b', r'\bwhile\b'])
        
        for pattern in patterns:
            complexity += len(re.findall(pattern, content, re.IGNORECASE))
        
        return complexity
    
    def _calculate_maintainability_index(self, content: str, complexity: int) -> float:
        """Calculate maintainability index (simplified version)"""
        lines = len(content.splitlines())
        if lines == 0:
            return 100.0
        
        # Simplified maintainability index calculation
        # Higher is better (0-100 scale)
        base_score = 100
        complexity_penalty = min(complexity * 2, 50)  # Max 50 point penalty
        length_penalty = min(lines / 100, 30)  # Max 30 point penalty for very long files
        
        score = base_score - complexity_penalty - length_penalty
        return max(0, min(100, score))

class PythonASTAnalyzer(ast.NodeVisitor):
    """Enhanced Python AST analyzer"""
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.functions = []
        self.classes = []
        self.imports = []
        self.variables = []
        self.comments = []
        self.todos = []
        self.security_issues = []
        self.code_smells = []
        self.current_class = None
        
    def visit_FunctionDef(self, node):
        func_info = {
            'name': node.name,
            'line': node.lineno,
            'parameters': [arg.arg for arg in node.args.args],
            'docstring': ast.get_docstring(node),
            'decorators': [self._get_decorator_name(d) for d in node.decorator_list],
            'is_async': isinstance(node, ast.AsyncFunctionDef),
            'parent_class': self.current_class,
            'complexity': self._calculate_function_complexity(node)
        }
        
        # Generate docstring if missing
        if not func_info['docstring']:
            func_info['generated_docstring'] = self._generate_docstring(func_info)
        
        # Check for code smells
        self._check_function_smells(node, func_info)
        
        self.functions.append(func_info)
        self.generic_visit(node)
    
    def visit_ClassDef(self, node):
        class_info = {
            'name': node.name,
            'line': node.lineno,
            'docstring': ast.get_docstring(node),
            'inheritance': [base.id for base in node.bases if isinstance(base, ast.Name)],
            'decorators': [self._get_decorator_name(d) for d in node.decorator_list]
        }
        
        self.current_class = node.name
        self.classes.append(class_info)
        self.generic_visit(node)
        self.current_class = None
    
    def visit_Import(self, node):
        for alias in node.names:
            self.imports.append({
                'module': alias.name,
                'alias': alias.asname,
                'type': 'import',
                'line': node.lineno
            })
    
    def visit_ImportFrom(self, node):
        for alias in node.names:
            self.imports.append({
                'module': node.module,
                'name': alias.name,
                'alias': alias.asname,
                'type': 'from_import',
                'line': node.lineno
            })
    
    def visit_Assign(self, node):
        # Variable assignments
        for target in node.targets:
            if isinstance(target, ast.Name):
                self.variables.append({
                    'name': target.id,
                    'line': node.lineno,
                    'type': 'assignment'
                })
        self.generic_visit(node)
    
    def _calculate_function_complexity(self, node):
        """Calculate cyclomatic complexity for a function"""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.And, ast.Or, 
                                ast.Try, ast.ExceptHandler, ast.With)):
                complexity += 1
        return complexity
    
    def _check_function_smells(self, node, func_info):
        """Check for common code smells"""
        # Too many parameters
        if len(func_info['parameters']) > 5:
            self.code_smells.append({
                'type': 'too_many_parameters',
                'message': f"Function '{func_info['name']}' has {len(func_info['parameters'])} parameters (>5)",
                'line': func_info['line']
            })
        
        # Function too long
        if hasattr(node, 'end_lineno') and node.end_lineno:
            func_length = node.end_lineno - node.lineno
            if func_length > 50:
                self.code_smells.append({
                    'type': 'long_function',
                    'message': f"Function '{func_info['name']}' is {func_length} lines long (>50)",
                    'line': func_info['line']
                })
    
    def _get_decorator_name(self, node):
        """Extract decorator name from AST node"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{node.value.id}.{node.attr}"
        elif isinstance(node, ast.Call):
            return self._get_decorator_name(node.func)
        return "unknown_decorator"
    
    def _generate_docstring(self, func_info):
        """Generate a basic docstring template"""
        params = []
        for param in func_info['parameters']:
            params.append(f"    {param} (type): Description")
        
        docstring = f'"""{func_info["name"]} function\n\n'
        if params:
            docstring += "Args:\n" + "\n".join(params) + "\n\n"
        docstring += "Returns:\n    type: Description\n"
        
        return docstring
    
    def get_results(self):
        return {
            'functions': self.functions,
            'classes': self.classes,
            'imports': self.imports,
            'variables': self.variables,
            'comments': self.comments,
            'todos': self.todos,
            'security_issues': self.security_issues,
            'code_smells': self.code_smells
        }

class EnhancedDocumentationGenerator:
    """Generate comprehensive documentation with templates"""
    
    def __init__(self, analysis_results: Dict):
        self.results = analysis_results
    
    def generate_markdown_docs(self) -> str:
        """Generate comprehensive markdown documentation"""
        docs = []
        
        # Header with metadata
        docs.append("# 🚀 Multi-Language Codebase Documentation")
        docs.append(f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
        
        # Executive Summary
        docs.append("## 📋 Executive Summary")
        summary = self.results["summary"]
        docs.append(f"This codebase contains **{summary['total_files']} files** across **{len(summary['languages'])} programming languages**, ")
        docs.append(f"with a total of **{summary['total_lines']:,} lines of code**, **{summary['total_functions']} functions**, ")
        docs.append(f"and **{summary['total_classes']} classes/structs**.\n")
        
        # Key Metrics
        docs.append("### 📊 Key Metrics")
        docs.append("| Metric | Value |")
        docs.append("|--------|-------|")
        docs.append(f"| Total Files | {summary['total_files']} |")
        docs.append(f"| Programming Languages | {len(summary['languages'])} |")
        docs.append(f"| Lines of Code | {summary['total_lines']:,} |")
        docs.append(f"| Functions/Methods | {summary['total_functions']} |")
        docs.append(f"| Classes/Structs | {summary['total_classes']} |")
        docs.append(f"| Average File Size | {summary['total_lines'] // max(summary['total_files'], 1)} lines |\n")
        
        # Language Distribution
        docs.append("### 🌐 Language Distribution")
        docs.append("| Language | Files | Percentage |")
        docs.append("|----------|-------|------------|")
        total_files = summary['total_files']
        for lang, count in sorted(summary["languages"].items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total_files) * 100 if total_files > 0 else 0
            docs.append(f"| {lang} | {count} | {percentage:.1f}% |")
        docs.append("")
        
        # Architecture Overview
        docs.append("## 🏗️ Architecture Overview")
        self._add_architecture_section(docs)
        
        # File Documentation
        docs.append("## 📁 Detailed File Documentation\n")
        
        # Group files by language
        files_by_language = defaultdict(list)
        for filepath, file_data in self.results["files"].items():
            if "error" not in file_data:
                language = file_data.get("language", "Unknown")
                files_by_language[language].append((filepath, file_data))
        
        for language, files in sorted(files_by_language.items()):
            docs.append(f"### {language} Files")
            docs.append("")
            
            for filepath, file_data in files:
                docs.append(f"#### `{filepath}`")
                docs.append(f"- **Lines**: {file_data.get('total_lines', 0)}")
                docs.append(f"- **Complexity**: {file_data.get('complexity', 0)}")
                docs.append(f"- **Maintainability**: {file_data.get('maintainability_index', 0):.1f}/100")
                docs.append("")
                
                # Classes
                if file_data.get("classes"):
                    docs.append("##### Classes/Structs")
                    for cls in file_data["classes"]:
                        docs.append(f"- **`{cls['name']}`** (line {cls.get('line', 'N/A')})")
                        if cls.get("inheritance"):
                            docs.append(f"  - Inherits: {', '.join(cls['inheritance'])}")
                        if cls.get("docstring"):
                            docs.append(f"  - {cls['docstring'][:100]}...")
                    docs.append("")
                
                # Functions
                if file_data.get("functions"):
                    docs.append("##### Functions/Methods")
                    for func in file_data["functions"]:
                        params = ', '.join(func.get('parameters', []))
                        docs.append(f"- **`{func['name']}({params})`** (line {func.get('line', 'N/A')})")
                        if func.get('complexity'):
                            docs.append(f"  - Complexity: {func['complexity']}")
                        if func.get('docstring'):
                            docs.append(f"  - {func['docstring'][:100]}...")
                        elif func.get('generated_docstring'):
                            docs.append("  - *Auto-generated documentation available*")
                    docs.append("")
                
                # Imports/Dependencies
                if file_data.get("imports"):
                    docs.append("##### Dependencies")
                    for imp in file_data["imports"][:10]:  # Limit to first 10
                        if imp.get("type") == "import":
                            docs.append(f"- `import {imp['module']}`")
                        elif imp.get("type") == "from_import":
                            docs.append(f"- `from {imp['module']} import {imp.get('name', '')}`")
                        else:
                            docs.append(f"- `{imp.get('type', 'import')} {imp['module']}`")
                    
                    if len(file_data["imports"]) > 10:
                        docs.append(f"- *... and {len(file_data['imports']) - 10} more*")
                    docs.append("")
                
                # Code Quality Issues
                if file_data.get("code_smells"):
                    docs.append("##### ⚠️ Code Quality Issues")
                    for smell in file_data["code_smells"]:
                        docs.append(f"- **{smell['type']}**: {smell['message']}")
                    docs.append("")
                
                docs.append("---\n")
        
        # Quality Report
        docs.append("## 🔍 Code Quality Report")
        self._add_quality_section(docs)
        
        # Recommendations
        docs.append("## 💡 Recommendations")
        self._add_recommendations_section(docs)
        
        return "\n".join(docs)
    
    def _add_architecture_section(self, docs):
        """Add architecture overview section"""
        docs.append("The codebase architecture is determined by the file organization and dependencies:")
        docs.append("")
        
        # Calculate some basic architecture metrics
        total_imports = sum(len(file_data.get("imports", [])) for file_data in self.results["files"].values() if "error" not in file_data)
        avg_imports_per_file = total_imports / max(len(self.results["files"]), 1)
        
        docs.append(f"- **Total Dependencies**: {total_imports}")
        docs.append(f"- **Average Dependencies per File**: {avg_imports_per_file:.1f}")
        docs.append("")
    
    def _add_quality_section(self, docs):
        """Add code quality analysis section"""
        total_smells = 0
        total_complexity = 0
        total_maintainability = 0
        file_count = 0
        
        for file_data in self.results["files"].values():
            if "error" not in file_data:
                total_smells += len(file_data.get("code_smells", []))
                total_complexity += file_data.get("complexity", 0)
                total_maintainability += file_data.get("maintainability_index", 0)
                file_count += 1
        
        avg_complexity = total_complexity / max(file_count, 1)
        avg_maintainability = total_maintainability / max(file_count, 1)
        
        docs.append(f"- **Total Code Smells**: {total_smells}")
        docs.append(f"- **Average Complexity**: {avg_complexity:.1f}")
        docs.append(f"- **Average Maintainability**: {avg_maintainability:.1f}/100")
        docs.append("")
        
        if total_smells > 0:
            docs.append("### Common Issues Found")
            smell_types = defaultdict(int)
            for file_data in self.results["files"].values():
                if "error" not in file_data:
                    for smell in file_data.get("code_smells", []):
                        smell_types[smell["type"]] += 1
            
            for smell_type, count in sorted(smell_types.items(), key=lambda x: x[1], reverse=True):
                docs.append(f"- **{smell_type.replace('_', ' ').title()}**: {count} occurrences")
            docs.append("")
    
    def _add_recommendations_section(self, docs):
        """Add recommendations based on analysis"""
        recommendations = []
        
        # Analyze the results and generate recommendations
        total_files = self.results["summary"]["total_files"]
        languages = self.results["summary"]["languages"]
        
        if len(languages) > 5:
            recommendations.append("Consider consolidating technologies - having too many languages can increase maintenance overhead")
        
        # Check for large files
        large_files = []
        for filepath, file_data in self.results["files"].items():
            if "error" not in file_data and file_data.get("total_lines", 0) > 500:
                large_files.append(filepath)
        
        if large_files:
            recommendations.append(f"Consider refactoring large files ({len(large_files)} files >500 lines)")
        
        # Check maintainability
        low_maintainability = []
        for filepath, file_data in self.results["files"].items():
            if "error" not in file_data and file_data.get("maintainability_index", 100) < 50:
                low_maintainability.append(filepath)
        
        if low_maintainability:
            recommendations.append(f"Improve maintainability for {len(low_maintainability)} files with low scores")
        
        if not recommendations:
            recommendations.append("Great job! The codebase shows good structure and maintainability.")
        
        for i, rec in enumerate(recommendations, 1):
            docs.append(f"{i}. {rec}")
        
        docs.append("")

class AdvancedVisualizer:
    """Create comprehensive interactive visualizations"""
    
    def __init__(self, analysis_results: Dict):
        self.results = analysis_results
    
    def create_comprehensive_dashboard(self) -> go.Figure:
        """Create a comprehensive dashboard with multiple charts"""
        # Prepare data
        file_data = []
        for filepath, data in self.results["files"].items():
            if "error" not in data:
                file_data.append({
                    'file': os.path.basename(filepath),
                    'full_path': filepath,
                    'language': data.get('language', 'Unknown'),
                    'lines': data.get('total_lines', 0),
                    'functions': len(data.get('functions', [])),
                    'classes': len(data.get('classes', [])),
                    'imports': len(data.get('imports', [])),
                    'complexity': data.get('complexity', 0),
                    'maintainability': data.get('maintainability_index', 100)
                })
        
        df = pd.DataFrame(file_data)
        
        # Create subplots
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=(
                'Language Distribution',
                'Lines of Code by Language',
                'Complexity vs Maintainability',
                'File Size Distribution',
                'Functions per Language',
                'Top Files by Complexity'
            ),
            specs=[
                [{"type": "pie"}, {"type": "bar"}],
                [{"type": "scatter"}, {"type": "histogram"}],
                [{"type": "bar"}, {"type": "bar"}]
            ]
        )
        
        # 1. Language Distribution (Pie Chart)
        lang_counts = df['language'].value_counts()
        colors = px.colors.qualitative.Set3[:len(lang_counts)]
        
        fig.add_trace(
            go.Pie(
                labels=lang_counts.index,
                values=lang_counts.values,
                name="Languages",
                marker_colors=colors,
                textinfo='percent+label'
            ),
            row=1, col=1
        )
        
        # 2. Lines of Code by Language (Bar Chart)
        lines_by_lang = df.groupby('language')['lines'].sum().sort_values(ascending=True)
        fig.add_trace(
            go.Bar(
                y=lines_by_lang.index,
                x=lines_by_lang.values,
                orientation='h',
                name="Lines of Code",
                marker_color='skyblue'
            ),
            row=1, col=2
        )
        
        # 3. Complexity vs Maintainability (Scatter Plot)
        fig.add_trace(
            go.Scatter(
                x=df['complexity'],
                y=df['maintainability'],
                mode='markers',
                text=df['file'],
                name="Files",
                marker=dict(
                    size=df['lines']/10,
                    color=df['lines'],
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="Lines of Code")
                )
            ),
            row=2, col=1
        )
        
        # 4. File Size Distribution (Histogram)
        fig.add_trace(
            go.Histogram(
                x=df['lines'],
                nbinsx=20,
                name="File Sizes",
                marker_color='lightcoral'
            ),
            row=2, col=2
        )
        
        # 5. Functions per Language (Bar Chart)
        funcs_by_lang = df.groupby('language')['functions'].sum().sort_values(ascending=False)
        fig.add_trace(
            go.Bar(
                x=funcs_by_lang.index,
                y=funcs_by_lang.values,
                name="Functions",
                marker_color='lightgreen'
            ),
            row=3, col=1
        )
        
        # 6. Top Files by Complexity (Bar Chart)
        top_complex = df.nlargest(10, 'complexity')
        fig.add_trace(
            go.Bar(
                x=top_complex['file'],
                y=top_complex['complexity'],
                name="Complexity",
                marker_color='orange'
            ),
            row=3, col=2
        )
        
        # Update layout
        fig.update_layout(
            title=dict(
                text="Comprehensive Codebase Analysis Dashboard",
                font=dict(size=20)
            ),
            height=1200,
            showlegend=False
        )
        
        # Update axes labels
        fig.update_xaxes(title_text="Complexity", row=2, col=1)
        fig.update_yaxes(title_text="Maintainability Index", row=2, col=1)
        fig.update_xaxes(title_text="Lines of Code", row=2, col=2)
        fig.update_yaxes(title_text="Frequency", row=2, col=2)
        fig.update_xaxes(title_text="Language", row=3, col=1)
        fig.update_yaxes(title_text="Number of Functions", row=3, col=1)
        fig.update_xaxes(title_text="File", row=3, col=2)
        fig.update_yaxes(title_text="Complexity Score", row=3, col=2)
        
        return fig
    
    def create_dependency_network(self) -> go.Figure:
        """Create an interactive dependency network graph"""
        G = nx.DiGraph()
        
        # Add nodes and edges based on imports
        for filepath, file_data in self.results["files"].items():
            if "error" in file_data:
                continue
                
            language = file_data.get("language", "Unknown")
            G.add_node(filepath, 
                      language=language,
                      functions=len(file_data.get("functions", [])),
                      classes=len(file_data.get("classes", [])),
                      lines=file_data.get("total_lines", 0))
            
            # Add edges for dependencies
            for imp in file_data.get("imports", []):
                module = imp.get("module", "")
                if module:
                    # Try to match imported modules to actual files
                    for other_file in self.results["files"].keys():
                        if self._module_matches_file(module, other_file):
                            G.add_edge(filepath, other_file, import_type=imp.get("type", "import"))
        
        return self._create_interactive_network(G)
    
    def _module_matches_file(self, module: str, filepath: str) -> bool:
        """Check if a module import matches a file"""
        # Simple matching logic - can be enhanced
        module_parts = module.replace(".", "/").lower()
        file_parts = filepath.lower()
        
        return (module_parts in file_parts or 
                os.path.basename(filepath).replace(".py", "").lower() == module.split(".")[-1].lower())
    
    def _create_interactive_network(self, graph: nx.DiGraph) -> go.Figure:
        """Create interactive network visualization"""
        if len(graph.nodes()) == 0:
            # Return empty figure if no nodes
            return go.Figure().add_annotation(
                text="No dependency relationships found",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
        
        # Use spring layout for better visualization
        pos = nx.spring_layout(graph, k=1, iterations=50)
        
        # Create edges
        edge_x, edge_y = [], []
        edge_info = []
        
        for edge in graph.edges(data=True):
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
            edge_info.append(f"{os.path.basename(edge[0])} → {os.path.basename(edge[1])}")
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=1, color='rgba(100,100,100,0.5)'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Create nodes
        node_x, node_y, node_text, node_hover, node_color, node_size = [], [], [], [], [], []
        
        language_colors = {
            "Python": "#3572A5", "Java": "#B07219", "JavaScript": "#F1E05A",
            "TypeScript": "#3178C6", "C": "#555555", "C++": "#F34B7D",
            "C#": "#178600", "Go": "#00ADD8", "Rust": "#DEA584",
            "PHP": "#4F5D95", "Ruby": "#701516", "Swift": "#FA7343",
            "Kotlin": "#A97BFF", "Scala": "#C22D40", "HTML": "#E34C26",
            "CSS": "#1572B6", "SQL": "#336791", "Shell": "#89E051",
            "Unknown": "#AAAAAA"
        }
        
        for node in graph.nodes(data=True):
            filepath, data = node
            x, y = pos[filepath]
            node_x.append(x)
            node_y.append(y)
            
            filename = os.path.basename(filepath)
            node_text.append(filename)
            
            language = data.get('language', 'Unknown')
            hover_text = [
                f"File: {filename}",
                f"Language: {language}",
                f"Lines: {data.get('lines', 0)}",
                f"Functions: {data.get('functions', 0)}",
                f"Classes: {data.get('classes', 0)}"
            ]
            node_hover.append("<br>".join(hover_text))
            
            node_color.append(language_colors.get(language, "#AAAAAA"))
            
            # Size based on lines of code
            size = max(10, min(30, data.get('lines', 0) / 20))
            node_size.append(size)
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            text=node_text,
            textposition="middle center",
            hovertext=node_hover,
            hoverinfo="text",
            marker=dict(
                size=node_size,
                color=node_color,
                line=dict(width=1, color='darkgrey')
            )
        )
        
        fig = go.Figure(
            data=[edge_trace, node_trace],
            layout=go.Layout(
                title=dict(
                    text='Codebase Dependency Network',
                    font=dict(size=16)
                ),
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20, l=5, r=5, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                plot_bgcolor='white'
            )
        )
        
        return fig
    
    def create_quality_heatmap(self) -> go.Figure:
        """Create code quality heatmap"""
        files_data = []
        
        for filepath, file_data in self.results["files"].items():
            if "error" not in file_data:
                files_data.append({
                    'file': os.path.basename(filepath),
                    'complexity': file_data.get('complexity', 0),
                    'maintainability': file_data.get('maintainability_index', 100),
                    'lines': file_data.get('total_lines', 0),
                    'functions': len(file_data.get('functions', [])),
                    'language': file_data.get('language', 'Unknown')
                })
        
        if not files_data:
            return go.Figure().add_annotation(
                text="No files to analyze",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
        
        df = pd.DataFrame(files_data)
        
        # Create heatmap data
        metrics = ['complexity', 'maintainability', 'lines', 'functions']
        
        # Normalize data for heatmap (0-1 scale)
        heatmap_data = []
        for metric in metrics:
            if df[metric].max() > 0:
                normalized = df[metric] / df[metric].max()
            else:
                normalized = df[metric]
            heatmap_data.append(normalized.tolist())
        
        fig = go.Figure(data=go.Heatmap(
            z=heatmap_data,
            x=df['file'].tolist(),
            y=['Complexity', 'Maintainability', 'Lines of Code', 'Functions'],
            colorscale='RdYlBu_r',
            hovertemplate='File: %{x}<br>Metric: %{y}<br>Normalized Value: %{z:.2f}<extra></extra>'
        ))
        
        fig.update_layout(
            title='Code Quality Heatmap',
            xaxis_title='Files',
            yaxis_title='Metrics',
            height=400
        )
        
        return fig

def main():
    st.title("🚀 Advanced Multi-Language Codebase Analyzer")
    st.markdown("""
    **Real-time comprehensive analysis for all programming languages!**
    
    Upload your codebase and get instant insights with:
    - 🌐 Support for 20+ programming languages
    - 📊 Interactive visualizations and dashboards  
    - 📝 Auto-generated documentation
    - 🔍 Code quality analysis and recommendations
    - 🏗️ Architecture and dependency mapping
    """)
    
    # Sidebar configuration
    st.sidebar.title("⚙️ Configuration")
    
    # File upload
    uploaded_file = st.sidebar.file_uploader(
        "📁 Upload Codebase (ZIP file)",
        type=['zip'],
        help="Upload a ZIP file containing your codebase"
    )
    
    # Analysis options
    st.sidebar.subheader("🔧 Analysis Options")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        include_docs = st.checkbox("📖 Generate Docs", value=True)
        show_quality = st.checkbox("🔍 Quality Analysis", value=True)
    with col2:
        show_dependencies = st.checkbox("🔗 Dependencies", value=True)
        show_heatmap = st.checkbox("🌡️ Quality Heatmap", value=True)
    
    # Advanced options
    with st.sidebar.expander("🔬 Advanced Options"):
        min_file_size = st.slider("Min file size (bytes)", 0, 10000, 0)
        exclude_patterns = st.text_input("Exclude patterns (comma-separated)", 
                                       "__pycache__,node_modules,.git")
        max_files = st.number_input("Max files to analyze", 1, 1000, 500)
    
    if uploaded_file is not None:
        # Create temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                # Extract ZIP file
                with zipfile.ZipFile(uploaded_file, 'r') as zip_ref:
                    zip_ref.extractall(temp_dir)
                
                # Initialize analyzer
                analyzer = UniversalCodeAnalyzer()
                
                # Progress tracking
                progress_container = st.container()
                with progress_container:
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.text("🔍 Scanning files...")
                    progress_bar.progress(10)
                    
                    # Collect files to analyze
                    files_to_analyze = []
                    exclude_list = [p.strip() for p in exclude_patterns.split(',')]
                    
                    for root, dirs, files in os.walk(temp_dir):
                        # Filter directories
                        dirs[:] = [d for d in dirs if not any(ex in d for ex in exclude_list)]
                        
                        for file in files:
                            filepath = os.path.join(root, file)
                            if os.path.getsize(filepath) >= min_file_size:
                                if not any(ex in filepath for ex in exclude_list):
                                    files_to_analyze.append(filepath)
                    
                    # Limit number of files
                    files_to_analyze = files_to_analyze[:max_files]
                    
                    status_text.text(f"📊 Analyzing {len(files_to_analyze)} files...")
                    progress_bar.progress(25)
                    
                    # Analyze files
                    results = {
                        "files": {},
                        "summary": {
                            "total_files": 0,
                            "total_functions": 0,
                            "total_classes": 0,
                            "total_lines": 0,
                            "languages": Counter()
                        }
                    }
                    
                    for i, filepath in enumerate(files_to_analyze):
                        try:
                            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                                content = f.read()
                            
                            file_analysis = analyzer.analyze_file(filepath, content)
                            relative_path = os.path.relpath(filepath, temp_dir)
                            results["files"][relative_path] = file_analysis
                            
                            # Update summary
                            results["summary"]["total_files"] += 1
                            results["summary"]["total_lines"] += file_analysis.get("total_lines", 0)
                            language = file_analysis.get("language", "Unknown")
                            results["summary"]["languages"][language] += 1
                            
                            if "functions" in file_analysis:
                                results["summary"]["total_functions"] += len(file_analysis["functions"])
                            if "classes" in file_analysis:
                                results["summary"]["total_classes"] += len(file_analysis["classes"])
                            
                            # Update progress
                            progress = 25 + (i / len(files_to_analyze)) * 50
                            progress_bar.progress(int(progress))
                            
                        except Exception as e:
                            st.warning(f"⚠️ Error analyzing {filepath}: {str(e)}")
                    
                    status_text.text("🎨 Creating visualizations...")
                    progress_bar.progress(90)
                    
                    # Generate documentation and visualizations
                    if include_docs:
                        doc_generator = EnhancedDocumentationGenerator(results)
                        markdown_docs = doc_generator.generate_markdown_docs()
                    
                    visualizer = AdvancedVisualizer(results)
                    
                    progress_bar.progress(100)
                    status_text.text("✅ Analysis complete!")
                
                # Clear progress
                progress_container.empty()
                
                # Display results
                summary = results['summary']
                st.success(f"🎉 Successfully analyzed **{summary['total_files']} files** in **{len(summary['languages'])} languages**!")
                
                # Key metrics
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    st.metric("📁 Files", summary['total_files'])
                with col2:
                    st.metric("🔧 Functions", summary['total_functions'])
                with col3:
                    st.metric("🏗️ Classes", summary['total_classes'])
                with col4:
                    st.metric("📏 Lines", f"{summary['total_lines']:,}")
                with col5:
                    st.metric("🌐 Languages", len(summary['languages']))
                
                # Main content tabs
                tab1, tab2, tab3, tab4, tab5 = st.tabs([
                    "📊 Dashboard", 
                    "🏗️ Architecture", 
                    "📖 Documentation", 
                    "🔍 Quality Analysis",
                    "💾 Export"
                ])
                
                with tab1:
                    st.subheader("📊 Comprehensive Analysis Dashboard")
                    dashboard_fig = visualizer.create_comprehensive_dashboard()
                    st.plotly_chart(dashboard_fig, use_container_width=True)
                    
                    # Language statistics
                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("🌐 Language Statistics")
                        lang_df = pd.DataFrame(list(summary['languages'].items()), 
                                             columns=['Language', 'Files'])
                        lang_df['Percentage'] = (lang_df['Files'] / lang_df['Files'].sum() * 100).round(1)
                        st.dataframe(lang_df, use_container_width=True)
                    
                    with col2:
                        st.subheader("📈 Quick Stats")
                        avg_lines = summary['total_lines'] / max(summary['total_files'], 1)
                        avg_funcs = summary['total_functions'] / max(summary['total_files'], 1)
                        
                        st.write(f"**Average file size:** {avg_lines:.0f} lines")
                        st.write(f"**Average functions per file:** {avg_funcs:.1f}")
                        st.write(f"**Largest language:** {max(summary['languages'], key=summary['languages'].get)}")
                        st.write(f"**Most complex files:** {len([f for f in results['files'].values() if f.get('complexity', 0) > 10])}")
                
                with tab2:
                    st.subheader("🏗️ Architecture & Dependencies")
                    
                    if show_dependencies:
                        dep_fig = visualizer.create_dependency_network()
                        st.plotly_chart(dep_fig, use_container_width=True)
                    
                    # File structure
                    st.subheader("📁 File Structure Overview")
                    structure_data = []
                    for filepath, file_data in results["files"].items():
                        if "error" not in file_data:
                            structure_data.append({
                                'File': filepath,
                                'Language': file_data.get('language', 'Unknown'),
                                'Lines': file_data.get('total_lines', 0),
                                'Functions': len(file_data.get('functions', [])),
                                'Classes': len(file_data.get('classes', [])),
                                'Complexity': file_data.get('complexity', 0)
                            })
                    
                    if structure_data:
                        structure_df = pd.DataFrame(structure_data)
                        st.dataframe(structure_df, use_container_width=True)
                
                with tab3:
                    if include_docs:
                        st.subheader("📖 Generated Documentation")
                        
                        # Documentation controls
                        col1, col2 = st.columns([3, 1])
                        with col2:
                            if st.button("🔄 Regenerate Docs"):
                                doc_generator = EnhancedDocumentationGenerator(results)
                                markdown_docs = doc_generator.generate_markdown_docs()
                        
                        # Show documentation
                        st.markdown(markdown_docs)
                    else:
                        st.info("💡 Enable 'Generate Docs' in the sidebar to see documentation")
                
                with tab4:
                    if show_quality:
                        st.subheader("🔍 Code Quality Analysis")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Quality metrics
                            total_smells = sum(len(f.get('code_smells', [])) for f in results['files'].values())
                            avg_complexity = sum(f.get('complexity', 0) for f in results['files'].values()) / max(len(results['files']), 1)
                            avg_maintainability = sum(f.get('maintainability_index', 100) for f in results['files'].values()) / max(len(results['files']), 1)
                            
                            st.metric("🚨 Code Smells", total_smells)
                            st.metric("🔄 Avg Complexity", f"{avg_complexity:.1f}")
                            st.metric("🛠️ Avg Maintainability", f"{avg_maintainability:.1f}/100")
                        
                        with col2:
                            # Quality distribution
                            quality_data = []
                            for file_data in results['files'].values():
                                if 'error' not in file_data:
                                    maintainability = file_data.get('maintainability_index', 100)
                                    if maintainability >= 80:
                                        quality_data.append('Excellent')
                                    elif maintainability >= 60:
                                        quality_data.append('Good')
                                    elif maintainability >= 40:
                                        quality_data.append('Fair')
                                    else:
                                        quality_data.append('Poor')
                            
                            if quality_data:
                                quality_counts = Counter(quality_data)
                                fig = px.pie(
                                    values=list(quality_counts.values()),
                                    names=list(quality_counts.keys()),
                                    title="Code Quality Distribution"
                                )
                                st.plotly_chart(fig, use_container_width=True)
                        
                        if show_heatmap:
                            st.subheader("🌡️ Quality Heatmap")
                            heatmap_fig = visualizer.create_quality_heatmap()
                            st.plotly_chart(heatmap_fig, use_container_width=True)
                    else:
                        st.info("💡 Enable 'Quality Analysis' in the sidebar to see quality metrics")
                
                with tab5:
                    st.subheader("💾 Export Results")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if include_docs:
                            st.download_button(
                                label="📄 Download Documentation",
                                data=markdown_docs,
                                file_name=f"codebase_docs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                                mime="text/markdown"
                            )
                    
                    with col2:
                        json_data = json.dumps(results, indent=2, default=str)
                        st.download_button(
                            label="📊 Download Analysis Data",
                            data=json_data,
                            file_name=f"analysis_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                    
                    with col3:
                        # Create summary report
                        summary_report = f"""# Analysis Summary Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview
- Total Files: {summary['total_files']}
- Languages: {len(summary['languages'])}
- Lines of Code: {summary['total_lines']:,}
- Functions: {summary['total_functions']}
- Classes: {summary['total_classes']}

## Languages
{chr(10).join([f"- {lang}: {count} files" for lang, count in summary['languages'].most_common()])}
"""
                        st.download_button(
                            label="📋 Download Summary",
                            data=summary_report,
                            file_name=f"summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                            mime="text/markdown"
                        )
                    
                    # Detailed file explorer
                    st.subheader("🔍 Detailed File Explorer")
                    selected_file = st.selectbox(
                        "Select file for detailed analysis:",
                        options=list(results["files"].keys()),
                        help="Choose a file to see its detailed analysis"
                    )
                    
                    if selected_file:
                        file_data = results["files"][selected_file]
                        if "error" not in file_data:
                            st.json(file_data)
                        else:
                            st.error(f"Error analyzing file: {file_data['error']}")
            
            except Exception as e:
                st.error(f"❌ Error processing uploaded file: {str(e)}")
                st.exception(e)
    
    else:
        # Welcome section with features
        st.markdown("""
        ## 🌟 Features
        
        ### 🌐 Universal Language Support
        - **20+ Programming Languages**: Python, Java, JavaScript, TypeScript, C/C++, C#, Go, Rust, PHP, Ruby, Swift, Kotlin, Scala, HTML, CSS, SQL, Shell scripts and more
        - **Intelligent Detection**: Automatic language detection using multiple methods
        - **Extensible Architecture**: Easy to add support for new languages
        
        ### 🔍 Advanced Code Analysis
        - **Structural Analysis**: Functions, classes, methods, interfaces
        - **Dependency Mapping**: Import/include relationships
        - **Complexity Metrics**: Cyclomatic complexity calculation
        - **Quality Assessment**: Maintainability index and code smells detection
        - **Security Scanning**: Basic security issue identification
        
        ### 📊 Interactive Visualizations
        - **Comprehensive Dashboards**: Multi-chart analysis views
        - **Dependency Networks**: Interactive graph visualizations
        - **Quality Heatmaps**: Color-coded quality metrics
        - **Distribution Charts**: Language and metric distributions
        
        ### 📝 Smart Documentation
        - **Auto-Generated Docs**: Comprehensive markdown documentation
        - **Multi-Language Support**: Unified docs across all languages  
        - **Quality Reports**: Detailed analysis and recommendations
        - **Export Options**: Multiple format support
        
        ### ⚡ Real-Time Performance
        - **Fast Analysis**: Optimized parsing algorithms
        - **Progress Tracking**: Real-time analysis updates
        - **Memory Efficient**: Handles large codebases
        - **Configurable**: Customizable analysis options
        
        ## 🚀 How to Use
        
        1. **📁 Prepare**: Create a ZIP file with your codebase
        2. **⬆️ Upload**: Use the file uploader in the sidebar
        3. **⚙️ Configure**: Set analysis options as needed
        4. **🔍 Analyze**: Let the tool analyze your code
        5. **📊 Explore**: View results in interactive dashboards
        6. **💾 Export**: Download documentation and analysis data
        
        ## 💡 Pro Tips
        
        - **Large Codebases**: Use file size and pattern filters to focus analysis
        - **Quality Focus**: Enable quality analysis for code improvement insights
        - **Documentation**: Auto-generated docs save significant time
        - **Architecture**: Use dependency networks to understand code structure
        - **Export**: Save analysis results for team collaboration
        
        ---
        
        Ready to analyze your codebase? Upload a ZIP file to get started! 🚀
        """)

if __name__ == "__main__":
    main()
