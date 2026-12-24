"""The narrow agent backend boundary used by the controller."""

from __future__ import annotations

from dataclasses import dataclass, field
from collections import defaultdict
import json
import os
from pathlib import Path
import subprocess
import time
from threading import Lock
from typing import Any, Mapping, Protocol, Sequence

import tomllib


@dataclass(frozen=True)
class AgentRequest:
    role: str
    view: Mapping[str, Any]
    prompt: str
    deadline_seconds: int  # 0 means no subprocess timeout.
    run_id: str
    stage: str | None = None
    schema_name: str | None = None


@dataclass(frozen=True)
class AgentResponse:
    report_id: str
    payload: Mapping[str, Any]
    metadata: Mapping[str, Any] = field(default_factory=dict)


class AgentRunner(Protocol):
    """A backend may later call Codex native subagents or another adapter."""

    def run(self, request: AgentRequest) -> AgentResponse:
        ...


class AgentTimeout(RuntimeError):
    """Raised by a backend when a stage deadline expires."""


class AgentBackendError(RuntimeError):
    """Raised when the external agent process cannot complete a request."""


class AgentCapacityError(AgentBackendError):
    """The selected model is still at capacity after the call's retries."""


_CAPACITY_MESSAGE = "selected model is at capacity"


class AgentProtocolError(AgentBackendError):
    """Raised when the external agent returns an invalid JSON response."""


class UnavailableAgentRunner:
    """Explicit placeholder for environments without a configured backend."""

    def run(self, request: AgentRequest) -> AgentResponse:
        raise RuntimeError(
            "No agent backend is configured. Supply an AgentRunner for evaluation."
        )


@dataclass(frozen=True)
class CodexAgentRunnerConfig:
    """Process settings for the native Codex CLI adapter."""

    schema_dir: Path
    artifact_dir: Path
    codex_binary: tuple[str, ...] = ("codex",)
    model: str | None = None
    reasoning_effort: str | None = None
    max_output_tokens: int | None = None
    web_search: str | None = "disabled"
    cwd: Path | None = None
    codex_home: Path | None = None
    auth_source: Path | None = None
    sandbox: str = "read-only"
    ephemeral: bool = True
    ignore_user_config: bool = False
    ignore_rules: bool = False
    max_transport_retries: int = 2
    transport_retry_backoff_seconds: float = 1.0
    inherit_environment: bool = True
    extra_config: tuple[str, ...] = ()


