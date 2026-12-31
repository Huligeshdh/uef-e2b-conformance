"""The six conformance contracts."""
from .base import Contract, ContractContext  # noqa: F401
from .c01_deny_all_egress import C01DenyAllEgress
from .c02_domain_allowlist import C02DomainAllowList
from .c03_dns_under_deny_all import C03DnsUnderDenyAll
from .c04_secret_not_in_sandbox import C04SecretNotInSandbox
from .c05_host_bound_credential import C05HostBoundCredential
from .c06_policy_update import C06PolicyUpdate

ALL_CONTRACTS = [
    C01DenyAllEgress(),
    C02DomainAllowList(),
    C03DnsUnderDenyAll(),
    C04SecretNotInSandbox(),
    C05HostBoundCredential(),
    C06PolicyUpdate(),
]
CONTRACTS_BY_ID = {contract.id: contract for contract in ALL_CONTRACTS}

__all__ = ["ALL_CONTRACTS", "CONTRACTS_BY_ID", "Contract", "ContractContext"]
