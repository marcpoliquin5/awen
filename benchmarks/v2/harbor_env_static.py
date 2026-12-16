"""Harbor Docker environment that enforces a whole-lifetime no-network policy with `network_mode: none`.

Upstream Harbor enforces `no-network` only through an nftables egress sidecar, which needs
CONFIG_NFT_FIB_INET in the engine kernel. This Docker Desktop kernel lacks it, so upstream
rejects such tasks before they start. When an environment's startup policy and every phase
policy are `no-network`, attaching the service to no network at all is a stricter, static form
of the same deny-all rule. Any other policy (public, allowlist, or a change between phases)
falls through to upstream behaviour unchanged.
"""
from harbor.environments.docker import COMPOSE_NO_NETWORK_PATH
from harbor.environments.docker.docker import DockerEnvironment
from harbor.models.environment_type import EnvironmentType  # noqa: F401  (type() stays DOCKER)
from harbor.models.task.config import NetworkMode


class StaticNoNetworkDocker(DockerEnvironment):
    def __init__(self, *args, network_policy=None, phase_network_policies=None,
                 extra_docker_compose=None, **kwargs):
        phases = tuple(phase_network_policies or ())
        policies = [p for p in [network_policy, *phases] if p is not None]
        self._static_no_network = bool(policies) and all(
            p.network_mode == NetworkMode.NO_NETWORK for p in policies)
        extra = list(extra_docker_compose or [])
        if self._static_no_network:
            extra.append(COMPOSE_NO_NETWORK_PATH)
        super().__init__(*args, network_policy=network_policy,
                         phase_network_policies=phase_network_policies,
                         extra_docker_compose=extra, **kwargs)
        if self._static_no_network:
            self._enable_egress_control = False

    @property
    def capabilities(self):
        caps = super().capabilities
        return caps.model_copy(update={'disable_internet': True}) if self._static_no_network else caps

    async def _apply_network_policy(self, network_policy):
        if self._static_no_network and network_policy.network_mode == NetworkMode.NO_NETWORK:
            return  # already enforced: the service has no network attached
        return await super()._apply_network_policy(network_policy)
