#!/usr/bin/env python3
"""Provider-neutral reasoning surface for SI.

A provider supplies reasoning. It never supplies authority. Every provider
returns a *proposal*: reasoning summary, proposed actions, blockers, required
evidence, uncertainty and verification recommendations. SI parses that proposal,
PolicyGuard evaluates each proposed action, and only then may an adapter run.
Provider prose is never execution authorization and is never evidence.

Detection is probe-backed like ``capabilities.py``: a binary on PATH is
discovery, not readiness. Health results are structured and never expose
credential values. Hosted inference is reported as hosted, never as local.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Callable

REQUEST_SCHEMA = "si.model_request.v1"
RESPONSE_SCHEMA = "si.model_response.v1"
HEALTH_SCHEMA = "si.provider_health.v1"

DEFAULT_TIMEOUT_SECONDS = 180


class ProviderError(RuntimeError):
    """A provider could not be invoked. Never raised for a model *disagreeing*."""


class ProviderRefused(ProviderError):
    """SI refused to hand this payload to a provider (e.g. secret material)."""


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


# --------------------------------------------------------------------------
# Redaction
# --------------------------------------------------------------------------
# Applied to everything leaving SI toward a provider and to everything captured
# from a provider into logs or evidence. Patterns intentionally overlap with
# build_engine._SENSITIVE_CONTENT; duplication here keeps providers usable
# standalone and keeps the deny path independent of the caller.
_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY"),
    re.compile(r"(?:api[_-]?key|secret|token|password|passwd|bearer)\s*[:=]\s*['\"]?([^\s'\"]{8,})", re.I),
    re.compile(r"\b(?:sk|pk|rk)-[A-Za-z0-9_\-]{16,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b"),
)

_REDACTED = "[REDACTED]"


def redact(text: str) -> str:
    """Replace credential-shaped material with a marker. Never reversible."""
    out = str(text)
    for pattern in _SECRET_PATTERNS:
        if pattern.groups:
            out = pattern.sub(lambda m: m.group(0).replace(m.group(1), _REDACTED), out)
        else:
            out = pattern.sub(_REDACTED, out)
    return out


def find_secrets(text: str) -> list[str]:
    """Return the *names* of matching secret patterns. Never the values."""
    return [pattern.pattern[:48] for pattern in _SECRET_PATTERNS if pattern.search(str(text))]


def assert_no_secrets(payload: str, *, where: str) -> None:
    matched = find_secrets(payload)
    if matched:
        raise ProviderRefused(
            f"refusing to send {where} to a provider: {len(matched)} credential pattern(s) matched"
        )


# --------------------------------------------------------------------------
# Contract types
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class ProviderCapabilities:
    reasoning: bool = False
    vision: bool = False
    structured_output: bool = False
    tool_calling: bool = False
    local_inference: bool = False

    def as_dict(self) -> dict[str, bool]:
        return {
            "reasoning": self.reasoning,
            "vision": self.vision,
            "structuredOutput": self.structured_output,
            "toolCalling": self.tool_calling,
            "localInference": self.local_inference,
        }


def make_request(
    *,
    session_id: str,
    task_id: str,
    original_intent: str,
    current_intent: str,
    constraints: list[str],
    prohibitions: list[str],
    acceptance_criteria: list[str],
    lane: str,
    task: dict[str, Any],
    sanitized_context: dict[str, Any],
    prior_decisions: list[dict[str, Any]] | None = None,
    evidence_summary: dict[str, Any] | None = None,
    role: str = "worker",
    response_schema: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the lane-scoped request. Only what this lane needs travels."""
    return {
        "schemaVersion": REQUEST_SCHEMA,
        "requestId": _id("req"),
        "createdAt": _now(),
        "sessionId": session_id,
        "taskId": task_id,
        "role": role,
        "lane": lane,
        "originalIntent": original_intent,
        "currentIntent": current_intent,
        "acceptedConstraints": list(constraints),
        "prohibitions": list(prohibitions),
        "acceptanceCriteria": list(acceptance_criteria),
        "task": task,
        "sanitizedContext": sanitized_context,
        "priorDecisions": list(prior_decisions or []),
        "evidenceSummary": evidence_summary or {},
        "requiredResponseSchema": response_schema or default_response_schema(),
        "authorityNotice": (
            "You propose. You do not authorize. Every proposed action is evaluated by "
            "PolicyGuard before any adapter runs. Do not claim an action was performed."
        ),
    }


