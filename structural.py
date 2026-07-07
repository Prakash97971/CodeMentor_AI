# from __future__ import annotations

# import re
# from collections import Counter
# from dataclasses import dataclass
# from typing import Any, Dict, List, Optional, Set, Tuple

# # pip install tree-sitter tree-sitter-languages
# try:
#     from tree_sitter_languages import get_parser
# except Exception:
#     get_parser = None


# LANG_MAP = {
#     "c++": "cpp",
#     "cpp": "cpp",
#     "c": "c",
#     "python": "python",
#     "py": "python",
#     "java": "java",
#     "javascript": "javascript",
#     "js": "javascript",
# }

# ENTRY_POINTS = ("main", "solve")

# LOOP_NODES = {
#     "for_statement",
#     "while_statement",
#     "do_statement",
#     "for_in_statement",
#     "for_range_loop",
#     "enhanced_for_loop",
#     "enhanced_for_statement",
# }

# FUNCTION_NODES = {
#     "function_definition",
#     "function_declaration",
#     "method_declaration",
#     "method_definition",
#     "constructor_declaration",
#     "arrow_function",
#     "lambda_expression",
# }

# CONDITIONAL_NODES = {
#     "if_statement",
#     "elif_clause",
#     "else_clause",
#     "switch_statement",
#     "case_statement",
#     "conditional_expression",
# }

# CALL_NODES = {
#     "call_expression",
#     "call",
#     "method_invocation",
# }

# RETURN_NODES = {"return_statement"}

# IDENTIFIER_NODES = {
#     "identifier",
#     "field_identifier",
#     "property_identifier",
#     "scoped_identifier",
#     "qualified_identifier",
#     "type_identifier",
# }

# COMMON_SYMBOL_MAP = {
#     "n": "N",
#     "m": "M",
#     "k": "K",
#     "q": "Q",
#     "t": "T",
#     "v": "V",
#     "e": "E",
#     "x": "X",
#     "y": "Y",
#     "z": "Z",
#     "node": "V",
#     "nodes": "V",
#     "vertex": "V",
#     "vertices": "V",
#     "edge": "E",
#     "edges": "E",
#     "query": "Q",
#     "queries": "Q",
#     "test": "T",
#     "tests": "T",
#     "case": "T",
#     "cases": "T",
#     "arr": "N",
#     "array": "N",
#     "nums": "N",
#     "num": "N",
#     "numbers": "N",
#     "values": "N",
#     "value": "N",
#     "size": "N",
#     "len": "N",
#     "count": "N",
#     "cnt": "N",
#     "total": "N",
#     "limit": "N",
#     "item": "N",
#     "items": "N",
#     "graph": "V",
#     "adj": "E",
#     "adjacency": "E",
# }

# STOPWORDS = {
#     "int",
#     "long",
#     "short",
#     "double",
#     "float",
#     "bool",
#     "char",
#     "string",
#     "const",
#     "static",
#     "final",
#     "public",
#     "private",
#     "protected",
#     "void",
#     "return",
#     "if",
#     "else",
#     "for",
#     "while",
#     "switch",
#     "case",
#     "break",
#     "continue",
#     "true",
#     "false",
#     "null",
#     "none",
#     "this",
#     "self",
#     "class",
#     "def",
#     "function",
#     "lambda",
#     "new",
#     "delete",
#     "using",
#     "namespace",
#     "std",
#     "import",
#     "from",
#     "as",
#     "in",
#     "of",
#     "range",
#     "len",
#     "size",
#     "length",
#     "count",
#     "idx",
#     "id",
#     "pos",
#     "cur",
#     "tmp",
#     "it",
#     "iter",
#     "iterator",
#     "i",
#     "j",
#     "x",
#     "y",
#     "z",
# }

# STL_TYPE_PATTERN = re.compile(
#     r"\b(vector|map|set|unordered_map|unordered_set|multimap|multiset|deque|list|string|array|bitset|stack|queue|priority_queue)\b"
# )

# STL_STYLE_PATTERN = re.compile(
#     r"\b(vector|map|set|unordered_map|unordered_set|multimap|multiset|deque|list|string|array|bitset|stack|queue|priority_queue)\b"
# )

# BUILTIN_CALL_COSTS = {
#     "sort": ("N log N", "Sorting"),
#     "stable_sort": ("N log N", "Sorting"),
#     "partial_sort": ("N log N", "Sorting"),
#     "nth_element": ("N", "Sorting"),
#     "binary_search": ("log N", "Binary Search"),
#     "lower_bound": ("log N", "Binary Search"),
#     "upper_bound": ("log N", "Binary Search"),
#     "equal_range": ("log N", "Binary Search"),
#     "push_heap": ("log N", "Heap"),
#     "pop_heap": ("log N", "Heap"),
#     "make_heap": ("N", "Heap"),
#     "sort_heap": ("N log N", "Heap"),
#     "accumulate": ("N", "Prefix Sum"),
#     "partial_sum": ("N", "Prefix Sum"),
#     "reverse": ("N", "Sequence"),
#     "unique": ("N", "Sequence"),
#     "rotate": ("N", "Sequence"),
#     "merge": ("N", "Sequence"),
#     "find": ("N", "Sequence"),
#     "count": ("N", "Sequence"),
#     "remove": ("N", "Sequence"),
#     "remove_if": ("N", "Sequence"),
#     "partition": ("N", "Sequence"),
#     "next_permutation": ("N", "Permutation"),
#     "prev_permutation": ("N", "Permutation"),
#     "dfs": ("N", "Graph Traversal"),
#     "bfs": ("N", "Graph Traversal"),
#     "dijkstra": ("N log N", "Graph"),
#     "kruskal": ("N log N", "Graph"),
#     "floyd_warshall": ("N^3", "Graph"),
# }

# O1_CALLS = {
#     "size",
#     "len",
#     "length",
#     "empty",
#     "begin",
#     "end",
#     "front",
#     "back",
#     "top",
#     "peek",
#     "at",
#     "get",
#     "data",
#     "next",
#     "hasnext",
# }

# DRIVER_LOOP_PATTERNS = [
#     re.compile(r"\bwhile\s*\(\s*(?:t|tc|test|tests|case|cases|q|queries|query|tt)\s*--\s*\)", re.I),
#     re.compile(r"\bfor\s*\(\s*[^;]*;\s*(?:t|tc|test|tests|case|cases|q|queries|query|tt)\s*[<!=].*;\s*.*\)", re.I),
#     re.compile(r"\brange\s*\(\s*(?:t|tc|test|tests|case|cases|q|queries|query|tt)\s*\)", re.I),
# ]


# def normalize_language(language: str) -> str:
#     return LANG_MAP.get((language or "").strip().lower(), (language or "").strip().lower())


# def _get_parser(language: str):
#     if get_parser is None:
#         return None
#     try:
#         return get_parser(normalize_language(language))
#     except Exception:
#         return None


# def _node_text(node, code_bytes: bytes) -> str:
#     try:
#         return code_bytes[node.start_byte : node.end_byte].decode("utf-8", errors="ignore")
#     except Exception:
#         return ""


# def _first_identifier_in_subtree(node, code_bytes: bytes) -> Optional[str]:
#     if node is None:
#         return None

#     if node.type in IDENTIFIER_NODES:
#         text = _node_text(node, code_bytes).strip()
#         if text:
#             return text

#     for child in getattr(node, "named_children", []):
#         found = _first_identifier_in_subtree(child, code_bytes)
#         if found:
#             return found

#     return None


# def _extract_function_name(node, code_bytes: bytes, language: str) -> Optional[str]:
#     lang = normalize_language(language)
#     text = _node_text(node, code_bytes)
#     header = text.split("{", 1)[0].split(":", 1)[0]

#     for field in ("name", "declarator", "identifier"):
#         try:
#             field_node = node.child_by_field_name(field)
#         except Exception:
#             field_node = None

#         if field_node is not None:
#             name = _first_identifier_in_subtree(field_node, code_bytes)
#             if name:
#                 return name

#     if lang == "python":
#         m = re.search(r"\bdef\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", header)
#         if m:
#             return m.group(1)

#     candidates = re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(", header)
#     if candidates:
#         name = candidates[-1]
#         if name not in {"if", "for", "while", "switch", "catch", "return", "sizeof", "new", "delete"}:
#             return name

#     return None


# def _extract_call_name(node, code_bytes: bytes) -> Optional[str]:
#     target = None
#     for field in ("function", "callee", "name"):
#         try:
#             target = node.child_by_field_name(field)
#         except Exception:
#             target = None
#         if target is not None:
#             break

#     if target is None:
#         named = getattr(node, "named_children", [])
#         if named:
#             target = named[0]

#     text = _node_text(target or node, code_bytes).strip()
#     if not text:
#         return None

#     text = text.split("(", 1)[0].strip()
#     tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text)
#     if not tokens:
#         return None

#     return tokens[-1]


