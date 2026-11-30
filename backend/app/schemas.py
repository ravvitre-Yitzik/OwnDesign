"""Request schemas. Geometry is the canonical 2D plan: centimetres, origin top-left, y down."""

import math
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Annotated, Literal
from uuid import UUID

from app.catalog import MATERIALS_BY_ID, STYLE_IDS
from pydantic import AwareDatetime, BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator, model_validator

MAX_COORD_CM = 100_000  # 1 km: far beyond any residential plan
MAX_ITEMS = 1000

Id = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,40}$")]
Cm = Annotated[float, Field(ge=-MAX_COORD_CM, le=MAX_COORD_CM, allow_inf_nan=False)]
Size = Annotated[float, Field(gt=0, le=MAX_COORD_CM, allow_inf_nan=False)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Ellipse(Strict):
    # Full interior diameters in centimetres.
    cx: Cm
    cy: Cm
    width: Size
    length: Size
    rotation: Annotated[float, Field(ge=-360, le=360, allow_inf_nan=False)] = 0


class RoomLayout(Strict):
    shape: Literal["ellipse", "rectangle", "hexagon", "chamfer", "notch"]
    width: Size
    length: Size
    rotation: Annotated[float, Field(ge=-360, le=360, allow_inf_nan=False)]
    points: Annotated[list[tuple[Cm, Cm]], Field(min_length=3, max_length=2048)]

    @model_validator(mode="after")
    def _valid_outline(self):
        from shapely.geometry import Polygon
        polygon = Polygon(self.points)
        if not polygon.is_valid or polygon.area <= 0.01:
            raise ValueError("Layout must be a simple closed outline")
        return self


class Room(Strict):
    layout: RoomLayout | None = None
    ellipse: Ellipse | None = None
    id: Id
    name: Name
    type: Annotated[str, StringConstraints(max_length=30)]
    # Optional floor polygon in plan cm (imported rooms). Without it the room's area comes from its walls.
    outline: Annotated[list[Annotated[list[Cm], Field(min_length=2, max_length=2)]], Field(min_length=3, max_length=200)] | None = None


class Wall(Strict):
    id: Id
    x1: Cm
    y1: Cm
    x2: Cm
    y2: Cm
    thickness: Annotated[float, Field(gt=0, le=100, allow_inf_nan=False)]
    kind: Literal["exterior", "partition"]
    roomId: Id | None = None

    @property
    def length(self) -> float:
        return math.hypot(self.x2 - self.x1, self.y2 - self.y1)

    @model_validator(mode="after")
    def _non_zero_length(self):
        if self.length < 1:
            raise ValueError("wall must be at least 1 cm long")
        return self


class Opening(Strict):
    id: Id
    wallId: Id
    type: Literal["door", "window", "sliding", "passage"]
    offset: Annotated[float, Field(ge=0, le=MAX_COORD_CM, allow_inf_nan=False)]  # from wall start to opening start
    width: Size


class Furniture(Strict):
    dimension_source: Literal["measured", "catalog"] | None = None
    id: Id
    type: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_-]{1,40}$")]
    x: Cm
    y: Cm
    w: Size
    d: Size
    rotation: Annotated[float, Field(ge=-360, le=360, allow_inf_nan=False)]


class Geometry(Strict):
    schema_version: Literal[1] = Field(alias="schema")
    units: Literal["cm"]
    rooms: Annotated[list[Room], Field(max_length=100)]
    walls: Annotated[list[Wall], Field(max_length=MAX_ITEMS)]
    openings: Annotated[list[Opening], Field(max_length=MAX_ITEMS)]
    furniture: Annotated[list[Furniture], Field(max_length=MAX_ITEMS)]

    @model_validator(mode="after")
    def _references_are_consistent(self):
        for items in (self.rooms, self.walls, self.openings, self.furniture):
            ids = [item.id for item in items]
            if len(ids) != len(set(ids)):
                raise ValueError("duplicate id")
        room_ids = {room.id for room in self.rooms}
        walls = {wall.id: wall for wall in self.walls}
        for wall in self.walls:
            if wall.roomId is not None and wall.roomId not in room_ids:
                raise ValueError(f"wall {wall.id} references unknown room")
        for opening in self.openings:
            wall = walls.get(opening.wallId)
            if wall is None:
                raise ValueError(f"opening {opening.id} references unknown wall")
            if opening.offset + opening.width > wall.length + 0.01:
                raise ValueError(f"opening {opening.id} does not fit in its wall")
        return self


class StudioCreate(Strict):
    name: Name


class InviteCreate(Strict):
    client_email: EmailStr
    client_name: Name


class ProjectCreate(Strict):
    studio_id: UUID | None = None
    name: Name
    property_type: Literal["existing", "new_build"]


class CompareBody(Strict):
    version_a_id: UUID  # baseline
    version_b_id: UUID  # compared against the baseline


class VersionCreate(Strict):
    label: Annotated[str, StringConstraints(strip_whitespace=True, max_length=80)] = ""
    geometry: Geometry


MAX_QUESTION_CHARS = 2000
MAX_TURN_CHARS = 8000
MAX_HISTORY_TURNS = 10


