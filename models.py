from pydantic import BaseModel
from typing import Dict

class NewPUResultSchema(BaseModel):
    # Polling Unit Details
    pu_id: str # ward: str tp ward_id: int
    ward_id: int  # changed from ward: str
    lga_id: int
    pu_number: str
    pu_name: str
    description: str = "No description"
    lat: str = "0.0"
    long: str = "0.0"
    entered_by: str = " "
    date_entered: str = "CURRENT_TIMESTAMP"
    user_ip_address: str = "192.168.1.101"

    # Party Scores (e.g., {"PDP": 150, "APC": 120})
    party_scores: Dict[str, int]