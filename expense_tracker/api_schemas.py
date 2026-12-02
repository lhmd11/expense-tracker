from pydantic import BaseModel, Field, field_validator


class ExpenseCreate(BaseModel):
    description: str = Field(min_length=1)
    category: str = Field(min_length=1)
    amount: float = Field(gt=0)
    
    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError("Description cannot be empty.")
        return cleaned_value
    @field_validator("category")
    @classmethod
    def validate_category(cls, value):
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError("Category cannot be empty.")
        return cleaned_value

class ExpenseUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=1)
    category: str | None = Field(default=None, min_length=1)
    amount: float | None = Field(default=None, gt=0)

    @field_validator("description", "category", mode="before")
    @classmethod
    def validate_text_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null.")

        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("This field cannot be empty.")

        return cleaned_value

    @field_validator("amount", mode="before")
    @classmethod
    def validate_amount(cls, value):
        if value is None:
            raise ValueError("Amount cannot be null.")

        return value
class ExpenseResponse(BaseModel):
    id: int
    description: str
    category: str
    amount: float


class ExpenseListResponse(BaseModel):
    items: list[ExpenseResponse]
    total: int
    limit: int
    offset: int
    has_next: bool

class DeleteResponse(BaseModel):
    message: str