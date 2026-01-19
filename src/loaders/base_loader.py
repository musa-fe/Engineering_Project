from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any


class BaseLoader(ABC):
    
    @abstractmethod
    def load(self, df: pd.DataFrame, table_name: str, schema: Dict[str, Any]) -> None:
        pass