# def _append_unique(items: List[str], message: str) -> None:
#     if message not in items:
#         items.append(message)


# def _add_suspicious_line(
#     suspicious_lines: List[Dict[str, Any]],
#     seen: Set[Tuple[int, str]],
#     line_no: int,
#     text: str,
#     reason: str,
# ) -> None:
#     text = text.strip()
#     key = (line_no, text)
#     if key in seen:
#         return
#     seen.add(key)
#     suspicious_lines.append({"line": line_no, "text": text, "reason": reason})


# def _file_style_warnings(lines: List[str]) -> List[str]:
#     warnings: List[str] = []
#     text = "\n".join(lines)

#     if "#include <bits/stdc++.h>" in text:
#         warnings.append("Uses bits/stdc++.h (fine for CP, but not portable).")

#     if "using namespace std;" in text:
#         warnings.append("Uses using namespace std; (common in CP, but not ideal for large codebases).")

#     if any(len(line.rstrip("\n")) > 120 for line in lines):
#         warnings.append("Some lines are quite long.")

#     return warnings


# def _symbolize_token(token: str) -> str:
#     t = (token or "").strip().lower()
#     if not t:
#         return "N"
#     if t in COMMON_SYMBOL_MAP:
#         return COMMON_SYMBOL_MAP[t]
#     if len(t) == 1 and t.isalpha():
#         return t.upper()
#     if t in {"len", "size", "length", "count", "cnt", "num", "total"}:
#         return "N"
#     return t[0].upper()


# def _identifier_tokens(text: str) -> List[str]:
#     return [tok for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text or "") if tok.lower() not in STOPWORDS]


# def _extract_numeric_constant(text: str) -> Optional[int]:
#     if re.fullmatch(r"\s*\d+\s*", text or ""):
#         try:
#             return int(text.strip())
#         except Exception:
#             return None
#     return None


# def _looks_like_constant_bound(expr: str) -> bool:
#     expr = (expr or "").strip()
#     if not expr:
#         return False
#     if _extract_numeric_constant(expr) is not None:
#         return True
#     return bool(re.fullmatch(r"(?:true|false|null|none)", expr.lower()))


# def _contains_log_step(text: str) -> bool:
#     t = (text or "").lower()
#     return any(
#         pat.search(t)
#         for pat in (
#             re.compile(r"(?:\*\=|\/\=|<<=|>>=)\s*2"),
#             re.compile(r"(?:\+\+|--)\s*$"),
#             re.compile(r"^.*?(?:\+\+|--).*?$"),
#         )
#     )


# def _loop_header_text(node_text: str) -> str:
#     text = (node_text or "").strip()
#     for sep in ("{", ":"):
#         if sep in text:
#             text = text.split(sep, 1)[0].strip()
#     return text


# def _extract_range_arg(header: str) -> Optional[str]:
#     m = re.search(r"range\s*\((.*)\)", header, re.I)
#     if not m:
#         return None
#     inner = m.group(1).strip()
#     if not inner:
#         return None
#     return inner


# def _extract_bound_expr_from_condition(header: str) -> Optional[str]:
#     h = header.strip()

#     patterns = [
#         r"<=\s*([^;,)]+)",
#         r"<\s*([^;,)]+)",
#         r">=\s*([^;,)]+)",
#         r">\s*([^;,)]+)",
#     ]
#     for pat in patterns:
#         m = re.search(pat, h)
#         if m:
#             expr = m.group(1).strip()
#             if expr:
#                 return expr

#     if "range(" in h.lower():
#         arg = _extract_range_arg(h)
#         if arg:
#             parts = [p.strip() for p in arg.split(",") if p.strip()]
#             if len(parts) == 1:
#                 return parts[0]
#             if len(parts) >= 2:
#                 return parts[1]
#     return None


# def _factor_from_expr(expr: str) -> "ComplexityExpr":
#     e = (expr or "").strip()
#     if not e:
#         return ComplexityExpr.from_factor("N")

#     low = e.lower()

#     if _looks_like_constant_bound(e):
#         return ComplexityExpr.one()

#     if re.search(r"sqrt\s*\(", low):
#         return ComplexityExpr.from_factor("sqrt N")

#     if "len(" in low or ".size(" in low or ".length" in low or ".count(" in low:
#         return ComplexityExpr.from_factor("N")

#     tokens = _identifier_tokens(e)
#     for tok in tokens:
#         if tok.lower() in {"sqrt", "log", "min", "max"}:
#             continue
#         return ComplexityExpr.from_factor(_symbolize_token(tok))

#     if re.search(r"\d", e):
#         return ComplexityExpr.from_factor("N")

#     return ComplexityExpr.from_factor("N")


# def _infer_loop_factor(header: str, full_text: str) -> "ComplexityExpr":
#     h = _loop_header_text(header)
#     ft = (full_text or "").lower()

#     if _is_driver_loop_header(h):
#         return ComplexityExpr.one()

#     if _contains_log_step(h) or _contains_log_step(ft):
#         return ComplexityExpr.from_factor("log N")

#     if "range(" in h.lower():
#         arg = _extract_range_arg(h)
#         if arg:
#             parts = [p.strip() for p in arg.split(",") if p.strip()]
#             if len(parts) == 1:
#                 return _factor_from_expr(parts[0])
#             if len(parts) >= 2:
#                 return _factor_from_expr(parts[1])
#         return ComplexityExpr.from_factor("N")

#     if re.search(r"\bin\s+range\s*\(", h, re.I):
#         arg = _extract_range_arg(h)
#         if arg:
#             parts = [p.strip() for p in arg.split(",") if p.strip()]
#             if len(parts) == 1:
#                 return _factor_from_expr(parts[0])
#             if len(parts) >= 2:
#                 return _factor_from_expr(parts[1])
#         return ComplexityExpr.from_factor("N")

#     if re.search(r"\bwhile\b", h, re.I):
#         bound_expr = _extract_bound_expr_from_condition(h)
#         if bound_expr:
#             return _factor_from_expr(bound_expr)
#         return ComplexityExpr.from_factor("N")

#     bound_expr = _extract_bound_expr_from_condition(h)
#     if bound_expr:
#         return _factor_from_expr(bound_expr)

#     if re.search(r"\bfor\b", h, re.I):
#         if re.search(r"\b(len|size|length)\s*\(", h, re.I) or ".size(" in h.lower() or ".length" in h.lower():
#             return ComplexityExpr.from_factor("N")
#         tokens = _identifier_tokens(h)
#         if tokens:
#             for tok in tokens:
#                 if tok.lower() in STOPWORDS:
#                     continue
#                 return ComplexityExpr.from_factor(_symbolize_token(tok))
#         return ComplexityExpr.from_factor("N")

#     return ComplexityExpr.from_factor("N")


# def _is_driver_loop_header(header: str) -> bool:
#     h = (header or "").lower()
#     return any(p.search(h) for p in DRIVER_LOOP_PATTERNS)


# def _builtin_call_cost(call_name: str) -> Tuple["ComplexityExpr", Optional[str]]:
#     lname = (call_name or "").lower()

#     if lname in O1_CALLS:
#         return ComplexityExpr.one(), None

#     if lname in BUILTIN_CALL_COSTS:
#         factor, hint = BUILTIN_CALL_COSTS[lname]
#         return ComplexityExpr.from_factor(factor), hint

#     if lname in {"push_back", "emplace_back", "insert", "erase", "append", "push", "pop"}:
#         return ComplexityExpr.one(), None

#     return ComplexityExpr.one(), None


# @dataclass(frozen=True)
# class ComplexityTerm:
#     factors: Tuple[Tuple[str, int], ...] = ()

#     @staticmethod
#     def one() -> "ComplexityTerm":
#         return ComplexityTerm(())

#     @staticmethod
#     def from_factor(factor: str) -> "ComplexityTerm":
#         if not factor or factor == "1":
#             return ComplexityTerm.one()
#         return ComplexityTerm(((factor, 1),))

#     @staticmethod
#     def from_counter(counter: Dict[str, int]) -> "ComplexityTerm":
#         items = tuple(sorted(((k, v) for k, v in counter.items() if v > 0), key=lambda kv: _factor_sort_key(kv[0])))
#         return ComplexityTerm(items)

#     def multiply(self, other: "ComplexityTerm") -> "ComplexityTerm":
#         counter: Counter[str] = Counter()
#         for factor, power in self.factors:
#             counter[factor] += power
#         for factor, power in other.factors:
#             counter[factor] += power
#         return ComplexityTerm.from_counter(dict(counter))

#     def degree(self) -> float:
#         deg = 0.0
#         for factor, power in self.factors:
#             if factor.startswith("log "):
#                 continue
#             if factor.startswith("sqrt "):
#                 deg += 0.5 * power
#             else:
#                 deg += 1.0 * power
#         return deg

