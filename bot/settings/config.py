import re
import os
from typing import Any
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import (
    SecretStr,
    ValidationInfo,
    PostgresDsn,
    RedisDsn,
    Field,
    field_validator,
    model_validator,
)


__all__ = ['settings']
__ROOT_PATH__ = Path(__file__).parent.parent.parent  # /movie-finder-telegrambot/


class _Settings(BaseSettings):
    
    model_config = SettingsConfigDict(env_file=fr'{__ROOT_PATH__}/.env', env_file_encoding='utf-8', extra='ignore')
    
    # region Bot Config
    SESSION_NAME: SecretStr
    SESSION_PATH: SecretStr
    API_ID: int
    API_HASH: SecretStr
    BOT_TOKEN: SecretStr
    DEFAULT_ADMINS_USER_ID: list[int]
    CREATOR_USER_ID: int
    DEFAULT_SUPPORT_CHANNEL_URL: str
    MEDIA_CHANNEL: int
    DEFAULT_FILE_SIZE_MB: int
    TEXT_MAX_LENGTH: int
    MEDIA_PATH: SecretStr
    DOWNLOAD_MOVIES_API_URL: SecretStr
    
    # endregion

    # region Db and Cache
    
    POSTGRESQL_DSN: PostgresDsn
    REDIS_DSN: RedisDsn 
    
    # endregion

    # region instagram
    INSTAGRAM_USERNAME: SecretStr | None = None
    INSTAGRAM_PASSWORD: SecretStr | None = None
    INSTAGRAMV1_API_KEY: SecretStr | None = None
    PROXYS: Any = None
    # Bad Caption example: BmW or Benz, Turk is, ...
    BAD_CAPTION_STARTS_WITH: str

    # endregion

    # region OpenAi SDK

    OPENAI_MODEL: str
    OPENAI_MODEL_CHEAP: str
    OPENAI_API_KEY: SecretStr
    OPENAI_NOT_FOUND: str = Field(default="None")
    OPENAI_PROMPT_FIND_MOVIE: str
    OPENAI_PROMPT_MOVIE_INFO: str
    
    # endregion
    
    # region Gemini
    GEMINI_MODEL: str
    GEMINI_API_KEY: SecretStr
    GEMINI_WORDS_LIMIT_NUM: int = Field(default=12)
    GEMINI_NOT_FOUND: str = Field(default='None')
    GEMINI_IR_MOVIE: str = Field(default="IR")
    GEMINI_TR_MOVIE: str = Field(default="TR")
    GEMINI_PORN: str = Field(default="PH")
    GEMINI_GAME: str = Field(default="GM")
    GEMINI_DOWNLOAD_REQ: str = Field(default="DR")
    GEMINI_THANKS_REQ: str = Field(default="THX")
    GEMINI_BAD_FIND: str = Field(default="BF")
    GEMINI_FINE_RESPONSE: str = Field(default="FI")
    GEMINI_SUGGESTION_MODE_STARTED_WITH: str = Field(default="Xxxx: ")
    GEMINI_ABOUT_PROBABILITY_MODE_STARTED_WITH: str = Field(default="Tttt: ")
    GEMINI_MEDIA_PROBABILITY_MODE_STARTED_WITH: str = Field(default="Vvvv: ")
    GEMINI_PROMPT_FIND_MOVIE_WITH_VIDEO: str
    GEMINI_PROMPT_FIND_MOVIE_WITH_PHOTO: str
    GEMINI_PROMPT_FIND_MOVIE_MORE_12_WORD: str
    GEMINI_PROMPT_FIND_MOVIE_LESS_12_WORD: str
    GEMINI_PROMPT_FIND_MOVIE_LESS_12_WORD_ROUND2: str
    GEMINI_PROMPT_MOVIE_INFO: str
    GEMINI_PROMPT_FIND_MOVIE_WITH_CAPTION: str

    # endregion
    
    # region Other Settings
    
    TMDB_COOKIE_FILE_PATH: SecretStr | None = None
    
    # endregion
    
    # region validators
    
    @field_validator('TMDB_COOKIE_FILE_PATH')
    def validate_tmdb_cookie_file_path(cls, v: SecretStr | None) -> SecretStr | None:
        
        if v is not None:
            if not os.path.isfile(v.get_secret_value()):
                raise ValueError(f"TMDB_COOKIE_FILE_PATH '{v.get_secret_value()}' is not a valid file path.")

            if not v.get_secret_value().endswith('.json'):
                raise ValueError(f"TMDB_COOKIE_FILE_PATH '{v.get_secret_value()}' must be a .json file.")
            
        return v
    
    @field_validator('SESSION_PATH', 'MEDIA_PATH')
    def validate_session_path(cls, v: SecretStr) -> SecretStr:
        
        if not os.path.isdir(v.get_secret_value()):
            os.makedirs(v.get_secret_value(), exist_ok=True)
        
        return v
    
    @field_validator(
        'OPENAI_PROMPT_FIND_MOVIE',
        "GEMINI_PROMPT_FIND_MOVIE_MORE_12_WORD",
        "GEMINI_PROMPT_FIND_MOVIE_LESS_12_WORD",
        "GEMINI_PROMPT_FIND_MOVIE_LESS_12_WORD_ROUND2",
        "GEMINI_PROMPT_FIND_MOVIE_WITH_CAPTION",
    ) 
    def validate_prompts_with_text_kwarg(cls, v: str, info: ValidationInfo) -> str:
        
        if '{text}' not in v:
            raise ValueError(f'{info.field_name} must be "text" kwarg')
        return v
    
    @field_validator(
        'OPENAI_PROMPT_MOVIE_INFO',
        'GEMINI_PROMPT_MOVIE_INFO',
    )
    def validate_prompts_with_movie_name_kwarg(cls, v: str, info: ValidationInfo) -> str:
        if '{movie_name}' not in v:
            raise ValueError(f'{info.field_name} must be "movie_name" kwarg')
        return v
    
    @model_validator(mode='after')
    def replace_all_env_vars(self) -> '_Settings':
        """
        Replaces all {$variable} placeholders in all string fields with their actual values.
        Example: "Hello {$USER_NAME}" -> "Hello John" if USER_NAME="John"
        """
        
        # Get all string fields
        str_fields = [f for f, v in self.__dict__.items() if isinstance(v, str)]
        
        for field in str_fields:
            value = getattr(self, field)
            
            # Find all {$variable} patterns
            matches = re.findall(r'\{\$([A-Z_]+)\}', value)
            
            for var_name in matches:
                # If variable exists in Settings, replace it
                if hasattr(self, var_name):
                    var_value = getattr(self, var_name)
                    if isinstance(var_value, str):
                        setattr(self, field, getattr(self, field).replace(f'{{${var_name}}}', var_value))
        
        return self
    
    # endregion


settings = _Settings()
