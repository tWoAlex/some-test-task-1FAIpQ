from pydantic import Field
from pydantic_settings import BaseSettings


class Config(BaseSettings):
    """ Параметры приложения """

    sqlite_path: str = Field(default=':memory:')


config = Config()
