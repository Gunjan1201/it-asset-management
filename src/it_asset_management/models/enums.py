from enum import StrEnum


class AssetCategory(StrEnum):
    LAPTOP = "laptop"
    DESKTOP = "desktop"
    MONITOR = "monitor"
    MOBILE = "mobile"
    PRINTER = "printer"
    NETWORK = "network"
    ACCESSORY = "accessory"
    OTHER = "other"


class AssetStatus(StrEnum):
    AVAILABLE = "available"
    ASSIGNED = "assigned"
    UNDER_REPAIR = "under_repair"
    RETIRED = "retired"
    DISPOSED = "disposed"