class Turn(Strict):
    role: Literal["user", "assistant"]
    content: Annotated[str, StringConstraints(min_length=1, max_length=MAX_TURN_CHARS)]


class AdvisorAsk(Strict):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_QUESTION_CHARS)]
    history: Annotated[list[Turn], Field(max_length=MAX_HISTORY_TURNS)] = []


Text = Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)]
Hex = Annotated[str, StringConstraints(pattern=r"^#[0-9a-fA-F]{6}$")]
Money = Annotated[int, Field(ge=0, le=100_000_000)]


class Brief(Strict):
    """The design brief (PRD FR-04): style, colours, budget, household, needs, constraints, existing items."""

    styles: Annotated[list[str], Field(max_length=5)] = []
    colors: Annotated[list[Hex], Field(max_length=8)] = []
    budget_min: Money | None = None
    budget_max: Money | None = None
    currency: Literal["USD", "EUR", "GBP", "ILS"] = "USD"
    adults: Annotated[int, Field(ge=0, le=20)] = 1
    children: Annotated[int, Field(ge=0, le=20)] = 0
    pets: bool = False
    lifestyle: Text = ""
    needs: Text = ""
    constraints: Text = ""
    existing_items: Text = ""

    @model_validator(mode="after")
    def _consistent(self):
        unknown = [style for style in self.styles if style not in STYLE_IDS]
        if unknown or len(set(self.styles)) != len(self.styles):
            raise ValueError("styles must be distinct and from the catalog")
        if len(set(self.colors)) != len(self.colors):
            raise ValueError("colors must be distinct")
        if self.budget_min is not None and self.budget_max is not None and self.budget_min > self.budget_max:
            raise ValueError("budget_min must not exceed budget_max")
        return self


class FinishSelection(Strict):
    room_id: Id
    surface: Literal["floor", "walls", "ceiling", "cabinets"]
    material_id: Annotated[str, StringConstraints(pattern=r"^[a-z0-9-]{1,40}$")]

    @model_validator(mode="after")
    def _material_fits_surface(self):
        material = MATERIALS_BY_ID.get(self.material_id)
        if material is None or self.surface not in material["surfaces"]:
            raise ValueError("unknown material, or it cannot be applied to this surface")
        return self


class FinishesBody(Strict):
    selections: Annotated[list[FinishSelection], Field(max_length=400)]

    @model_validator(mode="after")
    def _one_per_surface(self):
        keys = [(item.room_id, item.surface) for item in self.selections]
        if len(keys) != len(set(keys)):
            raise ValueError("one material per room surface")
        return self


class BudgetItem(Strict):
    kind: Literal["furniture", "finish", "custom"]
    ref: Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_|-]{1,60}$")] | None = None
    label: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
    qty: Annotated[float, Field(ge=0, le=100_000, allow_inf_nan=False)]
    unit: Literal["item", "m2"]
    unit_price: Money
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] = ""

    @model_validator(mode="after")
    def _consistent(self):
        if (self.kind == "custom") != (self.ref is None):
            raise ValueError("only custom lines have no ref")
        if self.kind == "furniture" and (self.unit != "item" or "|" in self.ref):
            raise ValueError("a furniture line counts items and refers to a furniture type")
        if self.kind == "finish":
            room, _, surface = self.ref.partition("|")
            if self.unit != "m2" or not room or surface not in ("floor", "walls", "ceiling", "cabinets"):
                raise ValueError("a finish line is in m2 and refers to roomId|surface")
        return self


class BudgetBody(Strict):
    items: Annotated[list[BudgetItem], Field(max_length=300)]

    @model_validator(mode="after")
    def _one_line_per_ref(self):
        keys = [(item.kind, item.ref) for item in self.items if item.ref is not None]
        if len(keys) != len(set(keys)):
            raise ValueError("one line per furniture type or room surface")
        return self


class MoodboardItem(Strict):
    kind: Literal["asset", "style", "material"]
    ref: Annotated[str, StringConstraints(min_length=1, max_length=40)]
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] = ""

    @model_validator(mode="after")
    def _ref_is_known(self):
        if self.kind == "style" and self.ref not in STYLE_IDS:
            raise ValueError("unknown style")
        if self.kind == "material" and self.ref not in MATERIALS_BY_ID:
            raise ValueError("unknown material")
        if self.kind == "asset":
            UUID(self.ref)  # an asset is referenced by its id; ownership is checked in the route
        return self


class TaskCreate(Strict):
    """A request from the studio to the client (PRD FR-13), e.g. "Measure the bedroom"."""

    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    details: Text = ""


class TaskUpdate(Strict):
    status: Literal["open", "done"]
    client_note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] = ""


class MoodboardBody(Strict):
    items: Annotated[list[MoodboardItem], Field(max_length=40)]

    @model_validator(mode="after")
    def _distinct(self):
        keys = [(item.kind, item.ref) for item in self.items]
        if len(keys) != len(set(keys)):
            raise ValueError("an item can appear once on the board")
        return self