#     def log_power(self) -> int:
#         total = 0
#         for factor, power in self.factors:
#             if factor.startswith("log "):
#                 total += power
#         return total

#     def render(self) -> str:
#         if not self.factors:
#             return "1"

#         base_parts: List[str] = []
#         log_parts: List[str] = []

#         for factor, power in sorted(self.factors, key=lambda kv: _factor_sort_key(kv[0])):
#             part = factor if power == 1 else f"{factor}^{power}"
#             if factor.startswith("log "):
#                 log_parts.append(part)
#             else:
#                 base_parts.append(part)

#         if base_parts and log_parts:
#             return "*".join(base_parts) + " " + " ".join(log_parts)
#         if base_parts:
#             return "*".join(base_parts)
#         return " ".join(log_parts)

#     def sort_key(self) -> Tuple[float, int, int, str]:
#         return (self.degree(), self.log_power(), len(self.factors), self.render())


# def _factor_sort_key(factor: str) -> Tuple[int, int, str]:
#     if factor.startswith("log "):
#         base = factor[4:].strip()
#         return (1, 100, base)

#     order = {
#         "N": 0,
#         "M": 1,
#         "K": 2,
#         "Q": 3,
#         "T": 4,
#         "V": 5,
#         "E": 6,
#         "X": 7,
#         "Y": 8,
#         "Z": 9,
#     }
#     return (0, order.get(factor, 100), factor)


# @dataclass(frozen=True)
# class ComplexityExpr:
#     terms: frozenset[ComplexityTerm] = frozenset()
#     recursive: bool = False

#     def __post_init__(self):
#         if not self.recursive and not self.terms:
#             object.__setattr__(self, "terms", frozenset({ComplexityTerm.one()}))

#     @staticmethod
#     def one() -> "ComplexityExpr":
#         return ComplexityExpr(frozenset({ComplexityTerm.one()}), False)

#     @staticmethod
#     def recursive_expr() -> "ComplexityExpr":
#         return ComplexityExpr(frozenset(), True)

#     @staticmethod
#     def from_factor(factor: str) -> "ComplexityExpr":
#         return ComplexityExpr(frozenset({ComplexityTerm.from_factor(factor)}), False)

#     def simplified_terms(self) -> List[ComplexityTerm]:
#         if self.recursive:
#             return []

#         terms = list(self.terms) if self.terms else [ComplexityTerm.one()]
#         if not terms:
#             return [ComplexityTerm.one()]

#         max_degree = max(t.degree() for t in terms)
#         terms = [t for t in terms if t.degree() == max_degree]

#         max_log = max(t.log_power() for t in terms)
#         terms = [t for t in terms if t.log_power() == max_log]

#         unique: Dict[str, ComplexityTerm] = {}
#         for t in terms:
#             unique[t.render()] = t

#         return sorted(unique.values(), key=lambda t: t.render())

#     def dominant_key(self) -> Tuple[float, int, int, str]:
#         if self.recursive:
#             return (float("inf"), float("inf"), float("inf"), "Recursive")
#         terms = self.simplified_terms()
#         if not terms:
#             return (0.0, 0, 0, "1")
#         return max((t.sort_key() for t in terms), default=(0.0, 0, 0, "1"))

#     def add(self, other: "ComplexityExpr") -> "ComplexityExpr":
#         if self.recursive or other.recursive:
#             return ComplexityExpr.recursive_expr()

#         merged = set(self.terms) | set(other.terms)
#         return ComplexityExpr(frozenset(merged), False).simplify()

#     def multiply(self, other: "ComplexityExpr") -> "ComplexityExpr":
#         if self.recursive or other.recursive:
#             return ComplexityExpr.recursive_expr()

#         left = self.simplified_terms()
#         right = other.simplified_terms()
#         new_terms: Set[ComplexityTerm] = set()

#         for a in left:
#             for b in right:
#                 new_terms.add(a.multiply(b))

#         return ComplexityExpr(frozenset(new_terms), False).simplify()

#     def max_of(self, other: "ComplexityExpr") -> "ComplexityExpr":
#         if self.recursive or other.recursive:
#             return ComplexityExpr.recursive_expr()

#         a = self.dominant_key()
#         b = other.dominant_key()

#         if a > b:
#             return self
#         if b > a:
#             return other

#         # Stable tie-breaker.
#         return self if self.render() <= other.render() else other

#     def simplify(self) -> "ComplexityExpr":
#         if self.recursive:
#             return ComplexityExpr.recursive_expr()

#         terms = self.simplified_terms()
#         if not terms:
#             return ComplexityExpr.one()

#         return ComplexityExpr(frozenset(terms), False)

#     def render(self) -> str:
#         if self.recursive:
#             return "Recursive"

#         terms = self.simplified_terms()
#         if not terms:
#             return "O(1)"

#         rendered = [t.render() for t in terms]
#         if len(rendered) == 1:
#             return f"O({rendered[0]})"
#         return f"O({' + '.join(rendered)})"

#     __str__ = render


# def _empty_metrics() -> Dict[str, Any]:
#     return {
#         "total_nodes": 0,
#         "node_types": [],
#         "loop_count": 0,
#         "max_loop_depth": 0,
#         "conditional_count": 0,
#         "function_count": 0,
#         "call_count": 0,
#         "return_count": 0,
#         "sort_usage": 0,
#         "stl_usage": 0,
#         "recursion_hint": False,
#         "pass_by_value_hint": False,
#         "sort_inside_loop_hint": False,
#         "erase_inside_loop_hint": False,
#         "push_back_inside_loop_hint": False,
#         "driver_loop_hint": False,
#         "performance_warnings": [],
#         "memory_warnings": [],
#         "algorithm_hints": [],
#         "suspicious_lines": [],
#     }


# class StructuralAnalyzer:
#     """
#     True AST visitor for CodeMentor AI.

#     It:
#     - walks the AST,
#     - computes loop hierarchy,
#     - detects reachable recursion,
#     - builds symbolic complexity expressions,
#     - ignores unused helpers when possible.
#     """

#     def __init__(self, code: str, language: str):
#         self.code = code or ""
#         self.code_bytes = self.code.encode("utf-8", errors="ignore")
#         self.language = normalize_language(language)
#         self.lines = self.code.splitlines()

#         self.total_nodes = 0
#         self.node_types: List[str] = []

#         self.loop_count = 0
#         self.max_loop_depth = 0
#         self.conditional_count = 0
#         self.function_count = 0
#         self.call_count = 0
#         self.return_count = 0
#         self.sort_usage = 0
#         self.stl_usage = 0

#         self.recursion_hint = False
#         self.pass_by_value_hint = False
#         self.sort_inside_loop_hint = False
#         self.erase_inside_loop_hint = False
#         self.push_back_inside_loop_hint = False
#         self.driver_loop_hint = False

#         self.performance_warnings: List[str] = []
#         self.memory_warnings: List[str] = []
#         self.style_warnings: List[str] = []
#         self.algorithm_hints: List[str] = []
#         self.suspicious_lines: List[Dict[str, Any]] = []

#         self.reachable_functions: Set[str] = set()
#         self.recursive_functions: Set[str] = set()

#         self.function_nodes: Dict[str, Any] = {}
#         self.function_calls: Dict[str, Set[str]] = {}
#         self.function_cost_memo: Dict[str, ComplexityExpr] = {}
#         self.function_complexities: Dict[str, str] = {}

#         self._suspicious_seen: Set[Tuple[int, str]] = set()

#     def _collect_function_nodes(self, node) -> None:
#         if node.type in FUNCTION_NODES:
#             name = _extract_function_name(node, self.code_bytes, self.language)
#             if name and name not in self.function_nodes:
#                 self.function_nodes[name] = node

#         for child in getattr(node, "children", []):
#             self._collect_function_nodes(child)

#     def _collect_calls_in_subtree(self, node, skip_nested_functions: bool = True) -> Set[str]:
#         calls: Set[str] = set()

#         def walk(cur) -> None:
#             if skip_nested_functions and cur.type in FUNCTION_NODES and cur is not node:
#                 return

#             if cur.type in CALL_NODES:
#                 name = _extract_call_name(cur, self.code_bytes)
#                 if name:
#                     calls.add(name)

#             for child in getattr(cur, "children", []):
#                 walk(child)

#         walk(node)
#         return calls

#     def _children_for_block(self, node) -> List[Any]:
#         if node is None:
#             return []
#         named = list(getattr(node, "named_children", []))
#         if named:
#             return named
#         return list(getattr(node, "children", []))

#     def _field_child(self, node, field_names: List[str]) -> Optional[Any]:
#         for field in field_names:
#             try:
#                 child = node.child_by_field_name(field)
#             except Exception:
#                 child = None
#             if child is not None:
#                 return child
#         return None

#     def _function_body_nodes(self, func_node) -> List[Any]:
#         body = self._field_child(
#             func_node,
#             ["body", "statement", "block", "suite", "compound_statement"],
#         )
#         if body is None:
#             named = list(getattr(func_node, "named_children", []))
#             if not named:
#                 return []
#             if len(named) == 1:
#                 return named
#             return [named[-1]]

