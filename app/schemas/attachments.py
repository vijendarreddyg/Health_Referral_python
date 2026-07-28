from pydantic import BaseModel, Field


class PresignUploadIn(BaseModel):
    fileName: str = Field(min_length=1, max_length=255)
    mimeType: str = Field(min_length=1, max_length=100)
    sizeBytes: int = Field(gt=0, le=10 * 1024 * 1024)


class ConfirmUploadIn(BaseModel):
    s3Key: str = Field(min_length=1, max_length=500)
    fileName: str = Field(min_length=1, max_length=255)
    mimeType: str = Field(min_length=1, max_length=100)
    fileSizeKb: int = Field(gt=0)

