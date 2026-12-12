# src\combat\domain\model\XPObject.py
from dataclasses import dataclass

@dataclass
class XPObject:
    xp_object_id: int
    xp_value: int
    x: float = 0.0
    y: float = 0.0
    is_collected: bool = False

    def __post_init__(self) -> None:
        if self.xp_value <= 0:
            raise ValueError("xp_value must be greater than 0.")
    
    def collect(self) -> None:
        if self.is_collected:
            raise ValueError("XPObject has already been collected.")
        self.is_collected = True