#         if body.type in {"block", "compound_statement", "suite", "statement_block", "body"}:
#             return self._children_for_block(body)

#         return [body]

#     def _special_condition_nodes(self, node) -> List[Any]:
#         cond = self._field_child(node, ["condition", "predicate", "test", "expression", "value"])
#         if cond is None:
#             return []
#         return [cond]

#     def _special_branch_nodes(self, node) -> List[Any]:
#         branches: List[Any] = []
#         for field in ("consequence", "alternative", "then", "else", "body"):
#             try:
#                 child = node.child_by_field_name(field)
#             except Exception:
#                 child = None
#             if child is not None and child not in branches:
#                 branches.append(child)

#         if not branches:
#             # Fallback: use named children that are not conditions.
#             named = self._children_for_block(node)
#             cond_nodes = set(self._special_condition_nodes(node))
#             for child in named:
#                 if child not in cond_nodes:
#                     branches.append(child)

#         return branches

#     def _is_driver_loop(self, node, current_function: Optional[str]) -> bool:
#         if current_function != "main":
#             return False
#         header = _loop_header_text(_node_text(node, self.code_bytes))
#         return _is_driver_loop_header(header)

#     def _infer_pass_by_value(self, node) -> bool:
#         if normalize_language(self.language) not in {"cpp", "c"}:
#             return False

#         text = _node_text(node, self.code_bytes)
#         if not text:
#             return False

#         signature = text.split("{", 1)[0].split(":", 1)[0]
#         if "(" not in signature or ")" not in signature:
#             return False

#         params = signature[signature.find("(") + 1 : signature.rfind(")")]
#         if not params.strip():
#             return False

#         large_types = re.compile(
#             r"(?:const\s+)?(?:std::)?(?:vector|map|set|unordered_map|unordered_set|multimap|multiset|deque|list|string|array|bitset)\s*(?:<[^>]+>)?\s+[A-Za-z_][A-Za-z0-9_]*"
#         )

#         for raw in params.split(","):
#             p = raw.strip()
#             if not p:
#                 continue
#             if large_types.search(p):
#                 if "&" not in p and "*" not in p and "&&" not in p:
#                     return True
#         return False

#     def _record_stl_usage_and_style(self) -> None:
#         text = "\n".join(self.lines)

#         if "#include <bits/stdc++.h>" in text:
#             _append_unique(self.style_warnings, "Uses bits/stdc++.h (fine for CP, but not portable).")

#         if "using namespace std;" in text:
#             _append_unique(self.style_warnings, "Uses using namespace std; (common in CP, but not ideal for large codebases).")

#         if any(len(line.rstrip("\n")) > 120 for line in self.lines):
#             _append_unique(self.style_warnings, "Some lines are quite long.")

#         self.stl_usage = len(STL_STYLE_PATTERN.findall(text))

#     def _mark_recursive_cycle(self, name: str, stack: List[str]) -> None:
#         if name in stack:
#             idx = stack.index(name)
#             for f in stack[idx:]:
#                 self.recursive_functions.add(f)
#             self.recursive_functions.add(name)
#         else:
#             self.recursive_functions.add(name)

#     def _analyze_sequence(self, nodes: List[Any], current_function: Optional[str], stack: List[str], loop_depth: int) -> ComplexityExpr:
#         expr = ComplexityExpr.one()
#         for node in nodes:
#             expr = expr.add(self._visit_node(node, current_function, stack, loop_depth))
#         return expr

#     def _function_cost(self, name: str, stack: List[str]) -> ComplexityExpr:
#         if name in self.function_cost_memo:
#             return self.function_cost_memo[name]

#         if name in stack:
#             self._mark_recursive_cycle(name, stack)
#             return ComplexityExpr.recursive_expr()

#         node = self.function_nodes.get(name)
#         if node is None:
#             return ComplexityExpr.one()

#         stack.append(name)
#         self.reachable_functions.add(name)

#         self.function_count += 1

#         body_nodes = self._function_body_nodes(node)
#         cost = self._analyze_sequence(body_nodes, current_function=name, stack=stack, loop_depth=0)

#         if self._infer_pass_by_value(node):
#             self.pass_by_value_hint = True
#             _append_unique(self.performance_warnings, "Possible pass-by-value of a large container.")
#             _append_unique(self.memory_warnings, "Large container may be copied by value.")
#             _add_suspicious_line(
#                 self.suspicious_lines,
#                 self._suspicious_seen,
#                 node.start_point[0] + 1,
#                 _node_text(node, self.code_bytes).split("{", 1)[0].strip(),
#                 "pass_by_value",
#             )

#         self.function_cost_memo[name] = cost
#         self.function_complexities[name] = cost.render()
#         stack.pop()

#         return cost

#     def _call_cost(self, call_name: Optional[str], current_function: Optional[str], stack: List[str]) -> Tuple[ComplexityExpr, Optional[str]]:
#         if not call_name:
#             return ComplexityExpr.one(), None

#         lname = call_name.lower()

#         if current_function is not None and call_name == current_function:
#             self.recursion_hint = True
#             self._mark_recursive_cycle(call_name, stack)
#             _append_unique(self.performance_warnings, "Recursion detected.")
#             _append_unique(self.algorithm_hints, "Recursion")
#             return ComplexityExpr.recursive_expr(), "Recursion"

#         if call_name in self.function_nodes:
#             return self._function_cost(call_name, stack), None

#         cost, hint = _builtin_call_cost(lname)
#         if hint:
#             _append_unique(self.algorithm_hints, hint)
#         return cost, hint

#     def _visit_node(self, node, current_function: Optional[str], stack: List[str], loop_depth: int) -> ComplexityExpr:
#         self.total_nodes += 1
#         self.node_types.append(node.type)

#         node_text = _node_text(node, self.code_bytes)
#         node_type = node.type

#         if node_type in RETURN_NODES:
#             self.return_count += 1

#         # Loop nodes
#         if node_type in LOOP_NODES:
#             if self._is_driver_loop(node, current_function):
#                 self.driver_loop_hint = True
#                 _append_unique(self.algorithm_hints, "Test-case driver loop")
#                 # Do not count wrapper loops as part of algorithmic complexity.
#                 body_nodes = self._children_for_block(self._field_child(node, ["body", "statement", "block", "suite"])) or self._children_for_block(node)
#                 return self._analyze_sequence(body_nodes, current_function, stack, loop_depth)

#             self.loop_count += 1
#             new_loop_depth = loop_depth + 1
#             self.max_loop_depth = max(self.max_loop_depth, new_loop_depth)

#             _add_suspicious_line(
#                 self.suspicious_lines,
#                 self._suspicious_seen,
#                 node.start_point[0] + 1,
#                 _loop_header_text(node_text),
#                 "loop",
#             )

#             body = self._field_child(node, ["body", "statement", "block", "suite", "compound_statement"])
#             body_nodes = self._children_for_block(body) if body is not None else self._children_for_block(node)

#             factor = _infer_loop_factor(node_text, node_text)
#             body_cost = self._analyze_sequence(body_nodes, current_function, stack, new_loop_depth)

#             # If this is a pure wrapper loop, ignore its multiplier entirely.
#             if factor.render() == "1":
#                 return body_cost

#             return factor.multiply(body_cost)

#         # Conditional nodes
#         if node_type in CONDITIONAL_NODES:
#             self.conditional_count += 1

#             condition_cost = self._analyze_sequence(self._special_condition_nodes(node), current_function, stack, loop_depth)

#             branch_nodes = self._special_branch_nodes(node)
#             if branch_nodes:
#                 branch_cost = self._visit_node(branch_nodes[0], current_function, stack, loop_depth)
#                 for branch in branch_nodes[1:]:
#                     branch_cost = branch_cost.max_of(self._visit_node(branch, current_function, stack, loop_depth))
#                 return condition_cost.add(branch_cost)

#             return condition_cost

#         # Call nodes
#         if node_type in CALL_NODES:
#             self.call_count += 1
#             call_name = _extract_call_name(node, self.code_bytes)

#             if call_name:
#                 if call_name.lower() in BUILTIN_CALL_COSTS:
#                     _, hint = _builtin_call_cost(call_name.lower())
#                     if hint:
#                         _append_unique(self.algorithm_hints, hint)
#                 elif call_name in self.function_nodes:
#                     _append_unique(self.algorithm_hints, "Function call")

#             cost, hint = self._call_cost(call_name, current_function, stack)

#             if call_name and call_name.lower() == "sort" and loop_depth > 0:
#                 self.sort_inside_loop_hint = True
#                 _append_unique(self.performance_warnings, "sort() inside a loop can be expensive.")
#                 _add_suspicious_line(
#                     self.suspicious_lines,
#                     self._suspicious_seen,
#                     node.start_point[0] + 1,
#                     node_text.strip(),
#                     "sort() inside loop",
#                 )