class CodexAgentRunner:
    """Run one controller request through ``codex exec``.

    The adapter owns process transport and receipts. The controller remains the
    owner of stage order, schema validation, early stopping, and final status.
    """

    def __init__(self, config: CodexAgentRunnerConfig) -> None:
        self.config = config
        self._lock = Lock()
        self._sequence = 0
        if config.max_transport_retries < 0:
            raise ValueError("max_transport_retries must be nonnegative")
        if config.transport_retry_backoff_seconds < 0:
            raise ValueError("transport_retry_backoff_seconds must be nonnegative")

    def run(self, request: AgentRequest) -> AgentResponse:
        if request.role == "reproduction_checker" and request.schema_name != "reproduction_check.schema.json":
            raise AgentBackendError("reproduction_checker requires reproduction_check.schema.json")
        if request.role == "strength_checker" and request.schema_name != "strength_check.schema.json":
            raise AgentBackendError("strength_checker requires strength_check.schema.json")
        call_id, artifact_dir = self._allocate_artifact_dir(request)
        artifact_dir.mkdir(parents=True, exist_ok=False)
        prompt = self._build_prompt(request)
        prompt_path = artifact_dir / "prompt.txt"
        stdout_path = artifact_dir / "stdout.jsonl"
        stderr_path = artifact_dir / "stderr.log"
        last_message_path = artifact_dir / "last_message.json"
        provider_schema_path = self._prepare_provider_schema(request, artifact_dir)
        command = self._command(request, last_message_path, provider_schema_path)
        prompt_path.write_text(prompt, encoding="utf-8")
        (artifact_dir / "request.json").write_text(
            json.dumps(
                {
                    "role": request.role,
                    "stage": request.stage,
                    "schema_name": request.schema_name,
                    "run_id": request.run_id,
                    "deadline_seconds": request.deadline_seconds,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        (artifact_dir / "command.json").write_text(
            json.dumps(command, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        started = time.monotonic()
        transport_attempts = 0
        while True:
            transport_attempts += 1
            if last_message_path.exists():
                last_message_path.unlink()
            try:
                mode = "w+" if transport_attempts == 1 else "a+"
                with stdout_path.open(mode, encoding="utf-8") as output, stderr_path.open(mode, encoding="utf-8") as errors:
                    output_start, error_start = output.tell(), errors.tell()
                    process = subprocess.run(
                        command, input=prompt, text=True, stdout=output, stderr=errors,
                        cwd=str(self.config.cwd) if self.config.cwd else None,
                        env=self._environment(), timeout=request.deadline_seconds or None, check=False,
                    )
                    # Keep all attempts on disk, but classify only this attempt.
                    output.seek(output_start)
                    errors.seek(error_start)
                    completed = subprocess.CompletedProcess(
                        command, process.returncode, output.read(), errors.read()
                    )
            except subprocess.TimeoutExpired as exc:
                raise AgentTimeout(
                    f"Codex {request.role} stage timed out after {request.deadline_seconds}s"
                ) from exc
            except OSError as exc:
                raise AgentBackendError(
                    f"failed to start Codex backend for {request.role}: {exc}"
                ) from exc

            if completed.returncode == 0:
                break
            if (
                transport_attempts > self.config.max_transport_retries
                or not self._is_retryable_transport_failure(
                    completed.stderr, completed.stdout
                )
            ):
                break
            delay = self.config.transport_retry_backoff_seconds * (2 ** (transport_attempts - 1))
            if delay:
                time.sleep(delay)

        elapsed = time.monotonic() - started
        metadata = {
            "backend": "codex_exec",
            "call_id": call_id,
            "command": command,
            "elapsed_seconds": elapsed,
            "exit_code": completed.returncode,
            "artifact_dir": str(artifact_dir),
            "prompt_path": str(prompt_path),
            "stdout_path": str(stdout_path),
            "stderr_path": str(stderr_path),
            "last_message_path": str(last_message_path),
            "provider_schema_path": str(provider_schema_path) if provider_schema_path else None,
            "model": self.config.model,
            "reasoning_effort": self.config.reasoning_effort,
            "web_search": self.config.web_search,
            "codex_home": str(self.config.codex_home) if self.config.codex_home else None,
            "transport_attempts": transport_attempts,
        }
        (artifact_dir / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        if completed.returncode != 0:
            message = self._format_process_error(
                request, completed.returncode, completed.stderr, completed.stdout
            )
            if _CAPACITY_MESSAGE in message.lower():
                raise AgentCapacityError(message)
            raise AgentBackendError(message)

        payload = self._read_payload(last_message_path, completed.stdout)
        payload_report_id = payload.get("report_id")
        report_id = (
            payload_report_id
            if isinstance(payload_report_id, str) and payload_report_id.strip()
            else self._report_id(request, call_id)
        )
        return AgentResponse(report_id=report_id, payload=payload, metadata=metadata)

    @staticmethod
    def _is_retryable_transport_failure(stderr: str, stdout: str) -> bool:
        text = f"{stderr}\n{stdout}".lower()
        return any(
            marker in text
            for marker in (
                _CAPACITY_MESSAGE,
                "stream disconnected",
                "upstream request failed",
                "tls handshake eof",
                "connection reset",
                "peer closed connection",
                "failed to refresh available models",
            )
        )

    def _allocate_artifact_dir(self, request: AgentRequest) -> tuple[str, Path]:
        with self._lock:
            while True:
                self._sequence += 1
                call_id = f"{_safe_component(request.run_id)}-{_safe_component(request.stage or request.role)}-{self._sequence:03d}"
                path = self.config.artifact_dir / call_id
                if not path.exists():
                    return call_id, path

    def _command(
        self,
        request: AgentRequest,
        last_message_path: Path,
        provider_schema_path: Path | None = None,
    ) -> list[str]:
        command = [*self.config.codex_binary, "exec"]
        if self.config.ignore_user_config:
            command.append("--ignore-user-config")
        if self.config.ignore_rules:
            command.append("--ignore-rules")
        if self.config.ephemeral:
            command.append("--ephemeral")
        command.extend(
            [
                "--skip-git-repo-check",
                "--sandbox",
                self.config.sandbox,
                "--json",
                "--output-last-message",
                str(last_message_path),
            ]
        )
        if self.config.cwd:
            command.extend(["--cd", str(self.config.cwd)])
        if request.schema_name:
            schema_path = self.config.schema_dir / request.schema_name
            if not schema_path.is_file():
                raise AgentBackendError(f"agent schema does not exist: {schema_path}")
            command.extend(["--output-schema", str(provider_schema_path or schema_path)])
        if self.config.model:
            command.extend(["--model", self.config.model])
        if self.config.reasoning_effort:
            command.extend(
                ["--config", f"model_reasoning_effort={json.dumps(self.config.reasoning_effort)}"]
            )
        if self.config.max_output_tokens is not None:
            if self.config.max_output_tokens <= 0:
                raise AgentBackendError("max_output_tokens must be positive")
            command.extend(
                ["--config", f"model_max_output_tokens={self.config.max_output_tokens}"]
            )
        if self.config.web_search is not None:
            command.extend(["--config", f"web_search={json.dumps(self.config.web_search)}"])
        for setting in self.config.extra_config:
            command.extend(["--config", setting])
        return command

    def _prepare_provider_schema(
        self, request: AgentRequest, artifact_dir: Path
    ) -> Path | None:
        if not request.schema_name:
            return None
        schema_path = self.config.schema_dir / request.schema_name
        if not schema_path.is_file():
            raise AgentBackendError(f"agent schema does not exist: {schema_path}")
        try:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise AgentBackendError(f"invalid agent schema {schema_path}: {exc}") from exc
        if request.role == "annotation_repair":
            annotation = json.loads((self.config.schema_dir / "annotation.schema.json").read_text())
            schema.setdefault("$defs", {}).update(annotation["$defs"])
        _remove_provider_unsupported_keywords(schema)
        _prepare_provider_root_properties(schema, request.role)
        if request.role == "annotation":
            _prepare_provider_annotation_schema(schema)
        elif request.role == "annotation_repair":
            _prepare_provider_annotation_repair_schema(schema)
        definitions = schema.get("$defs", {})
        if "location" in definitions:
            definitions["location"].get("properties", {}).pop("quote", None)
        if "observation" in definitions:
            observation = definitions["observation"]
            observation["required"] = list(observation["properties"])
        _remove_provider_unsupported_keywords(schema)
        _prune_provider_definitions(schema)
        provider_schema_path = artifact_dir / "output_schema.json"
        provider_schema_path.write_text(
            json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        return provider_schema_path

    def _build_prompt(self, request: AgentRequest) -> str:
        role_contract = self._role_contract(request.role)
        compact_guidance = (
            "For annotation, return only the compact fields in the annotation contract. "
            "Group adjacent source lines into natural proof blocks; do not create one module "
            "per line, sentence, equation, heading, or formatting command. Create a new "
            "module only when the local proof purpose changes. Claims must be substantive "
            "mathematical assertions, not LaTeX boilerplate or repeated prose. Use as many "
            "ordered proof modules and substantive claims as the proof needs, without creating "
            "a claim for every sentence. Keep claim statements short and "
            "faithful. Use one continuous range per module and concise evidence ranges for "
            "claims. A module is the complete text envelope for its claims, so every claim "
            "evidence range must be fully contained in that claim's module range. Place "
            "module boundaries outside evidence ranges. If a claim crosses a possible "
            "boundary, assign the claim to the module that contains its evidence, or extend "
            "the module or split the claim. Only target_claim_id may use "
            "role=target. Do not emit legacy locations, material_id wrappers, dependency edges, "
            "requirement prose, coverage ranges, external results, or module summaries. "
            "Leave requirement claim_ids empty when no supporting claim is found. Before "
            "returning, check that the map is a compact set of coherent proof blocks; when "
            "uncertain between adjacent blocks, merge them.\n\n"
            if request.role == "annotation"
            else ""
        )
        envelope = {
            "role": request.role,
            "stage": request.stage,
            "schema_name": request.schema_name,
            "run_id": request.run_id,
            "web_search": self.config.web_search or "disabled",
            "view": request.view,
        }
        return (
            "Follow the role contract and return exactly one JSON object. "
            "Do not use Markdown fences or add commentary. Keep the JSON compact: "
            "use short faithful summaries, avoid copying source text into statements, "
            "omit optional fields unless they carry needed evidence, and do not duplicate "
            "the same claim or range.\n\n"
            "ROLE CONTRACT\n"
            f"{role_contract}\n\n"
            f"COMPACTNESS GUIDANCE\n{compact_guidance}"
            "CONTROLLER TASK\n"
            f"{request.prompt}\n\n"
            "FROZEN REQUEST VIEW\n"
            f"{json.dumps(envelope, ensure_ascii=False, indent=2, sort_keys=True)}\n"
        )

    def _role_contract(self, role: str) -> str:
        path = self.config.schema_dir.parent / ".codex" / "agents" / f"{role}.toml"
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            raise AgentBackendError(f"invalid role contract {path}: {exc}") from exc
        instructions = data.get("developer_instructions")
        if not isinstance(instructions, str) or not instructions.strip():
            raise AgentBackendError(f"missing developer_instructions in {path}")
        return instructions.strip()

    def _environment(self) -> dict[str, str] | None:
        if self.config.inherit_environment:
            environment = dict(os.environ)
        else:
            environment = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
        if self.config.codex_home is not None:
            home = self.config.codex_home.expanduser().resolve()
            home.mkdir(parents=True, exist_ok=True)
            home.chmod(0o700)
            auth_source = (self.config.auth_source or Path.home() / ".codex" / "auth.json").expanduser()
            if not auth_source.is_file():
                raise AgentBackendError(f"Codex auth file does not exist: {auth_source}")
            auth_target = home / "auth.json"
            if not auth_target.exists() and not auth_target.is_symlink():
                auth_target.symlink_to(auth_source.resolve())
            environment["CODEX_HOME"] = str(home)
        return environment

    @staticmethod
    def _read_payload(last_message_path: Path, stdout: str) -> dict[str, Any]:
        candidates: list[str] = []
        if last_message_path.is_file():
            candidates.append(last_message_path.read_text(encoding="utf-8"))
        for line in reversed(stdout.splitlines()):
            line = line.strip()
            if line:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(event, dict):
                    item = event.get("item")
                    if isinstance(item, dict) and item.get("type") in {
                        "agent_message",
                        "assistant_message",
                    }:
                        text = item.get("text")
                        if isinstance(text, str):
                            candidates.append(text)
                    elif event.get("type") in {"agent_message", "assistant_message"}:
                        text = event.get("text")
                        if isinstance(text, str):
                            candidates.append(text)
        for candidate in candidates:
            value = _parse_agent_json(candidate)
            if isinstance(value, dict):
                return value
        raise AgentProtocolError(
            f"Codex returned no JSON object in {last_message_path} or stdout"
        )

    @staticmethod
    def _report_id(request: AgentRequest, call_id: str) -> str:
        return f"codex-{_safe_component(request.role)}-{call_id}"

    @staticmethod
    def _format_process_error(request: AgentRequest, exit_code: int, stderr: str, stdout: str = "") -> str:
        detail = stderr.strip().splitlines()[-1] if stderr.strip() else "no stderr"
        capacity_message = None
        for line in reversed(stdout.splitlines()):
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict):
                continue
            if event.get("type") == "turn.failed":
                error = event.get("error")
                message = error.get("message") if isinstance(error, dict) else error
                if isinstance(message, str) and message.strip():
                    detail = message.strip()
                    break
            if capacity_message is None and event.get("type") == "error":
                message = event.get("message")
                if isinstance(message, str) and _CAPACITY_MESSAGE in message.lower():
                    capacity_message = message.strip()
        else:
            detail = capacity_message or detail
        return f"Codex {request.role} stage exited with code {exit_code}: {detail}"


def _safe_component(value: str) -> str:
    result = "".join(char if char.isalnum() or char in "_.-" else "_" for char in value)
    return result or "unnamed"


def _remove_provider_unsupported_keywords(value: Any) -> None:
    """Remove JSON Schema keywords rejected by Codex strict output schemas.

    Canonical schemas retain these constraints for local validation. The
    provider only needs the structural shape, while the controller performs
    the stricter post-response contract check.
    """

    if isinstance(value, dict):
        reference = value.get("$ref", "")
        if reference.startswith("annotation.schema.json#/"):
            value["$ref"] = reference[len("annotation.schema.json"):]
        # HTTPS strict validation requires explicit types even when a const or
        # enum already implies one. Use its supported enum spelling for const.
        if "const" in value:
            value["enum"] = [value.pop("const")]
        if "enum" in value and "type" not in value:
            names = {str: "string", int: "integer", float: "number", bool: "boolean",
                     type(None): "null", dict: "object", list: "array"}
            types = list(dict.fromkeys(names[type(item)] for item in value["enum"]))
            value["type"] = types[0] if len(types) == 1 else types
        value.pop("uniqueItems", None)
        # The Codex structured-output validator rejects conditional schemas
        # when ``allOf`` appears at the top level.  Conditional requirements
        # remain enforced by the canonical schema after the response returns.
        # Removing these keywords recursively also keeps referenced nested
        # schemas provider-compatible without changing the canonical files.
        value.pop("allOf", None)
        if "oneOf" in value:
            value["anyOf"] = value.pop("oneOf")
        # Strict output schemas require an object-valued ``items``. Canonical
        # tuple positions remain checked locally; provider copies use their union.
        if "prefixItems" in value:
            prefix = value.pop("prefixItems")
            value["items"] = prefix[0] if all(item == prefix[0] for item in prefix) else {"anyOf": prefix}
        for child in value.values():
            _remove_provider_unsupported_keywords(child)
    elif isinstance(value, list):
        for child in value:
            _remove_provider_unsupported_keywords(child)


def _prune_provider_definitions(schema: dict[str, Any]) -> None:
    """Keep the local definitions reachable from the actual role output."""
    definitions = schema.get("$defs", {})
    def references(value):
        if isinstance(value, dict):
            result = {value["$ref"].split("/")[2]} if value.get("$ref", "").startswith("#/$defs/") else set()
            for child in value.values():
                result.update(references(child))
            return result
        if isinstance(value, list):
            return set().union(*(references(child) for child in value))
        return set()
    pending = references({k:v for k,v in schema.items() if k != "$defs"})
    reached = set()
    while pending:
        name = pending.pop()
        if name not in reached:
            reached.add(name)
            pending.update(references(definitions[name])-reached)
    if "$defs" in schema:
        schema["$defs"] = {name:value for name,value in definitions.items() if name in reached}


def _prepare_provider_root_properties(schema: dict[str, Any], role: str) -> None:
    """Make conditional root fields acceptable to strict structured output.

    The canonical math report uses ``allOf`` to make
    ``decisive_assessment`` conditional on ``checker_kind``.  Codex's strict
    response validator requires every root property to be required, so the
    provider copy keeps only the fields relevant to the requested checker
    role.  The canonical schema remains the authority after the response is
    returned.
    """

    properties = schema.get("properties")
    if not isinstance(properties, dict):
        return
    required = [name for name in schema.get("required", []) if name in properties]
    if role == "reproduction_checker" and "review_requests" in properties:
        required.append("review_requests")
    if role == "decisive_checker":
        keep = set(properties)
        required.extend(
            name for name in properties if name not in required
        )
    else:
        keep = set(required)
    schema["properties"] = {
        name: value for name, value in properties.items() if name in keep
    }
    schema["required"] = list(dict.fromkeys(name for name in required if name in keep))


def _parse_agent_json(candidate: str) -> Any:
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        pass

    # Some headless Codex builds have emitted a valid first object followed by
    # `],"field":...` when a large JSON object starts with an array field.
    # Reconstruct only that narrow, unambiguous shape and let local schema
    # validation decide whether the resulting object is acceptable.
    try:
        first, end = json.JSONDecoder().raw_decode(candidate)
    except json.JSONDecodeError:
        return None
    remainder = candidate[end:]
    if (
        not isinstance(first, dict)
        or len(first) != 1
        or not remainder.startswith("],")
    ):
        return None
    key, value = next(iter(first.items()))
    if not isinstance(value, list):
        return None
    repaired = (
        "{"
        + json.dumps(key, ensure_ascii=False)
        + ":"
        + json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        + ","
        + remainder[2:]
    )
    try:
        return json.loads(repaired)
    except json.JSONDecodeError:
        return None


def _prepare_provider_annotation_schema(schema: dict[str, Any]) -> None:
    """Expose only the compact annotation shape to the structured-output provider."""

    properties = schema.get("properties")
    if isinstance(properties, dict):
        for name in (
            "dependencies",
            "external_results",
            "covered_ranges",
            "unmapped_ranges",
        ):
            properties.pop(name, None)

    _prepare_provider_annotation_definitions(schema)


def _prepare_provider_annotation_definitions(schema: dict[str, Any]) -> None:
    """Use compact module, claim, and requirement definitions in provider copies."""

    definitions = schema.get("$defs")
    if not isinstance(definitions, dict):
        return

    module = definitions.get("module")
    if isinstance(module, dict) and isinstance(module.get("properties"), dict):
        module["properties"].pop("locations", None)
        module["properties"].pop("summary", None)
        required = list(module.get("required", []))
        if "range" not in required:
            required.append("range")
        module["required"] = required

    claim = definitions.get("claim")
    if isinstance(claim, dict) and isinstance(claim.get("properties"), dict):
        for name in ("locations", "requirement_ids", "risk"):
            claim["properties"].pop(name, None)
        required = list(claim.get("required", []))
        if "evidence_ranges" not in required:
            required.append("evidence_ranges")
        claim["required"] = required

    requirement = definitions.get("requirement_link")
    if isinstance(requirement, dict) and isinstance(requirement.get("properties"), dict):
        for name in (
            "statement",
            "mandatory",
            "applicability",
            "applicability_condition",
            "evidence",
        ):
            requirement["properties"].pop(name, None)


def _prepare_provider_annotation_repair_schema(schema: dict[str, Any]) -> None:
    """Keep only compact local repair operations in the provider schema."""

    _prepare_provider_annotation_definitions(schema)
    definitions = schema.get("$defs")
    if not isinstance(definitions, dict):
        return
    operation = definitions.get("operation")
    if isinstance(operation, dict):
        operation["oneOf"] = [
            {"$ref": f"#/$defs/{name}"}
            for name in (
                "add_module",
                "replace_module",
                "add_claim",
                "replace_claim",
                "replace_requirement",
                "replace_target_path",
            )
        ]
    for name in (
        "add_dependency",
        "remove_dependency",
        "add_covered_range",
        "remove_unmapped_range",
    ):
        definitions.pop(name, None)


class ScriptedAgentRunner:
    """Small offline runner used for deterministic vertical-slice tests."""

    def __init__(self, responses: Mapping[str, Sequence[AgentResponse]]) -> None:
        self._responses = defaultdict(list)
        for role, role_responses in responses.items():
            self._responses[role].extend(role_responses)
        self.requests: list[AgentRequest] = []
        self._lock = Lock()

    def run(self, request: AgentRequest) -> AgentResponse:
        with self._lock:
            self.requests.append(request)
            specific_key = request.role
            assigned_module_id = request.view.get("assigned_module_id")
            if assigned_module_id is not None and f"{request.role}:{assigned_module_id}" in self._responses:
                specific_key = f"{request.role}:{assigned_module_id}"
            responses = self._responses[specific_key]
            if not responses:
                raise RuntimeError(f"No scripted response for role: {specific_key}")
            return responses.pop(0)
