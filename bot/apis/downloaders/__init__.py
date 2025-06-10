from pydantic import BaseModel


class MediasDownloaded(BaseModel):
    TITLE: str | None = None
    CAPTION: str | None = None
    RESULT: bool | None = None
    MEDIAS: list[str | bytes | None] = []