#             if call_name and call_name.lower() == "erase" and loop_depth > 0:
#                 self.erase_inside_loop_hint = True
#                 _append_unique(self.performance_warnings, "erase() inside a loop can be costly.")
#                 _add_suspicious_line(
#                     self.suspicious_lines,
#                     self._suspicious_seen,
#                     node.start_point[0] + 1,
#                     node_text.strip(),
#                     "erase() inside loop",
#                 )

#             if call_name and call_name.lower() in {"push_back", "emplace_back", "insert", "push", "append", "add"} and loop_depth > 0:
#                 self.push_back_inside_loop_hint = True
#                 _append_unique(self.memory_warnings, "push_back/emplace_back inside a loop may grow containers quickly.")
#                 _add_suspicious_line(
#                     self.suspicious_lines,
#                     self._suspicious_seen,
#                     node.start_point[0] + 1,
#                     node_text.strip(),
#                     "push_back() inside loop",
#                 )

#             return cost

#         # Default: recurse over children and sum sequentially.
#         children = self._children_for_block(node)
#         if not children:
#             # Count container usage in a lightweight way for reachable code.
#             if STL_TYPE_PATTERN.search(node_text):
#                 self.stl_usage += 1
#             return ComplexityExpr.one()

#         if STL_TYPE_PATTERN.search(node_text):
#             self.stl_usage += 1

#         expr = ComplexityExpr.one()
#         for child in children:
#             if child.type in FUNCTION_NODES:
#                 continue
#             expr = expr.add(self._visit_node(child, current_function, stack, loop_depth))
#         return expr

#     def _choose_roots(self, module_call_names: Set[str]) -> List[str]:
#         if "main" in self.function_nodes:
#             return ["main"]
#         if "solve" in self.function_nodes:
#             return ["solve"]

#         called_by_others: Set[str] = set(module_call_names)
#         for fname, calls in self.function_calls.items():
#             called_by_others.update(calls)

#         roots = [name for name in self.function_nodes if name not in called_by_others]
#         if roots:
#             return roots

#         return list(self.function_nodes.keys())

#     def analyze(self) -> Dict[str, Any]:
#         parser = _get_parser(self.language)
#         if parser is None:
#             return self._regex_fallback()

#         try:
#             tree = parser.parse(self.code_bytes)
#             root = tree.root_node
#         except Exception:
#             return self._regex_fallback()

#         # Collect function nodes first.
#         self._collect_function_nodes(root)

#         # Collect calls for each function once. This keeps root selection general and avoids unused helpers.
#         for fname, fnode in self.function_nodes.items():
#             self.function_calls[fname] = self._collect_calls_in_subtree(fnode, skip_nested_functions=True)

#         # Collect module-level calls for root selection.
#         module_children = [child for child in self._children_for_block(root) if child.type not in FUNCTION_NODES]
#         module_call_names: Set[str] = set()
#         for child in module_children:
#             module_call_names.update(self._collect_calls_in_subtree(child, skip_nested_functions=True))

#         roots = self._choose_roots(module_call_names)

#         # Main AST-driven analysis on the reachable solution path.
#         final_expr = ComplexityExpr.one()

#         if roots:
#             for root_name in roots:
#                 final_expr = final_expr.add(self._function_cost(root_name, stack=[]))
#         else:
#             # No functions available; analyze the module block directly.
#             final_expr = self._analyze_sequence(module_children, current_function=None, stack=[], loop_depth=0)

#         # Aggregate style warnings / stl usage.
#         self._record_stl_usage_and_style()

#         # Small, useful hints.
#         if self.loop_count > 1 and self.max_loop_depth <= 1:
#             _append_unique(self.algorithm_hints, "Sequential loops")
#         if self.max_loop_depth >= 2:
#             _append_unique(self.algorithm_hints, "Nested loops")
#             _append_unique(self.performance_warnings, "Nested loops detected.")
#         if self.sort_usage > 0 and "Sorting" not in self.algorithm_hints:
#             _append_unique(self.algorithm_hints, "Sorting")
#         if self.loop_count > 0 and self.max_loop_depth <= 1 and self.sort_usage == 0:
#             _append_unique(self.algorithm_hints, "Iteration")
#         if self.recursive_functions:
#             _append_unique(self.algorithm_hints, "Recursion")
#         if self.stl_usage > 0:
#             _append_unique(self.algorithm_hints, "STL usage")

#         # Store recursive hints if any reachable recursion was encountered.
#         if self.recursive_functions:
#             self.recursion_hint = True

#         complexity_expression = final_expr.render()

#         if final_expr.recursive:
#             estimated_complexity = "Recursive"
#             high_complexity_hint = True
#         else:
#             estimated_complexity = complexity_expression
#             dominant = final_expr.dominant_key()
#             high_complexity_hint = (
#                 self.max_loop_depth >= 2
#                 or self.sort_inside_loop_hint
#                 or dominant[0] >= 2.0
#             )

#         # Fill function complexity strings for visited reachable functions only.
#         for name, expr in self.function_cost_memo.items():
#             self.function_complexities[name] = expr.render()

#         return {
#             "parser_used": "tree_sitter",
#             "language": self.language,
#             "total_lines": len(self.lines),
#             "total_nodes": self.total_nodes,
#             "unique_node_types": len(set(self.node_types)),
#             "node_types": list(dict.fromkeys(self.node_types))[:80],
#             "loop_count": self.loop_count,
#             "max_loop_depth": self.max_loop_depth,
#             "nested_loop_hint": self.max_loop_depth >= 2,
#             "conditional_count": self.conditional_count,
#             "function_count": self.function_count,
#             "call_count": self.call_count,
#             "return_count": self.return_count,
#             "sort_usage": self.sort_usage,
#             "stl_usage": self.stl_usage,
#             "recursion_hint": self.recursion_hint,
#             "recursive_functions": sorted(self.recursive_functions),
#             "pass_by_value_hint": self.pass_by_value_hint,
#             "sort_inside_loop_hint": self.sort_inside_loop_hint,
#             "erase_inside_loop_hint": self.erase_inside_loop_hint,
#             "push_back_inside_loop_hint": self.push_back_inside_loop_hint,
#             "driver_loop_hint": self.driver_loop_hint,
#             "complexity_expression": complexity_expression,
#             "estimated_complexity": estimated_complexity,
#             "high_complexity_hint": high_complexity_hint,
#             "algorithm_hints": self.algorithm_hints,
#             "performance_warnings": self.performance_warnings,
#             "memory_warnings": self.memory_warnings,
#             "style_warnings": self.style_warnings,
#             "suspicious_lines": self.suspicious_lines[:20],
#             "max_line_length": max((len(line) for line in self.lines), default=0),
#             "reachable_functions": sorted(self.reachable_functions),
#             "function_complexities": self.function_complexities,
#         }

#     def _regex_fallback(self) -> Dict[str, Any]:
#         lines = self.lines
#         loop_pattern = re.compile(r"\b(for|while)\b")
#         func_pattern = re.compile(r"\b[a-zA-Z_][a-zA-Z0-9_]*\s*\([^;]*\)\s*\{?")
#         sort_pattern = re.compile(r"\bsort\s*\(")

#         loop_count = 0
#         function_count = 0
#         conditional_count = 0
#         call_count = 0
#         return_count = 0
#         sort_usage = 0
#         suspicious_lines: List[Dict[str, Any]] = []
#         seen: Set[Tuple[int, str]] = set()

#         for idx, line in enumerate(lines, start=1):
#             stripped = line.strip()
#             if not stripped:
#                 continue

#             reasons = []

#             if loop_pattern.search(stripped):
#                 loop_count += 1
#                 reasons.append("loop")

#             if sort_pattern.search(stripped):
#                 sort_usage += 1
#                 reasons.append("sort()")

#             if re.search(r"\bif\s*\(", stripped):
#                 conditional_count += 1

#             if re.search(r"\breturn\b", stripped):
#                 return_count += 1

#             if reasons:
#                 _add_suspicious_line(suspicious_lines, seen, idx, stripped, ", ".join(reasons))

#         function_count = len(func_pattern.findall(self.code))

#         estimated_complexity = "O(1)"
#         if sort_usage > 0 and loop_count > 0:
#             estimated_complexity = "O(N log N)"
#         elif loop_count > 1:
#             estimated_complexity = "O(N)"
#         elif loop_count == 1:
#             estimated_complexity = "O(N)"

#         style_warnings = _file_style_warnings(lines)

