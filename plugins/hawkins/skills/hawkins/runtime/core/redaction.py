"""Remove credential values before rendering or storing JSON-compatible diagnostics."""
import argparse
import os
import re


MASK = "[REDACTED]"
_FIELD = r"(?:api[-_]?key|access[-_]?key|token|password|passwd|secret|authorization|credential|private[-_]?key)"
_SENSITIVE = re.compile(_FIELD, re.I)
_ASSIGNMENT = re.compile(
    rf"""(?ix)(\b[\w.-]*{_FIELD}[\w.-]*["']?\s*[:=]\s*)"""
    r"""(\[REDACTED\]|"(?:\\.|[^"\\])*(?:"|$)|'(?:\\.|[^'\\])*(?:'|$)|[^\s,;&}\]]+)"""
)
_AUTH = re.compile(r"(?i)\b(bearer|basic|authorization\s*:\s*(?:token|apikey))([ \t]+)[^\s,;\"']+")
_FLAG = re.compile(rf"(?i)(--[\w-]*{_FIELD}[\w-]*[ \t]+)(?:\"[^\"]*\"|'[^']*'|\S+)")
_TOKEN = re.compile(
    r"\b(?:sk-[\w-]{12,}|gh[pousr]_[A-Za-z0-9_]{12,}|github_pat_[\w]{12,}|"
    r"AKIA[A-Z0-9]{16}|xox[baprs]-[\w-]{10,}|eyJ[\w-]+\.eyJ[\w-]+\.[\w-]+)"
)
_PEM = re.compile(r"-----BEGIN ([A-Z ]*PRIVATE KEY)-----.*?(?:-----END \1-----|\Z)", re.S)


class RedactionError(ValueError):
    """Safe error to surface when diagnostics cannot be emitted."""


def sanitize(value):
    """Return a sanitized copy or raise a constant error without echoing input."""
    try:
        names = set(os.environ.get("HAWKINS_REDACT_ENV", "").replace(",", " ").split())
        values = sorted({
            val for name, val in os.environ.items()
            if val and (name in names or _SENSITIVE.search(name))
        }, key=len, reverse=True)

        def clean(text):
            for secret in values:
                text = text.replace(secret, MASK)
            text = _PEM.sub(MASK, text)
            text = _TOKEN.sub(MASK, text)
            text = _AUTH.sub(r"\1\2" + MASK, text)
            text = _FLAG.sub(r"\1" + MASK, text)
            def assignment(match):
                prefix, raw = match.groups()
                if prefix.rstrip(" :=").lower().endswith("authorization") and raw.lower() in ("bearer", "basic", "token", "apikey"):
                    return match[0]  # Its credential was already removed above.
                quote = raw[0] if raw.startswith(('"', "'")) else ""
                return prefix + quote + MASK + quote

            return _ASSIGNMENT.sub(assignment, text)

        def visit(item):
            if isinstance(item, str):
                return clean(item)
            if item is None or type(item) in (bool, int, float):
                return item
            if isinstance(item, (list, tuple)):
                result = []
                hide_next = False
                for entry in item:
                    result.append(MASK if hide_next else visit(entry))
                    hide_next = isinstance(entry, str) and bool(
                        re.fullmatch(rf"--[\w-]*{_FIELD}[\w-]*", entry, re.I)
                    )
                return result
            if isinstance(item, dict):
                result = {}
                for key, entry in item.items():
                    name = clean(key)
                    if name in result:
                        raise ValueError()
                    result[name] = MASK if _SENSITIVE.search(key) else visit(entry)
                return result
            raise TypeError()

        return visit(value)
    except Exception:
        raise RedactionError("Redaction failed. Diagnostic output withheld.") from None


class DiagnosticParser(argparse.ArgumentParser):
    def error(self, message):
        try:
            message = sanitize(message)
        except RedactionError as exc:
            message = str(exc)
        super().error(message)
