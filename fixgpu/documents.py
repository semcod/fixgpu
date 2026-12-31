"""Typed structures of the report documents.

The JSON Schemas in ``fixgpu/schemas`` describe the same documents.
"""

from typing import Optional, TypedDict


class _Metrics(TypedDict):
    source: str
    local_id: str
    pci_address: Optional[str]
    vram_total_bytes: Optional[int]
    vram_used_bytes: Optional[int]
    busy_percent: Optional[float]
    temperature_c: Optional[float]
    power_w: Optional[float]


class Device(_Metrics, total=False):
    """One row per source; NVIDIA rows have model and driver, DRM rows the IDs."""

    model: str
    driver: str
    vendor: str
    device: Optional[str]


class SourceStatus(TypedDict):
    nvidia: str
    drm: str


class RenderAccess(TypedDict):
    status: str
    visible: Optional[int]
    read_write_permitted: Optional[int]


class Snapshot(TypedDict):
    schema: str
    observed_utc: str
    status: str
    source_status: SourceStatus
    devices: list[Device]
    device_rows_may_overlap: bool
    backend_tools: dict[str, str]
    render_access: RenderAccess
    cpu_psi_some_avg10: Optional[float]
    authority: bool
    production_gate: str


class _Finding(TypedDict):
    code: str
    classification: str


class Finding(_Finding, total=False):
    source: str
    local_id: str


class Review(TypedDict):
    schema: str
    findings: list[Finding]
    no_automatic_action: bool
    qualification: str
    authority: bool


class Sample(Snapshot):
    review: Review


class Observation(TypedDict):
    schema: str
    status: str
    samples: list[Sample]
    execution_authority: bool
    production_gate: str
    causality: str
    note: str