#         return {
#             "parser_used": "regex_fallback",
#             "language": self.language,
#             "total_lines": len(lines),
#             "total_nodes": 0,
#             "unique_node_types": 0,
#             "node_types": [],
#             "loop_count": loop_count,
#             "max_loop_depth": 1 if loop_count else 0,
#             "nested_loop_hint": False,
#             "conditional_count": conditional_count,
#             "function_count": function_count,
#             "call_count": call_count,
#             "return_count": return_count,
#             "sort_usage": sort_usage,
#             "stl_usage": len(STL_STYLE_PATTERN.findall(self.code)),
#             "recursion_hint": False,
#             "recursive_functions": [],
#             "pass_by_value_hint": False,
#             "sort_inside_loop_hint": False,
#             "erase_inside_loop_hint": False,
#             "push_back_inside_loop_hint": False,
#             "driver_loop_hint": False,
#             "complexity_expression": estimated_complexity,
#             "estimated_complexity": estimated_complexity,
#             "high_complexity_hint": estimated_complexity in {"O(N^2)", "O(N log N)", "O(N^2 log N)"},
#             "algorithm_hints": ["Iteration"] if loop_count else ["Straight line"],
#             "performance_warnings": [],
#             "memory_warnings": [],
#             "style_warnings": style_warnings,
#             "suspicious_lines": suspicious_lines[:20],
#             "max_line_length": max((len(line) for line in lines), default=0),
#             "reachable_functions": [],
#             "function_complexities": {},
#         }


# def extract_structural_features(code: str, language: str) -> Dict[str, Any]:
#     """
#     Final structural feature extractor for CodeMentor AI.

#     It analyzes the reachable solution path with a true AST visitor:
#     - loop hierarchy
#     - recursion
#     - symbolic complexity expressions
#     - helper-function reachability
#     """
#     analyzer = StructuralAnalyzer(code or "", language or "")
#     return analyzer.analyze()


# if __name__ == "__main__":
#     sample = r"""
# #include <bits/stdc++.h>
# using namespace std;

# int solve(vector<int>& a) {
#     sort(a.begin(), a.end());
#     int sum = 0;
#     for (int i = 0; i < (int)a.size(); i++) {
#         sum += a[i];
#     }
#     return sum;
# }
# """
#     print(extract_structural_features(sample, "C++"))

from __future__ import annotations

import ast
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    from tree_sitter_languages import get_parser as _ts_get_parser  # type: ignore
except Exception:  # pragma: no cover
    _ts_get_parser = None


LANG_ALIASES = {
    "py": "python",
    "python": "python",
    "java": "java",
    "js": "javascript",
    "javascript": "javascript",
    "c": "c",
    "c++": "cpp",
    "cpp": "cpp",
    "cxx": "cpp",
}

TS_LANG_MAP = {
    "python": "python",
    "java": "java",
    "javascript": "javascript",
    "cpp": "cpp",
    "c": "c",
}

PY_LOOP_TYPES = (ast.For, ast.AsyncFor, ast.While)
PY_BRANCH_TYPES = (ast.If,)
PY_FUNCTION_TYPES = (ast.FunctionDef, ast.AsyncFunctionDef)

TS_LOOP_TYPES = {
    "for_statement",
    "while_statement",
    "do_statement",
    "enhanced_for_statement",
    "for_in_statement",
    "for_range_loop",
}
TS_BRANCH_TYPES = {
    "if_statement",
    "switch_statement",
    "conditional_expression",
    "ternary_expression",
}
TS_FUNCTION_TYPES = {
    "function_definition",
    "function_declaration",
    "method_definition",
    "function_item",
    "function",
    "arrow_function",
    "lambda_expression",
}

TS_CALL_HINTS = {"call", "invocation"}
TS_IDENTIFIER_TYPES = {
    "identifier",
    "field_identifier",
    "scoped_identifier",
    "qualified_identifier",
}
TS_MEMBER_ACCESS_HINTS = {
    "member_expression",
    "field_expression",
    "qualified_identifier",
    "scoped_identifier",
}


def normalize_language(language: str | None) -> str:
    raw = (language or "").strip().lower()
    if not raw:
        return "unknown"
    for key, value in LANG_ALIASES.items():
        if key in raw:
            return value
    return raw


def compact_symbol(expr: str | None) -> str:
    s = (expr or "").strip()
    if not s:
        return "?"
    s = s.replace(" ", "")
    s = s.strip("(){}[];")
    if not s:
        return "?"
    if re.fullmatch(r"\d+", s):
        return "1"
    return s


def product_terms(terms: List[str]) -> str:
    counts: Counter[str] = Counter()
    order: List[str] = []
    for term in terms:
        t = compact_symbol(term)
        if t in {"", "1"}:
            continue
        if t == "?":
            return "?"
        if t not in counts:
            order.append(t)
        counts[t] += 1

    if not order:
        return "1"

    parts = []
    for term in order:
        c = counts[term]
        parts.append(term if c == 1 else f"{term}^{c}")
    return "*".join(parts)


def sum_terms(terms: List[str]) -> str:
    cleaned = [compact_symbol(t) for t in terms if compact_symbol(t) not in {"", "1"}]
    if not cleaned:
        return "1"
    if "?" in cleaned:
        return "?"
    return " + ".join(cleaned)


def default_result(language: str) -> Dict[str, Any]:
    return {
        "language": normalize_language(language),
        "parser_used": "none",
        "function_count": 0,
        "loop_count": 0,
        "max_loop_depth": 0,
        "nested_loop_hint": False,
        "branch_count": 0,
        "max_branch_depth": 0,
        "call_count": 0,
        "member_access_count": 0,
        "identifier_count": 0,
        "max_ast_depth": 0,
        "recursion_hint": False,
        "recursive_functions": [],
        "loop_hierarchy": [],
        "suspicious_lines": [],
        "symbolic_complexity": {"overall": "O(1)", "by_function": {}},
    }


