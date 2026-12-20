from pydantic import BaseModel, ConfigDict, Field, model_validator

class DTO(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    @model_validator(mode="after")
    def reject_null_for_required_patch_fields(self):
        required = {"title", "name", "username", "email", "position", "duration", "release_type"}
        if any(getattr(self, field) is None for field in self.model_fields_set & required):
            raise ValueError("Обязательные поля не могут быть null")
        return self

class Register(DTO):
    username: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=6)
    nickname: str = Field(min_length=1, max_length=50)
    avatar_url: str | None = None
    description: str | None = None

class Login(DTO):
    login: str
    password: str

class ProfileUpdate(DTO):
    username: str | None = None
    email: str | None = None
    password: str | None = Field(default=None, min_length=6)
    nickname: str | None = None
    avatar_url: str | None = None
    description: str | None = None

class ArtistCreate(DTO):
    artist_name: str = Field(min_length=1)
    bio: str | None = None
    cover_url: str | None = None

class ArtistUpdate(DTO):
    artist_name: str | None = None
    bio: str | None = None
    cover_url: str | None = None

class ReleaseCreate(DTO):
    artist_id: int
    title: str = Field(min_length=1)
    release_type: str = Field(pattern="^(Album|EP|Single)$")
    description: str | None = None
    cover_url: str | None = None

class ReleaseUpdate(DTO):
    title: str | None = None
    release_type: str | None = Field(default=None, pattern="^(Album|EP|Single)$")
    description: str | None = None
    cover_url: str | None = None

class TrackCreate(DTO):
    release_id: int
    title: str = Field(min_length=1)
    audio_url: str = Field(min_length=1)
    position: int = Field(ge=1)
    duration: int = Field(gt=0)
    cover_url: str | None = None

class TrackUpdate(DTO):
    title: str | None = None
    audio_url: str | None = None
    position: int | None = Field(default=None, ge=1)
    duration: int | None = Field(default=None, gt=0)
    cover_url: str | None = None

class GenreCreate(DTO):
    name: str = Field(min_length=1)
    description: str | None = None

class GenreUpdate(DTO):
    name: str | None = None
    description: str | None = None

class PlaylistCreate(DTO):
    name: str = Field(min_length=1)
    description: str | None = None
    cover_url: str | None = None
    is_public: bool = False

class PlaylistUpdate(DTO):
    name: str | None = None
    description: str | None = None
    cover_url: str | None = None
    is_public: bool | None = None

class CommentCreate(DTO):
    text: str = Field(min_length=1)

class ListenCreate(DTO):
    listened_seconds: int = Field(ge=0)

class AdminCreate(DTO):
    email: str
    password: str = Field(min_length=6)
    name: str
    can_create_admins: bool = False

class AdminUpdate(DTO):
    email: str | None = None
    password: str | None = Field(default=None, min_length=6)
    name: str | None = None
    can_create_admins: bool | None = None
