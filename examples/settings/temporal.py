from __future__ import annotations

import os

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from temporalio.service import TLSConfig


class TemporalSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TEMPORAL_")

    target: str = Field(
        "localhost:7233",
        description="Host:Port of the Temporal Server.",
        examples=["localhost:7233", "mlops-imagen-maple-dev-apne2.na.nexon.com:7233"],
    )

    namespace: str = Field(
        "default",
        description="Temporal namespace for workflow execution",
        examples=["default"],
    )

    # TLS settings
    tls_enabled: bool = Field(
        False,
        description=(
            "Enable TLS when connecting to Temporal server. "
            "공인 CA 인증서(예: *.na.nexon.com)를 사용하는 경우 추가 인증서 설정이 필요 없습니다. "
            "경로가 지정되지 않으면 시스템 신뢰 스토어를 사용합니다."
        ),
        examples=[False, True],
    )
    tls_server_name: str | None = Field(
        None,
        description=(
            "Override TLS server name (SNI). Leave empty to infer from target. "
            "일반적으로 공인 도메인으로 접속 시 설정할 필요가 없습니다. "
            "대상 호스트와 인증서의 CN/SAN이 불일치할 때만 설정하세요."
        ),
        examples=["", "mlops-imagen-maple-dev-apne2.na.nexon.com"],
    )
    tls_server_root_ca_path: str | None = Field(
        None,
        description=(
            "Path to server root CA certificate (PEM). "
            "사설 CA 환경에서만 필요합니다. 공인 CA라면 비워두세요(시스템 신뢰 스토어 사용)."
        ),
        examples=["", "/var/run/secrets/tls/ca.crt"],
    )
    tls_client_cert_path: str | None = Field(
        None,
        description=(
            "Path to client certificate for mTLS (PEM). 일반적으로 불필요하며, mTLS가 요구될 때만 설정합니다."
        ),
        examples=["", "/var/run/secrets/tls/tls.crt"],
    )
    tls_client_key_path: str | None = Field(
        None,
        description=(
            "Path to client private key for mTLS (PEM). 일반적으로 불필요하며, mTLS가 요구될 때만 설정합니다."
        ),
        examples=["", "/var/run/secrets/tls/tls.key"],
    )
    rpc_timeout: float = Field(
        10.0,
        description="RPC timeout for Temporal client in seconds.",
        examples=[10.0, 2.0],
    )

    def build_tls_config(self) -> bool | TLSConfig:
        """Return TLS configuration for Temporal client.

        - False: TLS disabled
        - True: TLS enabled with system defaults (no explicit certs). 공인 CA 환경에서는 이 경로로 동작합니다.
        - TLSConfig: TLS enabled with provided certs/keys or explicit domain (SNI)
        """
        if not self.tls_enabled:
            return False

        server_root_ca_cert = None
        client_cert = None
        client_private_key = None

        if self.tls_server_root_ca_path and os.path.isfile(self.tls_server_root_ca_path):
            with open(self.tls_server_root_ca_path, "rb") as f:
                server_root_ca_cert = f.read()

        if (
            self.tls_client_cert_path
            and self.tls_client_key_path
            and os.path.isfile(self.tls_client_cert_path)
            and os.path.isfile(self.tls_client_key_path)
        ):
            with open(self.tls_client_cert_path, "rb") as f:
                client_cert = f.read()
            with open(self.tls_client_key_path, "rb") as f:
                client_private_key = f.read()

        # Derive SNI domain: explicit override or hostname from target
        target_host = (self.target or "").split(":", 1)[0]
        sni_domain = self.tls_server_name or (target_host if target_host else None)

        # If any explicit material is provided OR we have an SNI domain, build TLSConfig
        # so we can pass domain (SNI) even with public CA.
        if server_root_ca_cert or client_cert or client_private_key or sni_domain:
            return TLSConfig(
                server_root_ca_cert=server_root_ca_cert,
                client_cert=client_cert,
                client_private_key=client_private_key,
                domain=sni_domain,
            )

        return True