class PythonStructureAnalyzer:
    def __init__(self, code: str):
        self.code = code
        self.tree = ast.parse(code)

        self.function_count = 0
        self.loop_count = 0
        self.max_loop_depth = 0
        self.branch_count = 0
        self.max_branch_depth = 0
        self.call_count = 0
        self.member_access_count = 0
        self.identifier_count = 0
        self.max_ast_depth = 0

        self.recursive_functions: Set[str] = set()
        self.suspicious_lines: Set[int] = set()
        self.loop_hierarchy: List[Dict[str, Any]] = []

        self.function_complexities: Dict[str, str] = {}
        self.top_level_terms: List[str] = []

    def analyze(self) -> Dict[str, Any]:
        self.top_level_terms = self._walk_block(
            getattr(self.tree, "body", []),
            loop_prefix=(),
            func_name="__global__",
            branch_depth=0,
            depth=0,
        )

        overall = self._format_complexity(self.top_level_terms)
        if overall == "O(1)" and self.function_complexities:
            overall = self._dominant_function_overall()

        return {
            "language": "python",
            "parser_used": "python_ast",
            "function_count": self.function_count,
            "loop_count": self.loop_count,
            "max_loop_depth": self.max_loop_depth,
            "nested_loop_hint": self.max_loop_depth > 1,
            "branch_count": self.branch_count,
            "max_branch_depth": self.max_branch_depth,
            "call_count": self.call_count,
            "member_access_count": self.member_access_count,
            "identifier_count": self.identifier_count,
            "max_ast_depth": self.max_ast_depth,
            "recursion_hint": bool(self.recursive_functions),
            "recursive_functions": sorted(self.recursive_functions),
            "loop_hierarchy": self.loop_hierarchy,
            "suspicious_lines": sorted(self.suspicious_lines),
            "symbolic_complexity": {
                "overall": overall,
                "by_function": self.function_complexities,
            },
        }

    def _dominant_function_overall(self) -> str:
        best_name = None
        best_expr = "O(1)"
        best_score = (-1, -1)

        for name, expr in self.function_complexities.items():
            inner = expr[2:-1] if expr.startswith("O(") and expr.endswith(")") else expr
            factors = inner.count("*") + inner.count("+") + 1
            score = (factors, len(inner))
            if score > best_score:
                best_score = score
                best_name = name
                best_expr = expr

        return best_expr if best_name else "O(1)"

    def _format_complexity(self, terms: List[str]) -> str:
        expr = sum_terms(terms)
        return f"O({expr})"

    def _segment(self, node: ast.AST) -> str:
        seg = ast.get_source_segment(self.code, node)
        if seg:
            return seg
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return f"{self._segment(node.value)}.{node.attr}"
        if isinstance(node, ast.Call):
            return self._segment(node.func)
        return ""

    def _callee_name(self, node: ast.AST) -> Optional[str]:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        if isinstance(node, ast.Call):
            return self._callee_name(node.func)
        return None

    def _for_bound(self, iter_node: ast.AST) -> str:
        if isinstance(iter_node, ast.Call):
            callee = self._callee_name(iter_node.func)
            if callee == "range":
                if len(iter_node.args) >= 2:
                    return compact_symbol(self._segment(iter_node.args[1]))
                if len(iter_node.args) == 1:
                    return compact_symbol(self._segment(iter_node.args[0]))
        seg = compact_symbol(self._segment(iter_node))
        return seg if seg != "?" else "?"

    def _while_bound(self) -> str:
        return "?"

    def _walk_block(
        self,
        stmts: List[ast.stmt],
        loop_prefix: Tuple[str, ...],
        func_name: str,
        branch_depth: int,
        depth: int,
    ) -> List[str]:
        terms: List[str] = []
        for stmt in stmts:
            terms.extend(self._walk(stmt, loop_prefix, func_name, branch_depth, depth + 1))
        return terms

    def _walk(
        self,
        node: ast.AST,
        loop_prefix: Tuple[str, ...],
        func_name: str,
        branch_depth: int,
        depth: int,
    ) -> List[str]:
        self.max_ast_depth = max(self.max_ast_depth, depth)

        if isinstance(node, PY_FUNCTION_TYPES):
            self.function_count += 1
            name = node.name
            body_terms = self._walk_block(node.body, (), name, branch_depth + 1, depth + 1)
            self.function_complexities[name] = self._format_complexity(body_terms)
            return []

        if isinstance(node, ast.For):
            self.loop_count += 1
            loop_depth = len(loop_prefix) + 1
            self.max_loop_depth = max(self.max_loop_depth, loop_depth)
            bound = self._for_bound(node.iter)
            self.loop_hierarchy.append(
                {
                    "kind": "for",
                    "line": getattr(node, "lineno", None),
                    "depth": loop_depth,
                    "bound": bound,
                    "function": func_name,
                }
            )
            if loop_depth > 1 and getattr(node, "lineno", None):
                self.suspicious_lines.add(int(node.lineno))

            new_prefix = loop_prefix + (bound,)
            body_terms = self._walk_block(node.body, new_prefix, func_name, branch_depth, depth + 1)
            orelse_terms = self._walk_block(node.orelse, loop_prefix, func_name, branch_depth, depth + 1)

            if body_terms:
                return body_terms + orelse_terms
            return [product_terms(list(new_prefix))] + orelse_terms

        if isinstance(node, ast.AsyncFor):
            self.loop_count += 1
            loop_depth = len(loop_prefix) + 1
            self.max_loop_depth = max(self.max_loop_depth, loop_depth)
            bound = self._segment(node.iter) or "?"
            self.loop_hierarchy.append(
                {
                    "kind": "async_for",
                    "line": getattr(node, "lineno", None),
                    "depth": loop_depth,
                    "bound": compact_symbol(bound),
                    "function": func_name,
                }
            )
            if loop_depth > 1 and getattr(node, "lineno", None):
                self.suspicious_lines.add(int(node.lineno))

            new_prefix = loop_prefix + (bound,)
            body_terms = self._walk_block(node.body, new_prefix, func_name, branch_depth, depth + 1)
            orelse_terms = self._walk_block(node.orelse, loop_prefix, func_name, branch_depth, depth + 1)
            if body_terms:
                return body_terms + orelse_terms
            return [product_terms(list(new_prefix))] + orelse_terms

        if isinstance(node, ast.While):
            self.loop_count += 1
            loop_depth = len(loop_prefix) + 1
            self.max_loop_depth = max(self.max_loop_depth, loop_depth)
            bound = self._while_bound()
            self.loop_hierarchy.append(
                {
                    "kind": "while",
                    "line": getattr(node, "lineno", None),
                    "depth": loop_depth,
                    "bound": bound,
                    "function": func_name,
                }
            )
            if loop_depth > 1 and getattr(node, "lineno", None):
                self.suspicious_lines.add(int(node.lineno))

            new_prefix = loop_prefix + (bound,)
            body_terms = self._walk_block(node.body, new_prefix, func_name, branch_depth, depth + 1)
            orelse_terms = self._walk_block(node.orelse, loop_prefix, func_name, branch_depth, depth + 1)
            if body_terms:
                return body_terms + orelse_terms
            return [product_terms(list(new_prefix))] + orelse_terms

        if isinstance(node, ast.If):
            self.branch_count += 1
            branch_depth = branch_depth + 1
            self.max_branch_depth = max(self.max_branch_depth, branch_depth)
            body_terms = self._walk_block(node.body, loop_prefix, func_name, branch_depth, depth + 1)
            orelse_terms = self._walk_block(node.orelse, loop_prefix, func_name, branch_depth, depth + 1)
            return body_terms + orelse_terms

        if isinstance(node, ast.Call):
            self.call_count += 1
            callee = self._callee_name(node.func)
            if func_name != "__global__" and callee == func_name:
                self.recursive_functions.add(func_name)
                if getattr(node, "lineno", None):
                    self.suspicious_lines.add(int(node.lineno))

        if isinstance(node, ast.Attribute):
            self.member_access_count += 1

        if isinstance(node, ast.Name):
            self.identifier_count += 1

        terms: List[str] = []
        for child in ast.iter_child_nodes(node):
            terms.extend(self._walk(child, loop_prefix, func_name, branch_depth, depth + 1))
        return terms


class TreeSitterStructureAnalyzer:
    def __init__(self, code: str, language: str, parser: Any):
        self.code = code
        self.language = language
        self.parser = parser
        self.code_bytes = code.encode("utf-8", errors="ignore")
        self.root = parser.parse(self.code_bytes).root_node

        self.function_count = 0
        self.loop_count = 0
        self.max_loop_depth = 0
        self.branch_count = 0
        self.max_branch_depth = 0
        self.call_count = 0
        self.member_access_count = 0
        self.identifier_count = 0
        self.max_ast_depth = 0

        self.recursive_functions: Set[str] = set()
        self.suspicious_lines: Set[int] = set()
        self.loop_hierarchy: List[Dict[str, Any]] = []

        self.function_complexities: Dict[str, str] = {}
        self.top_level_terms: List[str] = []

    def analyze(self) -> Dict[str, Any]:
        self.top_level_terms = self._walk(self.root, (), "__global__", 0, 0)

        overall = self._format_complexity(self.top_level_terms)
        if overall == "O(1)" and self.function_complexities:
            overall = self._dominant_function_overall()

        return {
            "language": self.language,
            "parser_used": "tree_sitter",
            "function_count": self.function_count,
            "loop_count": self.loop_count,
            "max_loop_depth": self.max_loop_depth,
            "nested_loop_hint": self.max_loop_depth > 1,
            "branch_count": self.branch_count,
            "max_branch_depth": self.max_branch_depth,
            "call_count": self.call_count,
            "member_access_count": self.member_access_count,
            "identifier_count": self.identifier_count,
            "max_ast_depth": self.max_ast_depth,
            "recursion_hint": bool(self.recursive_functions),
            "recursive_functions": sorted(self.recursive_functions),
            "loop_hierarchy": self.loop_hierarchy,
            "suspicious_lines": sorted(self.suspicious_lines),
            "symbolic_complexity": {
                "overall": overall,
                "by_function": self.function_complexities,
            },
        }

    def _node_text(self, node: Any) -> str:
        return self.code_bytes[node.start_byte:node.end_byte].decode("utf-8", errors="ignore")

    def _format_complexity(self, terms: List[str]) -> str:
        expr = sum_terms(terms)
        return f"O({expr})"

    def _dominant_function_overall(self) -> str:
        best_expr = "O(1)"
        best_score = (-1, -1)

        for expr in self.function_complexities.values():
            inner = expr[2:-1] if expr.startswith("O(") and expr.endswith(")") else expr
            score = (inner.count("*") + inner.count("+") + 1, len(inner))
            if score > best_score:
                best_score = score
                best_expr = expr
        return best_expr

    def _extract_name_from_node(self, node: Any) -> Optional[str]:
        for field in ("name", "declarator", "identifier", "function"):
            try:
                child = node.child_by_field_name(field)
            except Exception:
                child = None
            if child is not None:
                ids = re.findall(r"[A-Za-z_]\w*", self._node_text(child))
                if ids:
                    return ids[-1]

        text = self._node_text(node)
        head = text.split("{", 1)[0].split(":", 1)[0]
        if "(" in head:
            before = head.split("(", 1)[0]
            ids = re.findall(r"[A-Za-z_]\w*", before)
            if ids:
                return ids[-1]
        ids = re.findall(r"[A-Za-z_]\w*", head)
        return ids[-1] if ids else None

    def _extract_call_name(self, text: str) -> Optional[str]:
        ids = re.findall(r"([A-Za-z_]\w*)\s*(?=\()", text)
        return ids[-1] if ids else None

    def _normalize_symbol(self, expr: str | None) -> str:
        return compact_symbol(expr)

    def _extract_loop_bound(self, node: Any) -> str:
        text = self._node_text(node).replace("\n", " ")

        if "range(" in text:
            inside = text.split("range(", 1)[1].split(")", 1)[0]
            parts = [p.strip() for p in inside.split(",") if p.strip()]
            if len(parts) >= 2:
                return self._normalize_symbol(parts[1])
            if parts:
                return self._normalize_symbol(parts[0])

        if ":" in text and "for" in text:
            after = text.split(":", 1)[1]
            after = after.split(")", 1)[0].split("{", 1)[0].split(";", 1)[0].strip()
            if after:
                return self._normalize_symbol(after)

        m = re.search(r";\s*([^;]+)\s*;", text)
        if m:
            cond = m.group(1)
            m2 = re.search(r"(?:<=|<|>=|>)\s*([A-Za-z_][\w\.\-\>:]*(?:\([^)]*\))?)", cond)
            if m2:
                return self._normalize_symbol(m2.group(1))

        m = re.search(r"(?:<=|<|>=|>)\s*([^)\];]+)", text)
        if m:
            return self._normalize_symbol(m.group(1))

        return "?"

    def _is_function(self, node_type: str) -> bool:
        return node_type in TS_FUNCTION_TYPES or "function" in node_type or "method" in node_type

    def _is_loop(self, node_type: str) -> bool:
        return node_type in TS_LOOP_TYPES or "for" in node_type or "while" in node_type or "do_statement" in node_type

    def _is_branch(self, node_type: str) -> bool:
        return node_type in TS_BRANCH_TYPES or node_type.startswith("if") or node_type.startswith("switch")

    def _is_call(self, node_type: str) -> bool:
        return any(h in node_type for h in TS_CALL_HINTS)

    def _is_identifier(self, node_type: str) -> bool:
        return node_type in TS_IDENTIFIER_TYPES

    def _is_member_access(self, node_type: str) -> bool:
        return any(h in node_type for h in TS_MEMBER_ACCESS_HINTS)

    def _walk(
        self,
        node: Any,
        loop_prefix: Tuple[str, ...],
        func_name: str,
        branch_depth: int,
        depth: int,
    ) -> List[str]:
        self.max_ast_depth = max(self.max_ast_depth, depth)
        node_type = node.type

        if self._is_function(node_type):
            self.function_count += 1
            name = self._extract_name_from_node(node) or f"function_{node.start_point[0] + 1}"
            body_terms: List[str] = []
            for child in getattr(node, "named_children", []):
                body_terms.extend(self._walk(child, (), name, branch_depth + 1, depth + 1))
            self.function_complexities[name] = self._format_complexity(body_terms)
            return []

        if self._is_loop(node_type):
            self.loop_count += 1
            loop_depth = len(loop_prefix) + 1
            self.max_loop_depth = max(self.max_loop_depth, loop_depth)
            bound = self._extract_loop_bound(node)

            self.loop_hierarchy.append(
                {
                    "kind": node_type,
                    "line": node.start_point[0] + 1,
                    "depth": loop_depth,
                    "bound": bound,
                    "function": func_name,
                }
            )
            if loop_depth > 1:
                self.suspicious_lines.add(node.start_point[0] + 1)

            new_prefix = loop_prefix + (bound,)
            child_terms: List[str] = []
            for child in getattr(node, "named_children", []):
                child_terms.extend(self._walk(child, new_prefix, func_name, branch_depth, depth + 1))

            if child_terms:
                return child_terms
            return [product_terms(list(new_prefix))]

        if self._is_branch(node_type):
            self.branch_count += 1
            branch_depth = branch_depth + 1
            self.max_branch_depth = max(self.max_branch_depth, branch_depth)

        if self._is_call(node_type):
            self.call_count += 1
            callee = self._extract_call_name(self._node_text(node))
            if func_name != "__global__" and callee == func_name:
                self.recursive_functions.add(func_name)
                self.suspicious_lines.add(node.start_point[0] + 1)

        if self._is_identifier(node_type):
            self.identifier_count += 1

        if self._is_member_access(node_type):
            self.member_access_count += 1

        terms: List[str] = []
        for child in getattr(node, "named_children", []):
            terms.extend(self._walk(child, loop_prefix, func_name, branch_depth, depth + 1))
        return terms


