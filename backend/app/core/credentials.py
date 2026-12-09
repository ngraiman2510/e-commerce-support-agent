import re

_CREDENTIAL = re.compile(
    r"""
    (?<![\w-])(?:sk-[\w-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|
        github_pat_[A-Za-z0-9_]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16})(?![\w-])
    | (?i:\bBearer[ \t]+)[A-Za-z0-9_.~+/=-]{8,}
    | (?i:\b(?:[A-Za-z0-9]+_)*(?:password|api[ _-]?key|access[ _-]?token|client[ _-]?secret)
        ["']?[ \t]*[:=][ \t]*)
        (?:"[^"\r\n]+"|'[^'\r\n]+'|\x60[^\x60\r\n]+\x60|
            [A-Za-z0-9][^\s"'\x60,;<>{}\[\]]*)
    """,
    re.VERBOSE,
)


class SensitiveCredentialError(ValueError):
    def __init__(self) -> None:
        super().__init__(
            "Remove passwords, API keys, or access tokens and try again."
        )


def require_no_credentials(*texts: str) -> None:
    if any(_CREDENTIAL.search(text) for text in texts):
        raise SensitiveCredentialError()


def redact_credentials(text: str) -> str:
    return _CREDENTIAL.sub("[redacted]", text)
