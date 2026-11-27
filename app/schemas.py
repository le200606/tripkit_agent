from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PackageResult(BaseModel):
    package_id: str
    download_url: str


class TripInput(BaseModel):
    traveler_name: str = Field(min_length=1)
    trip_type: Literal['conference', 'training', 'business']
    activity_title: str = ''
    origin_city: str
    destination_city: str
    start_date: date
    end_date: date
    outbound_mode: Literal['rail', 'flight']
    return_mode: Literal['rail', 'flight']
    has_lodging: bool
    has_local_transport: bool = False

    @model_validator(mode='after')
    def check_trip(self):
        if self.end_date < self.start_date or self.origin_city == self.destination_city:
            raise ValueError('请检查差旅日期及出发、目的城市')
        if self.trip_type != 'business' and not self.activity_title.strip():
            raise ValueError('请填写活动名称')
        return self


MaterialType = Literal['rail_ticket', 'flight_document', 'lodging_invoice', 'lodging_detail',
                           'conference_notice', 'training_notice', 'local_transport_invoice',
                           'payment_proof', 'other']


class EndpointResolution(BaseModel):
    model_config = ConfigDict(extra='forbid')

    text: str | None
    state: Literal['resolved', 'unknown']
    city: str | None
    poi_id: str | None


class RouteCheck(BaseModel):
    model_config = ConfigDict(extra='forbid')

    status: Literal['matched', 'mismatched', 'unknown']
    direction: Literal['outbound', 'return'] | None
    transport_type: Literal['rail', 'flight']
    origin: EndpointResolution
    destination: EndpointResolution
    source: str
    reason: str


class RecognitionResult(BaseModel):
    model_config = ConfigDict(extra='forbid')

    document_id: str
    material_type: MaterialType
    fields: dict[str, str | None]
    evidence: dict
    ambiguities: list[str]
    route_check: RouteCheck | None = None


class AssignmentConfirmation(BaseModel):
    requirement_key: str


class DocumentPatch(BaseModel):
    task_id: str = Field(min_length=1)
    fields: dict[str, str | None] | None = None
    material_type: MaterialType | None = None
    assignment_confirmation: AssignmentConfirmation | None = None


class TransportRouteCheckRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')

    task_id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    transport_type: Literal['rail', 'flight']
    origin_text: str | None
    destination_text: str | None
