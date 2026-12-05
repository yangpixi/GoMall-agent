from pathlib import Path

import yaml
from pydantic import BaseModel, ValidationError

from gomall_agent.exceptions import MissingConfigError, ConfigValidationError


class AgentConfig(BaseModel):
    base_url: str
    model: str
    stream: bool = True
    reasoning_effort: str

class ServerConfig(BaseModel):
    grpc_port: int

class Config(BaseModel):
    agent: AgentConfig
    server: ServerConfig

def _load_config(path: str) -> Config:
    with Path(path).open("r", encoding="utf-8") as f:
        c = yaml.safe_load(f)
    try:
        return Config.model_validate(c)
    except ValidationError as e:
        raise ConfigValidationError("configs/config.yaml") from e

config = _load_config("configs/config.yaml")