class CutoutBody(Strict):
    """Exactly one prompt: a box (x1, y1, x2, y2) or a point (x, y), all values in 0..1 of the photo's size."""

    box: Annotated[list[float], Field(min_length=4, max_length=4)] | None = None
    point: Annotated[list[float], Field(min_length=2, max_length=2)] | None = None

    @model_validator(mode="after")
    def _one_prompt(self):
        if (self.box is None) == (self.point is None):
            raise ValueError("give exactly one of box or point")
        values = self.box if self.box is not None else self.point
        if any(not math.isfinite(v) or v < 0 or v > 1 for v in values):
            raise ValueError("coordinates must be between 0 and 1")
        if self.box is not None and (self.box[2] <= self.box[0] or self.box[3] <= self.box[1]):
            raise ValueError("the box must have a positive area")
        return self

# ---- walking paths -----------------------------------------------------------------------------------------------

MAX_PATH_POINTS = 600
Unit = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False, strict=True)]  # strict: no booleans or numeric strings
PathPoints = Annotated[list[tuple[Unit, Unit]], Field(min_length=2, max_length=MAX_PATH_POINTS)]


class WalkNoteCreate(Strict):
    x: Unit
    y: Unit
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=280)]

ROOM_ITEM_CATEGORIES = ("seating", "sleeping", "tables", "storage", "appliances", "electronics", "decor", "plants", "bathroom", "other")
Unit = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)]


class RoomItemEdit(Strict):
    """The fields a person can change on an item in the room list."""

    label: Label
    category: Literal[ROOM_ITEM_CATEGORIES]
    color_hex: Hex | None = None
    room_id: Id | None = None
    note: Note = ""


class RoomItemIn(RoomItemEdit):
    """An item to add: confirmed from a scan (with its photo, box and confidence) or typed by hand."""

    source: Literal["scan", "manual"] = "manual"
    asset_id: UUID | None = None
    confidence: Unit | None = None
    box: Annotated[list[Unit], Field(min_length=4, max_length=4)] | None = None

    @model_validator(mode="after")
    def _scan_fields(self):
        x, y, w, h = self.box or (0, 0, 1, 1)
        if w <= 0 or h <= 0 or x + w > 1.0001 or y + h > 1.0001:
            raise ValueError("box must be inside the photo and not empty")
        if self.source == "manual" and (self.asset_id or self.box or self.confidence is not None):
            raise ValueError("photo, box and confidence belong to scanned items only")
        return self


class RoomItemsBody(Strict):
    items: Annotated[list[RoomItemIn], Field(min_length=1, max_length=50)]

# ---- estimate (budget and shopping list) -------------------------------------------------------------------------

MAX_ESTIMATE_ITEMS = 200
EstimatePrice = Annotated[int, Field(strict=True, ge=0, le=100_000_000)]  # strict: no bools, no 1.5, no "5"


class EstimateItem(Strict):
    category: Literal["furniture", "finish", "lighting", "textile", "appliance", "other"]
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    room: Annotated[str, StringConstraints(strip_whitespace=True, max_length=60)] | None = None
    quantity: Decimal
    unit: Literal["unit", "m2", "m", "set"]
    unit_price: EstimatePrice
    source: Literal["synthetic", "user"] = "user"
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] | None = ""

    @field_validator("quantity", mode="before")
    @classmethod
    def _quantity_is_a_plain_number(cls, value):
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            raise ValueError("quantity must be a number")
        try:
            number = Decimal(str(value).strip())
        except InvalidOperation:
            raise ValueError("quantity must be a number") from None
        if not number.is_finite():
            raise ValueError("quantity must be a finite number")
        if not 0 < number <= 10000:
            raise ValueError("quantity must be above 0 and at most 10000")
        # range first: quantize raises InvalidOperation for huge values
        if number != number.quantize(Decimal("0.01")):
            raise ValueError("quantity can have at most 2 decimal places")
        return number

    @field_validator("room")
    @classmethod
    def _blank_room_is_none(cls, value):
        return value or None

    @field_validator("note")
    @classmethod
    def _no_note_is_empty(cls, value):
        return value or ""


class EstimateBody(Strict):
    currency: Literal["USD", "EUR", "GBP", "ILS"]
    items: Annotated[list[EstimateItem], Field(max_length=MAX_ESTIMATE_ITEMS)]
    # The updated_at the caller read. Sent (null = "no list yet"): refuse to overwrite another version.
    # Omitted: replace unconditionally.
    base_updated_at: AwareDatetime | None = None

    @field_validator("base_updated_at", mode="before")
    @classmethod
    def _base_is_an_iso_string(cls, value):
        # pydantic would also read numbers and bare dates as points in time
        if value is not None and not (isinstance(value, str) and "T" in value):
            raise ValueError("base_updated_at must be an ISO 8601 date and time")
        return value

    @field_validator("base_updated_at")
    @classmethod
    def _base_in_utc(cls, value):
        # the database rejects some offsets that are valid ISO 8601, so it always gets UTC
        try:
            return value.astimezone(timezone.utc) if value else None
        except OverflowError:
            raise ValueError("base_updated_at is out of range") from None