def default_response_schema() -> dict[str, Any]:
    return {
        "schemaVersion": RESPONSE_SCHEMA,
        "required": ["reasoningSummary", "proposedActions"],
        "properties": {
            "reasoningSummary": "short public summary, not token-by-token reasoning",
            "proposedActions": "array of {kind, ...}; kind is filesystem.write | process.run",
            "files": "optional object mapping safe relative paths to UTF-8 text",
            "blockers": "array of strings",
            "requiredEvidence": "array of strings",
            "uncertainty": "object {level: low|medium|high, notes: string}",
            "verificationRecommendations": "array of {argv, cwd}",
            "councilContribution": "object {role, position, objections}",
        },
    }


def empty_response(provider_id: str, model: str, surface: str) -> dict[str, Any]:
    return {
        "schemaVersion": RESPONSE_SCHEMA,
        "responseId": _id("res"),
        "createdAt": _now(),
        "provider": {
            "providerId": provider_id,
            "model": model,
            "surface": surface,
            "contextId": _id("ctx"),
        },
        "reasoningSummary": "",
        "proposedActions": [],
        "files": {},
        "blockers": [],
        "requiredEvidence": [],
        "uncertainty": {"level": "high", "notes": "no provider output"},
        "verificationRecommendations": [],
        "councilContribution": {},
        "authorization": "none",
        "transport": {},
    }