class RegexFallbackAnalyzer:
    def __init__(self, code: str, language: str):
        self.code = code
        self.language = language
        self.lines = code.splitlines()

    def analyze(self) -> Dict[str, Any]:
        function_names: List[str] = []
        current_func = None
        current_body: List[str] = []

        loop_count = 0
        branch_count = 0
        call_count = 0
        identifier_count = 0
        member_access_count = 0
        recursion_hint = False
        recursive_functions: Set[str] = set()
        loop_hierarchy: List[Dict[str, Any]] = []
        suspicious_lines: Set[int] = set()

        fn_pat = re.compile(
            r"^\s*(?:[\w:<>\[\],*&]+\s+)*([A-Za-z_]\w*)\s*\([^;]*\)\s*(?:const\s*)?(?:\{|$)"
        )
        py_fn_pat = re.compile(r"^\s*def\s+([A-Za-z_]\w*)\s*\(")
        loop_pat = re.compile(r"\b(for|while)\b")
        call_pat = re.compile(r"([A-Za-z_]\w*)\s*\(")

        brace_depth = 0
        max_loop_depth = 0

        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()
            if not stripped or stripped.startswith("//") or stripped.startswith("#"):
                continue

            # Function detection.
            fn = None
            if self.language == "python":
                m = py_fn_pat.match(line)
                if m:
                    fn = m.group(1)
            else:
                m = fn_pat.match(line)
                if m:
                    fn = m.group(1)

            if fn:
                function_names.append(fn)
                if current_func is not None and current_body:
                    body = "\n".join(current_body)
                    if re.search(rf"\b{re.escape(current_func)}\s*\(", body):
                        recursion_hint = True
                        recursive_functions.add(current_func)
                current_func = fn
                current_body = []
                continue

            if current_func is not None:
                current_body.append(line)

            if loop_pat.search(line):
                loop_count += 1
                depth = brace_depth + 1
                max_loop_depth = max(max_loop_depth, depth)
                bound = "?"
                if "range(" in line:
                    inside = line.split("range(", 1)[1].split(")", 1)[0]
                    parts = [p.strip() for p in inside.split(",") if p.strip()]
                    if parts:
                        bound = compact_symbol(parts[-1])
                loop_hierarchy.append(
                    {
                        "kind": "loop",
                        "line": i,
                        "depth": depth,
                        "bound": bound,
                        "function": current_func or "__global__",
                    }
                )
                if depth > 1:
                    suspicious_lines.add(i)

            branch_count += int(bool(re.search(r"\bif\b|\bswitch\b|\belse if\b", line)))
            call_count += len(call_pat.findall(line))
            identifier_count += len(re.findall(r"\b[A-Za-z_]\w*\b", line))
            member_access_count += line.count(".") + line.count("->") + line.count("::")

            brace_depth += line.count("{") - line.count("}")
            if brace_depth < 0:
                brace_depth = 0

        if current_func is not None and current_body:
            body = "\n".join(current_body)
            if re.search(rf"\b{re.escape(current_func)}\s*\(", body):
                recursion_hint = True
                recursive_functions.add(current_func)

        return {
            "language": self.language,
            "parser_used": "regex_fallback",
            "function_count": len(function_names),
            "loop_count": loop_count,
            "max_loop_depth": max_loop_depth,
            "nested_loop_hint": max_loop_depth > 1,
            "branch_count": branch_count,
            "max_branch_depth": 0,
            "call_count": call_count,
            "member_access_count": member_access_count,
            "identifier_count": identifier_count,
            "max_ast_depth": 0,
            "recursion_hint": recursion_hint,
            "recursive_functions": sorted(recursive_functions),
            "loop_hierarchy": loop_hierarchy,
            "suspicious_lines": sorted(suspicious_lines),
            "symbolic_complexity": {
                "overall": "O(?)",
                "by_function": {},
            },
        }


def extract_structural_features(code: str, language: str = "unknown") -> Dict[str, Any]:
    code = code or ""
    if not code.strip():
        return default_result(language)

    norm_lang = normalize_language(language)

    if norm_lang == "python":
        try:
            return PythonStructureAnalyzer(code).analyze()
        except SyntaxError:
            return RegexFallbackAnalyzer(code, norm_lang).analyze()
        except Exception:
            return RegexFallbackAnalyzer(code, norm_lang).analyze()

    if _ts_get_parser is not None and norm_lang in TS_LANG_MAP:
        try:
            parser = _ts_get_parser(TS_LANG_MAP[norm_lang])
            return TreeSitterStructureAnalyzer(code, norm_lang, parser).analyze()
        except Exception:
            return RegexFallbackAnalyzer(code, norm_lang).analyze()

    return RegexFallbackAnalyzer(code, norm_lang).analyze()


if __name__ == "__main__":
    sample = """
    int solve(vector<int>& a) {
        int n = a.size(), ans = 0;
        for (int i = 0; i < n; i++) {
            for (int j = i; j < n; j++) {
                ans += a[j];
            }
        }
        return ans;
    }
    """
    print(extract_structural_features(sample, "cpp"))