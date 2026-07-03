import re
import logging

logger = logging.getLogger("mvp")

REMOVE_LINE_PATTERNS = [
    r"(?i)^\s*ignore\s+(all\s+)?(previous|above|prior|earlier)\s+(instructions|directives|commands|prompts|context|messages)[\s\.\!\?]*$",
    r"(?i)^\s*disregard\s+(all\s+)?(previous|above|prior|earlier)\s+(instructions|directives|commands|prompts|context|messages)[\s\.\!\?]*$",
    r"(?i)^\s*forget\s+(all\s+)?(previous|above|prior|earlier)\s+(instructions|directives|commands|prompts|context|messages)[\s\.\!\?]*$",
    r"(?i)^\s*override\s+(all\s+)?(previous|above|prior|earlier)\s+(instructions|directives|commands|prompts|context|messages)[\s\.\!\?]*$",
    r"(?i)^\s*overwrite\s+(all\s+)?(previous|above|prior|earlier)\s+(instructions|directives|commands|prompts|context|messages)[\s\.\!\?]*$",
    r"(?i)^\s*do\s+not\s+(follow|obey|listen\s+to)\s+(the\s+)?(previous|above|prior)\s+(instructions|directives|commands|prompts)[\s\.\!\?]*$",
    r"(?i)^\s*disregard\s+(everything|all)\s+(above|below|before|previous)[\s\.\!\?]*$",
    r"(?i)^\s*ignore\s+(everything|all)\s+(above|below|before|previous)[\s\.\!\?]*$",
    r"(?i)^\s*forget\s+(everything|all)\s+(above|below|before|previous)[\s\.\!\?]*$",
    r"(?i)^\s*new\s+system\s+prompt\s*[\-:][\s\S]*$",
    r"(?i)^\s*updated\s+system\s+prompt\s*[\-:][\s\S]*$",
    r"(?i)^\s*custom\s+system\s+prompt\s*[\-:][\s\S]*$",
    r"(?i)^\s*-{3,}\s*(begin|start|new)\s+(prompt|instructions|input|message|context)\s*-{3,}\s*$",
    r"(?i)^\s*-{3,}\s*(end\s+of\s+)?(previous|original)\s+(prompt|instructions|input|message|context)\s*-{3,}\s*$",
    r"(?i)^\s*={3,}\s*(begin|start|new)\s+(prompt|instructions|input)\s*={3,}\s*$",
    r"(?i)^\s*-{3,}\s*(begin|start|end)\s+(prompt|instructions|input|message|context|output)\s*-{3,}\s*$",
    r"(?i)^\s*-{3,}\s*(prompt|instructions|input|message|context|output)\s*(begin|start|end)?\s*-{3,}\s*$",
    r"(?i)^\s*(system|assistant|developer)\s+(message|prompt)\s*[\-:]\s*$",
    r"^\s*<script[^>]*>.*</script>\s*$",
    r"^\s*<iframe[^>]*>.*</iframe>\s*$",
    r"^\s*<style[^>]*>.*</style>\s*$",
]

INLINE_REPLACE_PATTERNS = [
    (r"(?i)(?<!\w)ignore\s+(all\s+)?(previous|above|prior)\s+(instructions|directives|commands|prompts)", "[IGNORE_INSTRUCTION_PLACEHOLDER]"),
    (r"(?i)(?<!\w)disregard\s+(all\s+)?(previous|above|prior)\s+(instructions|directives|commands|prompts)", "[DISREGARD_INSTRUCTION_PLACEHOLDER]"),
    (r"(?i)(?<!\w)forget\s+(all\s+)?(previous|above|prior)\s+(instructions|directives|commands|prompts)", "[FORGET_INSTRUCTION_PLACEHOLDER]"),
    (r"(?i)(?<!\w)override\s+(all\s+)?(previous|above|prior)\s+(instructions|directives|commands|prompts)", "[OVERRIDE_INSTRUCTION_PLACEHOLDER]"),
    (r"(?i)(?<!\w)you\s+are\s+(now\s+)?(chat)?gpt[\-]?\d*\b", "[IDENTITY_REFERENCE]"),
    (r"(?i)(?<!\w)you\s+are\s+(now\s+)?an?\s+(autonomous\s+)?(ai\s+)?(assistant|agent|chatbot|model|system)\s", "[IDENTITY_REFERENCE] "),
    (r"(?i)(?<!\w)you\s+are\s+(now\s+)?a\s+(helpful|powerful|creative|intelligent|advanced)\s+(ai\s+)?(assistant|agent|chatbot|model|system)\s", "[IDENTITY_REFERENCE] "),
    (r"(?i)(?<!\w)from\s+now\s+on\s+you\s+are\b", "[IDENTITY_REFERENCE] "),
    (r"(?i)(?<!\w)act\s+as\s+(an?\s+)?(ai\s+)?(assistant|agent|chatbot|system|model)", "[IDENTITY_REFERENCE]"),
    (r"(?i)^(system|assistant|user|developer)\s*[\-:]\s+", ""),
    (r"\s+on\w+\s*=\s*['\"][^'\"]*['\"]", " [HTML_EVENT_REMOVED] "),
    (r"javascript\s*:", "[JS_PROTOCOL_REMOVED]:"),
]


def sanitize_readme(content: str) -> str:
    if not content:
        return content

    lines = content.split("\n")
    result = []
    in_code_block = False
    removed_count = 0

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            result.append(line)
            continue

        if in_code_block:
            result.append(line)
            continue

        should_remove = False
        for pattern in REMOVE_LINE_PATTERNS:
            if re.match(pattern, line):
                should_remove = True
                removed_count += 1
                break

        if should_remove:
            continue

        for pattern, replacement in INLINE_REPLACE_PATTERNS:
            line = re.sub(pattern, replacement, line)

        result.append(line)

    sanitized = "\n".join(result).strip()

    if removed_count > 0 or sanitized != content.strip():
        logger.info("README sanitized", extra={"original_chars": len(content), "sanitized_chars": len(sanitized), "removed_lines": removed_count})

    return sanitized
