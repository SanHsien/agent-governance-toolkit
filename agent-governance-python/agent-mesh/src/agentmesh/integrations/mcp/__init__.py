# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.
"""
MCP (Model Context Protocol) Integration for AgentMesh
=======================================================

Provides trust-gated MCP server and client implementations that verify
agent identity before allowing tool access.

Features:
- Trust verification before tool invocation
- Capability-based tool access control
- CMVK authentication for MCP connections
- Audit logging of all tool calls

Example:
    >>> from agentmesh.integrations.mcp import TrustGatedMCPServer
    >>> from agentmesh.identity import AgentIdentity
    >>>
    >>> identity = AgentIdentity.create(
    ...     name="tool-server",
    ...     sponsor_id="admin@example.com",
    ...     capabilities=["provide:sql", "provide:filesystem"]
    ... )
    >>>
    >>> # A trust_bridge is required: without one no client can be verified.
    >>> server = TrustGatedMCPServer(identity, trust_bridge=bridge, min_trust_score=400)
    >>> server.register_tool("sql_query", sql_handler, required_capability="use:sql")
    >>> await server.verify_client(client_did)  # then invoke_tool(..., client_did)
    >>> await server.start()
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional, Awaitable, Tuple
from enum import Enum

from agentmesh.integrations.mcp.server_identity import (
    DiscoveryConfig,
    ServerVerificationResult,
    verify_server,
)
from agentmesh.integrations.request_auth import InMemoryReplayCache

logger = logging.getLogger(__name__)


def _safe_host_label(server_url: str) -> str:
    """Return a log-safe identifier for ``server_url``.

    Only the parsed hostname is ever returned — never userinfo,
    credentials, ports, or paths — so connection warnings and errors
    cannot leak secrets even when the configured URL embeds them.
    """
    from urllib.parse import urlparse

    try:
        host = urlparse(server_url).hostname or ""
    except (ValueError, TypeError):
        return "unparseable-server-url"
    return host.lower() or "unparseable-server-url"


def _verified_peer(result: Any, expected_did: str) -> Optional[Tuple[int, Tuple[str, ...]]]:
    """Return ``(trust_score, capabilities)`` for an explicit, well-typed success.

    Returns ``None`` for every other outcome.

    ``TrustBridge.verify_peer()`` returns a ``HandshakeResult`` whose
    ``verified`` field carries the outcome; the object itself is always
    truthy, so ``if result:`` would accept a rejected handshake. Only two
    shapes are accepted, both compared with ``is True``: a real
    ``HandshakeResult`` (which must also be about ``expected_did``) and a
    plain ``bool`` from a minimal bridge adapter. Anything else - ``None``,
    strings, mocks, look-alike objects - is refused.
    """
    from agentmesh.trust.handshake import HandshakeResult

    if isinstance(result, bool):
        # A bare bool carries identity only: no score, no capabilities.
        return (0, ()) if result is True else None
    if isinstance(result, HandshakeResult):
        if result.verified is True and result.peer_did == expected_did:
            return (result.trust_score, tuple(result.capabilities))
    return None


@dataclass(frozen=True, eq=False)
class _ConnectionBinding:
    """What a ``connect()`` verified: the server DID and the bridge used.

    A connection is valid only while both trust anchors remain unchanged.
    ``server_did`` is ``None`` for an unverified (no trust anchor) connection.
    """
    server_did: Optional[str]
    bridge: Any
    registry: Any


@dataclass(frozen=True, eq=False)
class _VerifiedGrant:
    """What a successful verification established about a client DID.

    Score and capabilities come from the trusted verification result, never
    from the ``invoke_tool`` caller. The grant is bound to the bridge that
    produced it: replacing ``trust_bridge`` invalidates it. Sponsor state is
    deliberately NOT stored here; it is read from the registry at invoke time.
    """
    trust_score: int
    capabilities: Tuple[str, ...]
    bridge: Any


class MCPMessageType(Enum):
    """MCP message types."""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


@dataclass
class MCPTool:
    """MCP tool definition with trust requirements."""
    name: str
    description: str
    handler: Callable[..., Awaitable[Any]]
    input_schema: Dict[str, Any] = field(default_factory=dict)

    # Trust requirements
    required_capability: Optional[str] = None
    min_trust_score: int = 300
    require_human_sponsor: bool = False

    # Audit
    total_calls: int = 0
    failed_calls: int = 0
    last_called: Optional[datetime] = None


@dataclass
class MCPToolCall:
    """Record of an MCP tool invocation."""
    call_id: str
    tool_name: str
    caller_did: str
    arguments: Dict[str, Any]

    # Trust metadata
    trust_verified: bool = False
    trust_score: int = 0
    capabilities_checked: List[str] = field(default_factory=list)

    # Timing
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None

    # Result
    success: bool = False
    result: Any = None
    error: Optional[str] = None


class TrustGatedMCPServer:
    """
    MCP Server with AgentMesh trust verification.

    All tool invocations require:
    1. Valid agent identity (CMVK verification)
    2. Sufficient trust score
    3. Required capabilities
    """

    def __init__(
        self,
        identity: Any,  # AgentIdentity
        trust_bridge: Any = None,  # TrustBridge
        min_trust_score: int = 300,
        audit_all_calls: bool = True,
        identity_registry: Any = None,  # IdentityRegistry (sponsor evidence)
    ):
        self.identity = identity
        self.trust_bridge = trust_bridge
        # Trusted source for ``require_human_sponsor``. Without it no client
        # can satisfy a sponsor-gated tool (fail closed).
        self.identity_registry = identity_registry
        self.min_trust_score = min_trust_score
        self.audit_all_calls = audit_all_calls

        self._tools: Dict[str, MCPTool] = {}
        self._call_history: List[MCPToolCall] = []
        self._verified_clients: Dict[str, datetime] = {}
        # What each verification established; keyed like _verified_clients.
        self._client_grants: Dict[str, _VerifiedGrant] = {}
        self._verification_ttl = timedelta(minutes=10)
        self._max_verified_clients = 10_000

        # P10: Circuit breaker — track consecutive failures per tool
        self._tool_failures: Dict[str, int] = {}
        self._circuit_breaker_threshold = 5  # open circuit after 5 consecutive failures
        self._circuit_breaker_reset = timedelta(minutes=1)

    # P05: Maximum tool description length to prevent prompt injection via descriptions
    _MAX_DESCRIPTION_LENGTH = 1000
    # P12: Maximum total size of tool arguments (bytes when serialized)
    _MAX_ARGUMENTS_SIZE = 1_048_576  # 1 MB

    def register_tool(
        self,
        name: str,
        handler: Callable[..., Awaitable[Any]],
        description: str = "",
        input_schema: Optional[Dict[str, Any]] = None,
        required_capability: Optional[str] = None,
        min_trust_score: Optional[int] = None,
        require_human_sponsor: bool = False,
    ) -> None:
        """
        Register a tool with trust requirements.

        Args:
            name: Tool name
            handler: Async handler function
            description: Tool description (max 1000 chars, stripped of control chars)
            input_schema: JSON Schema for inputs
            required_capability: Capability needed to invoke
            min_trust_score: Minimum trust score (overrides server default).
                ``None`` uses the server's ``min_trust_score``. An explicit
                ``0`` means no trust floor (any caller passes this tool's gate)
                and is honored as given, not coerced to the default.
            require_human_sponsor: Require direct human sponsor
        """
        # P05: Sanitize tool description — truncate and strip control characters
        import re as _re
        clean_desc = _re.sub(r"[\x00-\x1f\x7f-\x9f]", "", description)
        if len(clean_desc) > self._MAX_DESCRIPTION_LENGTH:
            logger.warning(
                "Tool '%s' description truncated from %d to %d chars",
                name, len(clean_desc), self._MAX_DESCRIPTION_LENGTH,
            )
            clean_desc = clean_desc[:self._MAX_DESCRIPTION_LENGTH]

        self._tools[name] = MCPTool(
            name=name,
            description=clean_desc,
            handler=handler,
            input_schema=input_schema or {},
            required_capability=required_capability,
            min_trust_score=self.min_trust_score if min_trust_score is None else min_trust_score,
            require_human_sponsor=require_human_sponsor,
        )
        logger.info(f"Registered tool '{name}' with capability requirement: {required_capability}")

    async def verify_client(
        self,
        client_did: str,
        client_card: Optional[Any] = None,  # A2AAgentCard
    ) -> bool:
        """Verify client identity before allowing tool access.

        Success records a grant (trust score, capabilities)
        taken from the bridge's verification result. :meth:`invoke_tool`
        dispatches only for DIDs holding a live grant and reads those values
        from it. ``client_card`` is accepted for compatibility but ignored: a
        card's self-reported score is not identity proof.
        """
        if not isinstance(client_did, str):
            logger.warning("Client rejected: DID is not a string")
            return False
        if self._active_grant(client_did) is not None:
            return True

        # V22: Evict expired entries when cache grows too large
        if len(self._verified_clients) >= self._max_verified_clients:
            self._evict_expired_clients()

        # Without a trust bridge there is no trust anchor.
        bridge = self.trust_bridge
        if bridge is None:
            logger.warning(
                "Client %s rejected: no trust bridge configured; "
                "self-reported card scores are not identity proof",
                client_did,
            )
            return False

        # A configured bridge is final: failure, error or an unexpected
        # return type all refuse, with no fall-through to the card.
        try:
            result = await bridge.verify_peer(client_did)
        except Exception as e:
            logger.error(f"Trust verification failed: {e}")
            return False
        verified = _verified_peer(result, client_did)
        if verified is None or bridge is not self.trust_bridge:
            logger.warning(f"Client {client_did} failed trust verification")
            return False
        trust_score, capabilities = verified
        self._client_grants[client_did] = _VerifiedGrant(
            trust_score=trust_score,
            capabilities=capabilities,
            bridge=bridge,
        )
        self._verified_clients[client_did] = datetime.now(timezone.utc)
        return True

    def _sponsor_verified(self, client_did: str) -> bool:
        """True only if the trusted registry says the client's sponsor is verified."""
        if self.identity_registry is None:
            return False
        try:
            peer = self.identity_registry.get(client_did)
        except Exception:
            return False
        return peer is not None and getattr(peer, "sponsor_verified", False) is True

    def _revoke_client(self, client_did: str) -> None:
        """Drop all verification state for ``client_did``."""
        self._verified_clients.pop(client_did, None)
        self._client_grants.pop(client_did, None)

    def _active_grant(self, client_did: str) -> Optional[_VerifiedGrant]:
        """Return the live grant for ``client_did``, or ``None`` (and revoke).

        A grant is live while it is unexpired and still bound to the current
        ``trust_bridge``. A bare ``_verified_clients`` timestamp without a
        grant carries no trusted score or capabilities and is not live.
        """
        verified_at = self._verified_clients.get(client_did)
        grant = self._client_grants.get(client_did)
        if (
            verified_at is None
            or grant is None
            or self.trust_bridge is None
            or grant.bridge is not self.trust_bridge
            or datetime.now(timezone.utc) - verified_at >= self._verification_ttl
        ):
            self._revoke_client(client_did)
            return None
        return grant

    def _evict_expired_clients(self) -> None:
        """Remove expired entries from the verified clients cache."""
        now = datetime.now(timezone.utc)
        expired = [
            did for did, ts in self._verified_clients.items()
            if now - ts >= self._verification_ttl
        ]
        for did in expired:
            self._revoke_client(did)

    def _check_capability(
        self,
        client_capabilities: List[str],
        required: str,
    ) -> bool:
        """Check if client has required capability.

        Delegates to :func:`agentmesh.trust.capability.capability_scope_matches`
        so MCP tool gating uses the same scope semantics as the core
        capability matcher (exact, trailing-wildcard, colon-boundary, and
        full-qualifier component matching), rather than a divergent
        exact/wildcard-only check.
        """
        if not required:
            return True

        from agentmesh.trust.capability import capability_scope_matches

        return any(
            capability_scope_matches(cap, required) for cap in client_capabilities
        )

    async def invoke_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        caller_did: str,
        caller_capabilities: Optional[List[str]] = None,
        caller_trust_score: int = 0,
    ) -> MCPToolCall:
        """
        Invoke a tool with trust verification.

        Fork behavior, differs from upstream: the caller must already hold a
        live verification from :meth:`verify_client`, and the trust score,
        capabilities used for the gates are the ones that
        verification established. ``caller_capabilities`` and
        ``caller_trust_score`` are untrusted claims: they are accepted for
        signature compatibility, ignored for every decision, and logged when
        they claim more than the verified values. An unverified caller is
        refused before the tool name is even looked up.

        Args:
            tool_name: Name of tool to invoke
            arguments: Tool arguments
            caller_did: Caller's agent DID (must have passed verify_client)
            caller_capabilities: Ignored; capabilities come from verification
            caller_trust_score: Ignored; the score comes from verification

        Returns:
            MCPToolCall with result or error
        """
        call_id = f"{tool_name}-{uuid.uuid4().hex}"

        call = MCPToolCall(
            call_id=call_id,
            tool_name=tool_name,
            caller_did=caller_did if isinstance(caller_did, str) else repr(caller_did)[:100],
            arguments=arguments,
        )

        # Identity first: nothing below may run for an unverified DID. A
        # non-string DID (e.g. an unhashable object) is refused, not raised on.
        grant = (
            self._active_grant(caller_did) if isinstance(caller_did, str) else None
        )
        if grant is None:
            call.error = (
                f"Caller identity not verified: {caller_did} has no valid "
                "verification (call verify_client first)"
            )
            call.completed_at = datetime.now(timezone.utc)
            self._record_call(call)
            logger.warning(f"Rejected unverified caller {caller_did} for {tool_name}")
            return call

        caller_trust_score_verified = grant.trust_score
        caller_capabilities_verified = list(grant.capabilities)
        call.trust_score = caller_trust_score_verified
        call.capabilities_checked = caller_capabilities_verified
        if caller_trust_score > caller_trust_score_verified or set(
            caller_capabilities or []
        ) - set(caller_capabilities_verified):
            logger.warning(
                "Ignored caller-supplied trust claims from %s for %s; "
                "using verified values", caller_did, tool_name,
            )

        # P12: Reject oversized arguments to prevent memory DoS
        import json as _json
        try:
            args_size = len(_json.dumps(arguments))
        except (TypeError, ValueError):
            args_size = 0
        if args_size > self._MAX_ARGUMENTS_SIZE:
            call.error = f"Arguments too large: {args_size} bytes exceeds {self._MAX_ARGUMENTS_SIZE} limit"
            call.completed_at = datetime.now(timezone.utc)
            self._record_call(call)
            return call

        # Check tool exists
        if tool_name not in self._tools:
            call.error = f"Unknown tool: {tool_name}"
            call.completed_at = datetime.now(timezone.utc)
            self._record_call(call)
            return call

        tool = self._tools[tool_name]

        # Verify trust score
        if caller_trust_score_verified < tool.min_trust_score:
            call.error = (
                f"Insufficient trust score: {caller_trust_score_verified} < "
                f"{tool.min_trust_score}"
            )
            call.completed_at = datetime.now(timezone.utc)
            tool.failed_calls += 1
            self._record_call(call)
            logger.warning(f"Trust check failed for {caller_did} on {tool_name}")
            return call

        # Check capability
        if tool.required_capability:
            if not self._check_capability(
                caller_capabilities_verified, tool.required_capability
            ):
                call.error = f"Missing capability: {tool.required_capability}"
                call.completed_at = datetime.now(timezone.utc)
                tool.failed_calls += 1
                self._record_call(call)
                logger.warning(f"Capability check failed for {caller_did} on {tool_name}")
                return call

        # Human sponsor: only the trusted registry can attest it
        # Evaluated now, not snapshotted at verify time: a registry revocation
        # or a replaced identity_registry takes effect on the very next call.
        if tool.require_human_sponsor and not self._sponsor_verified(caller_did):
            call.error = "Human sponsor not verified"
            call.completed_at = datetime.now(timezone.utc)
            tool.failed_calls += 1
            self._record_call(call)
            logger.warning(f"Sponsor check failed for {caller_did} on {tool_name}")
            return call

        # Execute tool (identity, score, capability and sponsor all verified)
        call.trust_verified = True

        # P10: Circuit breaker — reject if tool has too many consecutive failures
        fail_count = self._tool_failures.get(tool_name, 0)
        if fail_count >= self._circuit_breaker_threshold:
            call.error = f"Circuit breaker open: {tool_name} has {fail_count} consecutive failures"
            call.completed_at = datetime.now(timezone.utc)
            self._record_call(call)
            return call

        try:
            # V12: Validate arguments against input_schema before dispatch
            allowed_keys = set(tool.input_schema.get("properties", {}).keys())
            if allowed_keys:
                sanitized = {k: v for k, v in arguments.items() if k in allowed_keys}
                stripped = set(arguments.keys()) - allowed_keys
                if stripped:
                    logger.warning(
                        "Stripped unexpected kwargs from %s call by %s: %s",
                        tool_name, caller_did, stripped,
                    )
            else:
                sanitized = arguments
            result = await tool.handler(**sanitized)
            call.success = True
            call.result = result
            tool.total_calls += 1
            tool.last_called = datetime.now(timezone.utc)
            self._tool_failures.pop(tool_name, None)  # reset on success
            logger.info(f"Tool {tool_name} invoked successfully by {caller_did}")
        except Exception as e:
            # P11: Sanitize exception — don't log full message (may contain PII)
            error_type = type(e).__name__
            call.error = f"{error_type}: {str(e)[:200]}"
            tool.failed_calls += 1
            self._tool_failures[tool_name] = self._tool_failures.get(tool_name, 0) + 1
            logger.error("Tool %s failed with %s (caller: %s)", tool_name, error_type, caller_did)

        call.completed_at = datetime.now(timezone.utc)
        self._record_call(call)
        return call

    def _record_call(self, call: MCPToolCall) -> None:
        """Record call for audit."""
        if self.audit_all_calls:
            self._call_history.append(call)
            # Keep last 1000 calls
            if len(self._call_history) > 1000:
                self._call_history = self._call_history[-1000:]

    def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools in MCP format."""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": tool.input_schema,
                "x-agentmesh": {
                    "requiredCapability": tool.required_capability,
                    "minTrustScore": tool.min_trust_score,
                    "requireHumanSponsor": tool.require_human_sponsor,
                },
            }
            for tool in self._tools.values()
        ]

    def get_audit_summary(self) -> Dict[str, Any]:
        """Get summary of tool usage."""
        return {
            "totalTools": len(self._tools),
            "totalCalls": sum(t.total_calls for t in self._tools.values()),
            "failedCalls": sum(t.failed_calls for t in self._tools.values()),
            "recentCalls": len(self._call_history),
            "verifiedClients": len(self._verified_clients),
        }


class TrustGatedMCPClient:
    """
    MCP Client with AgentMesh identity.

    Automatically attaches identity credentials to MCP requests.
    """

    def __init__(
        self,
        identity: Any,  # AgentIdentity
        trust_bridge: Any = None,  # TrustBridge
        registry: Any = None,  # IdentityRegistry
        discovery_config: Optional[DiscoveryConfig] = None,
        http_transport: Any = None,  # httpx.AsyncBaseTransport (tests/injection)
        replay_cache: Any = None,  # InMemoryReplayCache (challenge nonces)
    ):
        self.identity = identity
        self.trust_bridge = trust_bridge
        self.registry = registry
        self.discovery_config = discovery_config or DiscoveryConfig()
        self.http_transport = http_transport
        # One cache per client so challenge nonces stay single-use across
        # every verification this client performs.
        self.replay_cache = replay_cache or InMemoryReplayCache()
        self._connected_servers: set[str] = set()
        # Verified DID and bridge behind each entry of _connected_servers.
        self._connection_bindings: Dict[str, _ConnectionBinding] = {}

    def _revoke_connection(self, server_url: str) -> None:
        """Forget any earlier connected state for ``server_url``."""
        self._connected_servers.discard(server_url)
        self._connection_bindings.pop(server_url, None)

    def _is_connected(self, server_url: str) -> bool:
        """True only for a connection still valid under the current bridge."""
        binding = self._connection_bindings.get(server_url)
        if (
            server_url not in self._connected_servers
            or binding is None
            or binding.bridge is not self.trust_bridge
            or binding.registry is not self.registry
        ):
            self._revoke_connection(server_url)
            return False
        return True

    def _client_did(self) -> str:
        """Return this client's DID string for challenge audiences."""
        did = getattr(self.identity, "did", "")
        return str(did) if did else ""

    async def verify_server_identity(self, server_url: str) -> ServerVerificationResult:
        """Run Phase 1 server verification for ``server_url``.

        Fetches ``/.well-known/agent.json``, binds the document to the
        configured :class:`IdentityRegistry`, and verifies possession via
        the document signature plus the interactive challenge against the
        document's advertised same-origin HTTPS challenge endpoint. A
        challenge endpoint is mandatory: without endpoint proof the
        pipeline fails closed with ``no-endpoint-proof``. Requires a
        registry; without one there is no trust anchor to verify against,
        which fails closed. The whole pipeline runs under
        ``discovery_config.total_deadline_seconds``; exceeding it fails
        closed with ``deadline-exceeded``.
        """
        if self.registry is None:
            return ServerVerificationResult(False, None, "no-registry-configured")
        try:
            return await asyncio.wait_for(
                verify_server(
                    server_url,
                    self.registry,
                    self._client_did(),
                    self.discovery_config,
                    self.replay_cache,
                    self.http_transport,
                ),
                self.discovery_config.total_deadline_seconds,
            )
        except asyncio.TimeoutError:
            logger.warning(
                "Server %s verification exceeded its deadline",
                _safe_host_label(server_url),
            )
            return ServerVerificationResult(False, None, "deadline-exceeded")
        except Exception as exc:  # noqa: BLE001 — unexpected errors fail closed
            # Log only the error type: messages may echo URLs or bodies.
            logger.warning(
                "Server %s verification errored with %s",
                _safe_host_label(server_url),
                type(exc).__name__,
            )
            return ServerVerificationResult(False, None, "verification-error")

    async def connect(self, server_url: str) -> bool:
        """Connect to MCP server with trust verification.

        Fail-closed when trust material is configured: with a registry,
        the server must pass full identity verification; with only a
        trust bridge, the discovered DID must verify through the bridge
        (a missing DID fails closed). With neither configured there is no
        trust anchor to enforce, so the connection is recorded as before.
        """
        self._revoke_connection(server_url)
        bridge, registry = self.trust_bridge, self.registry

        # Reject embedded credentials before anything else — including
        # before any logging — so usernames and passwords can never reach
        # logs, errors, discovery, or the network.
        from urllib.parse import urlparse
        try:
            parsed = urlparse(server_url)
            has_userinfo = bool(parsed.username or parsed.password)
            host = (parsed.hostname or "").lower()
        except (ValueError, TypeError):
            logger.warning("Rejected malformed server URL")
            return False
        if has_userinfo:
            logger.warning(
                "Rejected server URL with embedded credentials: %s",
                _safe_host_label(server_url),
            )
            return False
        # V18: Validate server URL scheme
        if parsed.scheme not in ("http", "https", "ws", "wss"):
            logger.warning(
                "Rejected server URL with invalid scheme: %s",
                _safe_host_label(server_url),
            )
            return False
        if not host:
            logger.warning(
                "Rejected server URL with missing host: %s",
                _safe_host_label(server_url),
            )
            return False
        # Block common internal/loopback targets
        _blocked_hosts = {"localhost", "127.0.0.1", "::1", "0.0.0.0", "169.254.169.254"}  # noqa: S104 — intentional: server bind-all for container deployment
        if host in _blocked_hosts:
            logger.warning(
                "Rejected internal/loopback server URL: %s",
                _safe_host_label(server_url),
            )
            return False

        server_did: Optional[str] = None
        if registry is not None:
            result = await self.verify_server_identity(server_url)
            if result.verified is not True or not result.did:
                return False
            server_did = result.did
        elif bridge is not None:
            try:
                server_did = await asyncio.wait_for(
                    self._discover_server_did(server_url),
                    self.discovery_config.total_deadline_seconds,
                )
                if not server_did:
                    return False
                peer = await bridge.verify_peer(server_did)
            except Exception as exc:
                logger.warning("Verification failed for %s: %s",
                               _safe_host_label(server_url), type(exc).__name__)
                return False
            if _verified_peer(peer, server_did) is None:
                return False

        if bridge is not self.trust_bridge or registry is not self.registry:
            return False
        self._connected_servers.add(server_url)
        self._connection_bindings[server_url] = _ConnectionBinding(server_did, bridge, registry)
        return True

    async def _discover_server_did(self, server_url: str) -> Optional[str]:
        """Discover the server DID from ``/.well-known/agent.json``.

        Returns the DID only when the fetched document parses; otherwise
        ``None``. Signature and registry checks happen in
        :meth:`verify_server_identity` — discovery alone authenticates
        nothing.
        """
        from agentmesh.integrations.mcp.server_identity import (
            afetch_server_document,
            parse_server_document,
        )

        raw = await afetch_server_document(
            server_url, self.discovery_config, self.http_transport
        )
        if raw is None:
            return None
        document = parse_server_document(raw)
        return document.did if document else None

    async def invoke(
        self,
        server_url: str,
        tool_name: str,
        arguments: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Invoke tool on MCP server.

        Automatically attaches identity credentials.

        Raises:
            NotImplementedError: HTTP transport is not yet available.
        """
        if not self._is_connected(server_url):
            if not await self.connect(server_url):
                return {"error": "Failed to connect to server"}

        raise NotImplementedError(
            "MCP HTTP transport is not yet implemented. "
            f"Cannot send request to {server_url} for tool '{tool_name}'. "
            "Provide an HTTP transport backend via a subclass or plugin."
        )

    def get_credentials(self) -> Dict[str, Any]:
        """Get identity credentials for MCP authentication."""
        return {
            "type": "cmvk",
            "did": str(self.identity.did) if hasattr(self.identity, "did") else "",
            "trustScore": self.identity.trust_score if hasattr(self.identity, "trust_score") else 500,
            "capabilities": list(self.identity.capabilities) if hasattr(self.identity, "capabilities") else [],
        }


# Convenience exports
__all__ = [
    "TrustGatedMCPServer",
    "TrustGatedMCPClient",
    "MCPTool",
    "MCPToolCall",
]