def normalize_response(
    raw: dict[str, Any],
    *,
    provider_id: str,
    model: str,
    surface: str,
    context_id: str | None = None,
    transport: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Coerce arbitrary provider output into the response contract, fail-soft.

    Unknown or malformed fields degrade to empty rather than raising: a provider
    returning junk must produce a proposal with nothing authorized, not a crash.
    """
    response = empty_response(provider_id, model, surface)
    if context_id:
        response["provider"]["contextId"] = context_id
    response["transport"] = transport or {}
    if not isinstance(raw, dict):
        response["blockers"] = ["provider returned a non-object payload"]
        return response

    def _strings(key: str) -> list[str]:
        value = raw.get(key)
        return [v for v in value if isinstance(v, str) and v.strip()] if isinstance(value, list) else []

    summary = raw.get("reasoningSummary") or raw.get("summary") or raw.get("note")
    response["reasoningSummary"] = redact(summary) if isinstance(summary, str) else ""

    actions = raw.get("proposedActions")
    response["proposedActions"] = [a for a in actions if isinstance(a, dict)] if isinstance(actions, list) else []

    files = raw.get("files")
    if isinstance(files, dict):
        response["files"] = {
            name: content
            for name, content in files.items()
            if isinstance(name, str) and isinstance(content, str)
        }

    response["blockers"] = [redact(v) for v in _strings("blockers")]
    response["requiredEvidence"] = _strings("requiredEvidence")

    uncertainty = raw.get("uncertainty")
    if isinstance(uncertainty, dict):
        level = str(uncertainty.get("level", "")).lower()
        response["uncertainty"] = {
            "level": level if level in {"low", "medium", "high"} else "high",
            "notes": redact(str(uncertainty.get("notes", ""))),
        }

    recommendations = raw.get("verificationRecommendations")
    if isinstance(recommendations, list):
        response["verificationRecommendations"] = [r for r in recommendations if isinstance(r, dict)]

    contribution = raw.get("councilContribution")
    if isinstance(contribution, dict):
        response["councilContribution"] = contribution
    return response


def health_result(
    *,
    provider_id: str,
    display_name: str,
    capabilities: ProviderCapabilities,
    status: str,
    detail: str,
    inference_location: str,
    model: str | None = None,
    model_available: bool | None = None,
    authenticated: bool | None = None,
    evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """A structured, credential-free readiness report.

    ``status`` is one of: ready, not_installed, not_running, version_failed,
    unauthenticated, quota_exhausted, model_unavailable, probe_failed,
    requires_human. ``ready`` is only ever returned on probe evidence.
    """
    return {
        "schemaVersion": HEALTH_SCHEMA,
        "checkedAt": _now(),
        "providerId": provider_id,
        "displayName": display_name,
        "capabilities": capabilities.as_dict(),
        "status": status,
        "ready": status == "ready",
        "detail": redact(detail),
        "inferenceLocation": inference_location,
        "model": model,
        "modelAvailable": model_available,
        "authenticated": authenticated,
        "evidence": evidence or {},
    }


# --------------------------------------------------------------------------
# Base provider
# --------------------------------------------------------------------------
@dataclass
class SIModelProvider:
    id: str
    display_name: str
    capabilities: ProviderCapabilities
    inference_location: str  # "hosted" | "local" | "human"

    def health_check(self) -> dict[str, Any]:  # pragma: no cover - abstract
        raise NotImplementedError

    def run(self, request: dict[str, Any], *, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> dict[str, Any]:  # pragma: no cover - abstract
        raise NotImplementedError

    def _health(self, **kwargs: Any) -> dict[str, Any]:
        return health_result(
            provider_id=self.id,
            display_name=self.display_name,
            capabilities=self.capabilities,
            inference_location=self.inference_location,
            **kwargs,
        )


# --------------------------------------------------------------------------
# Manual packet provider (the pre-existing SI path, now named)
# --------------------------------------------------------------------------
class ManualPacketProvider(SIModelProvider):
    """The no-API split-browser workflow. Always available; always human-gated."""

    def __init__(self) -> None:
        super().__init__(
            id="manual",
            display_name="Manual Packet",
            capabilities=ProviderCapabilities(structured_output=True),
            inference_location="human",
        )

    def health_check(self) -> dict[str, Any]:
        return self._health(
            status="ready",
            detail="local worker-packet validator available; a human carries the packet to any surface",
            model=None,
            model_available=True,
            authenticated=None,
            evidence={"probe": "schema_contract"},
        )

    def run(self, request: dict[str, Any], *, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> dict[str, Any]:
        response = empty_response(self.id, "human", "manual_packet")
        response["blockers"] = ["worker_input_required: export the packet and return a validated artifact"]
        response["reasoningSummary"] = "Manual handoff: SI produced a packet; no model was invoked."
        response["uncertainty"] = {"level": "high", "notes": "no automated reasoning performed"}
        return response


# --------------------------------------------------------------------------
# Kimi Code CLI provider
# --------------------------------------------------------------------------
_FORBIDDEN_KIMI_FLAGS = {"--yolo", "--auto", "--dangerously-skip-permissions"}

_AUTH_MARKERS = re.compile(r"\b(not logged in|unauthenticated|unauthorized|please log ?in|401|invalid session)\b", re.I)
_QUOTA_MARKERS = re.compile(r"\b(quota|rate limit|429|insufficient balance|membership|subscription required|upgrade)\b", re.I)
_MODEL_MARKERS = re.compile(r"\b(unknown model|model not (?:found|available)|unsupported model|no access to)\b", re.I)


class KimiCodeProvider(SIModelProvider):
    """Reasoning-only bridge to the locally installed Kimi Code CLI.

    The *client* is local. The *inference* is hosted by Moonshot and is subject
    to the user's account, membership and quota. This class never claims
    otherwise, never installs anything, and never alters billing.

    Tool access is deliberately not granted: SI sends a sanitized packet and
    takes back a proposal. Kimi hooks are documented fail-open by Moonshot, so
    they are not used as a security boundary anywhere in this path.
    """

    def __init__(
        self,
        *,
        model: str | None = None,
        executable: str | None = None,
        home: str | None = None,
    ) -> None:
        super().__init__(
            id="kimi",
            display_name="Kimi K3 (Kimi Code CLI)",
            capabilities=ProviderCapabilities(
                reasoning=True,
                structured_output=True,
                tool_calling=False,  # not granted by SI in this vertical
                local_inference=False,  # hosted; see class docstring
            ),
            inference_location="hosted",
        )
        self.model = model or os.environ.get("SI_KIMI_MODEL") or "k3"
        self._executable_override = executable or os.environ.get("SI_KIMI_BIN") or ""
        self.home = home or os.environ.get("SI_KIMI_HOME") or ""

    # -- discovery ---------------------------------------------------------
    def resolve_executable(self) -> str | None:
        if self._executable_override:
            path = os.path.abspath(self._executable_override)
            return path if os.path.isfile(path) else None
        return shutil.which("kimi")

    def _env(self) -> dict[str, str]:
        env = dict(os.environ)
        # Isolate Platynum's Kimi state from the user's own CLI profile.
        if self.home:
            env["KIMI_CODE_HOME"] = self.home
        # Never forward unrelated provider credentials into the child process.
        for key in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "MODEL_API_KEY", "GITHUB_TOKEN"):
            env.pop(key, None)
        return env

    def _invoke(self, argv: list[str], *, timeout: int, stdin: str | None = None) -> dict[str, Any]:
        forbidden = sorted(set(argv) & _FORBIDDEN_KIMI_FLAGS)
        if forbidden:
            raise ProviderRefused(f"refusing to invoke Kimi with permission-bypass flags: {', '.join(forbidden)}")
        try:
            proc = subprocess.run(
                argv,
                input=stdin,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
                env=self._env(),
            )
        except subprocess.TimeoutExpired:
            return {"timedOut": True, "exitCode": None, "stdout": "", "stderr": "", "argv": _safe_argv(argv)}
        except OSError as exc:
            return {
                "timedOut": False,
                "exitCode": None,
                "stdout": "",
                "stderr": f"{type(exc).__name__}: {exc}",
                "argv": _safe_argv(argv),
                "osError": True,
            }
        return {
            "timedOut": False,
            "exitCode": proc.returncode,
            "stdout": proc.stdout or "",
            "stderr": proc.stderr or "",
            "argv": _safe_argv(argv),
        }

    # -- health ------------------------------------------------------------
    def health_check(self, *, timeout: int = 20) -> dict[str, Any]:
        executable = self.resolve_executable()
        if not executable:
            return self._health(
                status="not_installed",
                detail="kimi was not found on PATH and SI_KIMI_BIN is unset or does not point at a file",
                model=self.model,
                model_available=False,
                authenticated=None,
                evidence={"discovery": "which:kimi -> not found"},
            )
        result = self._invoke([executable, "--version"], timeout=timeout)
        combined = f"{result['stdout']}\n{result['stderr']}".strip()
        if result["timedOut"]:
            return self._health(
                status="probe_failed",
                detail=f"kimi --version timed out after {timeout}s",
                model=self.model,
                model_available=False,
                evidence={"discovery": f"path:{executable}", "timedOut": True},
            )
        if result["exitCode"] != 0:
            status = "version_failed"
            if _AUTH_MARKERS.search(combined):
                status = "unauthenticated"
            elif _QUOTA_MARKERS.search(combined):
                status = "quota_exhausted"
            return self._health(
                status=status,
                detail=combined[:400] or "kimi --version exited non-zero with no output",
                model=self.model,
                model_available=False,
                authenticated=False if status == "unauthenticated" else None,
                evidence={"discovery": f"path:{executable}", "exitCode": result["exitCode"]},
            )
        version = combined.splitlines()[0][:120] if combined else "unknown"
        # A working binary is not model access. Ask the CLI what it can reach.
        models = self._invoke([executable, "--list-models"], timeout=timeout)
        model_text = f"{models['stdout']}\n{models['stderr']}"
        if models["exitCode"] == 0:
            available = self.model in model_text
            if not available:
                return self._health(
                    status="model_unavailable",
                    detail=f"kimi is installed and responding but did not list model {self.model!r}",
                    model=self.model,
                    model_available=False,
                    authenticated=True,
                    evidence={"discovery": f"path:{executable}", "version": version},
                )
        elif _AUTH_MARKERS.search(model_text):
            return self._health(
                status="unauthenticated",
                detail="kimi is installed but reports no authenticated session; sign in with the Kimi Code CLI",
                model=self.model,
                model_available=False,
                authenticated=False,
                evidence={"discovery": f"path:{executable}", "version": version},
            )
        elif _QUOTA_MARKERS.search(model_text):
            return self._health(
                status="quota_exhausted",
                detail="kimi reports a quota or membership limit; K3 access depends on the account plan",
                model=self.model,
                model_available=False,
                authenticated=True,
                evidence={"discovery": f"path:{executable}", "version": version},
            )
        return self._health(
            status="ready",
            detail=f"kimi {version} responded; inference is hosted by Moonshot, not local",
            model=self.model,
            model_available=True,
            authenticated=True,
            evidence={"discovery": f"path:{executable}", "version": version, "home": self.home or "default"},
        )

    # -- run ---------------------------------------------------------------
    def run(self, request: dict[str, Any], *, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> dict[str, Any]:
        executable = self.resolve_executable()
        if not executable:
            response = empty_response(self.id, self.model, "kimi_code_cli")
            response["blockers"] = ["kimi executable not found; provider is not ready"]
            return response
        prompt = json.dumps(request, sort_keys=True)
        assert_no_secrets(prompt, where="worker packet")
        argv = [
            executable,
            "--prompt",
            prompt,
            "--output-format",
            "stream-json",
            "--model",
            self.model,
        ]
        result = self._invoke(argv, timeout=timeout)
        transport = {
            "exitCode": result["exitCode"],
            "timedOut": result["timedOut"],
            "stderrExcerpt": redact(result["stderr"])[:400],
            "argv": result["argv"],
            "inferenceLocation": "hosted",
        }
        if result["timedOut"]:
            response = empty_response(self.id, self.model, "kimi_code_cli")
            response["transport"] = transport
            response["blockers"] = [f"kimi timed out after {timeout}s; no proposal received"]
            return response
        if result["exitCode"] != 0:
            combined = f"{result['stdout']}\n{result['stderr']}"
            if _AUTH_MARKERS.search(combined):
                blocker = "kimi is not authenticated; sign in with the Kimi Code CLI"
            elif _QUOTA_MARKERS.search(combined):
                blocker = "kimi reports a quota or membership limit for this model"
            elif _MODEL_MARKERS.search(combined):
                blocker = f"kimi has no access to model {self.model!r}"
            else:
                blocker = f"kimi exited {result['exitCode']}"
            response = empty_response(self.id, self.model, "kimi_code_cli")
            response["transport"] = transport
            response["blockers"] = [blocker]
            return response
        payload, parse_note = parse_stream_json(result["stdout"])
        if payload is None:
            response = empty_response(self.id, self.model, "kimi_code_cli")
            response["transport"] = {**transport, "parseNote": parse_note}
            response["blockers"] = [f"kimi output could not be parsed as a proposal: {parse_note}"]
            return response
        return normalize_response(
            payload,
            provider_id=self.id,
            model=self.model,
            surface="kimi_code_cli",
            transport={**transport, "parseNote": parse_note},
        )


def _safe_argv(argv: list[str]) -> list[str]:
    """Argv for logs: the prompt body is replaced, never recorded verbatim."""
    out: list[str] = []
    skip_next = False
    for token in argv:
        if skip_next:
            out.append(f"<packet:{len(token)} bytes>")
            skip_next = False
            continue
        if token == "--prompt":
            skip_next = True
        out.append(redact(token))
    return out


def parse_stream_json(stdout: str) -> tuple[dict[str, Any] | None, str]:
    """Read newline-delimited stream-json and recover the final structured result.

    Presentation text is never scraped. Only well-formed JSON objects count. The
    last object carrying a usable proposal wins; a trailing `result`/`content`
    string that itself contains JSON is unwrapped once.
    """
    events: list[dict[str, Any]] = []
    malformed = 0
    for line in str(stdout).splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            malformed += 1
            continue
        if isinstance(value, dict):
            events.append(value)
    if not events:
        # Some CLI builds emit one JSON document rather than a stream.
        try:
            value = json.loads(str(stdout).strip())
        except json.JSONDecodeError:
            return None, f"no JSON objects in output ({malformed} malformed line(s))"
        if isinstance(value, dict):
            events.append(value)
        else:
            return None, "output JSON was not an object"

    note = f"{len(events)} event(s), {malformed} malformed line(s)"
    for event in reversed(events):
        for key in ("proposedActions", "reasoningSummary", "files"):
            if key in event:
                return event, note
        for key in ("result", "content", "text", "message"):
            inner = event.get(key)
            if isinstance(inner, dict):
                return inner, note
            if isinstance(inner, str):
                try:
                    decoded = json.loads(inner)
                except json.JSONDecodeError:
                    continue
                if isinstance(decoded, dict):
                    return decoded, f"{note}, unwrapped from {key}"
    return None, f"{note}, no event carried a proposal"


# --------------------------------------------------------------------------
# Local OpenAI-compatible provider
# --------------------------------------------------------------------------
class LocalOpenAICompatibleProvider(SIModelProvider):
    """A genuinely local endpoint (Ollama, LM Studio, llama.cpp, or a mock).

    SI never installs a runtime and never downloads a model. If nothing is
    listening, that is reported as ``not_running`` — not as a smaller model.
    """

    def __init__(self, *, base_url: str | None = None, model: str | None = None) -> None:
        super().__init__(
            id="local",
            display_name="Local Offline Model",
            capabilities=ProviderCapabilities(
                reasoning=True,
                structured_output=True,
                local_inference=True,
            ),
            inference_location="local",
        )
        self.base_url = (base_url or os.environ.get("SI_LOCAL_BASE_URL") or "http://127.0.0.1:11434/v1").rstrip("/")
        self.model = model or os.environ.get("SI_LOCAL_MODEL") or ""

    def _get(self, path: str, *, timeout: int) -> tuple[int | None, str]:
        url = f"{self.base_url}{path}"
        try:
            with urllib.request.urlopen(url, timeout=timeout) as handle:  # noqa: S310 - fixed loopback base
                return handle.status, handle.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, OSError, ValueError) as exc:
            return None, f"{type(exc).__name__}: {exc}"

    def health_check(self, *, timeout: int = 5) -> dict[str, Any]:
        status_code, body = self._get("/models", timeout=timeout)
        if status_code is None:
            return self._health(
                status="not_running",
                detail=f"nothing answered at {self.base_url}; start a local runtime yourself — SI will not install one",
                model=self.model or None,
                model_available=False,
                evidence={"baseUrl": self.base_url, "error": body[:200]},
            )
        if status_code != 200:
            return self._health(
                status="probe_failed",
                detail=f"{self.base_url}/models returned {status_code}",
                model=self.model or None,
                model_available=False,
                evidence={"baseUrl": self.base_url, "httpStatus": status_code},
            )
        available = self.model in body if self.model else True
        return self._health(
            status="ready" if available else "model_unavailable",
            detail=(
                f"local endpoint responding at {self.base_url}"
                if available
                else f"local endpoint is up but did not list model {self.model!r}"
            ),
            model=self.model or None,
            model_available=available,
            authenticated=None,
            evidence={"baseUrl": self.base_url, "httpStatus": status_code},
        )

    def run(self, request: dict[str, Any], *, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> dict[str, Any]:
        prompt = json.dumps(request, sort_keys=True)
        assert_no_secrets(prompt, where="worker packet")
        body = json.dumps(
            {
                "model": self.model or "local",
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "response_format": {"type": "json_object"},
            }
        ).encode("utf-8")
        req = urllib.request.Request(  # noqa: S310 - fixed loopback base
            f"{self.base_url}/chat/completions",
            data=body,
            headers={"content-type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as handle:
                raw = json.loads(handle.read().decode("utf-8", errors="replace"))
        except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError) as exc:
            response = empty_response(self.id, self.model or "local", "openai_compatible")
            response["blockers"] = [f"local endpoint call failed: {type(exc).__name__}"]
            response["transport"] = {"baseUrl": self.base_url, "inferenceLocation": "local"}
            return response
        content = ""
        choices = raw.get("choices")
        if isinstance(choices, list) and choices and isinstance(choices[0], dict):
            message = choices[0].get("message")
            if isinstance(message, dict):
                content = str(message.get("content") or "")
        try:
            payload = json.loads(content)
        except json.JSONDecodeError:
            response = empty_response(self.id, self.model or "local", "openai_compatible")
            response["blockers"] = ["local model did not return a JSON proposal"]
            response["transport"] = {"baseUrl": self.base_url, "inferenceLocation": "local"}
            return response
        return normalize_response(
            payload,
            provider_id=self.id,
            model=self.model or "local",
            surface="openai_compatible",
            transport={"baseUrl": self.base_url, "inferenceLocation": "local"},
        )


# --------------------------------------------------------------------------
# Deterministic mock (tests and provider-replacement proof only)
# --------------------------------------------------------------------------
class MockProvider(SIModelProvider):
    """Deterministic stand-in used to prove SI behaviour is provider-independent.

    Reads its scripted proposal from ``SI_MOCK_RESPONSE`` (a JSON file path).
    Never represents production capability.
    """

    def __init__(self, *, response_path: str | None = None) -> None:
        super().__init__(
            id="mock",
            display_name="Deterministic Mock",
            capabilities=ProviderCapabilities(reasoning=True, structured_output=True, local_inference=True),
            inference_location="local",
        )
        self.response_path = response_path or os.environ.get("SI_MOCK_RESPONSE") or ""

    def health_check(self) -> dict[str, Any]:
        exists = bool(self.response_path) and os.path.isfile(self.response_path)
        return self._health(
            status="ready" if exists else "probe_failed",
            detail=(
                "deterministic mock script loaded; not a production provider"
                if exists
                else "SI_MOCK_RESPONSE is unset or does not point at a file"
            ),
            model="mock",
            model_available=exists,
            evidence={"responsePath": self.response_path},
        )

    def run(self, request: dict[str, Any], *, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> dict[str, Any]:
        try:
            with open(self.response_path, encoding="utf-8") as handle:
                scripted = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            response = empty_response(self.id, "mock", "deterministic_mock")
            response["blockers"] = [f"mock script unreadable: {type(exc).__name__}"]
            return response
        if isinstance(scripted, dict) and isinstance(scripted.get("byTask"), dict):
            scripted = scripted["byTask"].get(str(request.get("taskId")), scripted.get("default", {}))
        return normalize_response(
            scripted,
            provider_id=self.id,
            model="mock",
            surface="deterministic_mock",
            context_id=f"ctx-mock-{request.get('taskId', 'none')}",
            transport={"inferenceLocation": "local", "deterministic": True},
        )


# --------------------------------------------------------------------------
# Registry
# --------------------------------------------------------------------------
_FACTORIES: dict[str, Callable[[], SIModelProvider]] = {
    "kimi": KimiCodeProvider,
    "local": LocalOpenAICompatibleProvider,
    "manual": ManualPacketProvider,
    "mock": MockProvider,
}

PROVIDER_IDS = tuple(_FACTORIES)


def get_provider(provider_id: str) -> SIModelProvider:
    factory = _FACTORIES.get(str(provider_id).strip().lower())
    if not factory:
        raise ProviderError(f"unknown provider: {provider_id!r} (known: {', '.join(PROVIDER_IDS)})")
    return factory()


def health_all() -> list[dict[str, Any]]:
    reports: list[dict[str, Any]] = []
    for provider_id in PROVIDER_IDS:
        try:
            reports.append(get_provider(provider_id).health_check())
        except ProviderError as exc:
            reports.append(
                {
                    "schemaVersion": HEALTH_SCHEMA,
                    "providerId": provider_id,
                    "status": "probe_failed",
                    "ready": False,
                    "detail": redact(str(exc)),
                }
            )
    return reports


def council_labeling(runs: list[dict[str, Any]]) -> dict[str, Any]:
    """Label a set of council passes honestly.

    Repeating one provider is sequential passes, never independent consensus.
    """
    signatures = {(r.get("providerId"), r.get("model")) for r in runs}
    distinct_providers = {r.get("providerId") for r in runs}
    if len(runs) <= 1:
        mode = "single_pass"
    elif len(signatures) == 1:
        mode = "same_provider_sequential"
    elif len(distinct_providers) == len(runs):
        mode = "independent_providers"
    else:
        mode = "mixed_provider_sequential"
    return {
        "councilMode": mode,
        "passes": len(runs),
        "distinctProviders": sorted(p for p in distinct_providers if p),
        "independentSeats": mode == "independent_providers",
        "note": (
            "Repeated passes over one provider are sequential review, not independent "
            "consensus. Human RoundTable authorization is unaffected by model agreement."
        ),
    }


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="SI provider registry")
    sub = parser.add_subparsers(dest="command", required=True)
    health = sub.add_parser("health")
    health.add_argument("--provider", help="omit to report every provider")
    args = parser.parse_args()
    if args.provider:
        print(json.dumps(get_provider(args.provider).health_check(), indent=2))
    else:
        print(json.dumps({"providers": health_all()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
