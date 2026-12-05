from sys import path_hooks


class GoMallAgentError(Exception):
    """基类异常"""
    pass

# Config Error
class ConfigError(GoMallAgentError):
    """配置异常"""

class MissingConfigError(ConfigError):
    def __init__(self, item: str):
        self.item = item
        message = f"missing configuration item: {item}"
        super().__init__(message)

class ConfigValidationError(ConfigError):
    def __init__(self, path: str):
        self.path = path
        super().__init__(f"config validation error, config path: {path}")