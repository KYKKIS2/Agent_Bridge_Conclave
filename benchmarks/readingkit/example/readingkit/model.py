from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Reading:
    id: str
    timestamp: datetime
    value: Optional[float]
    quality: str
