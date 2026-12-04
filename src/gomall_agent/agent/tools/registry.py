# function registry
import importlib
import pkgutil
from types import ModuleType

from gomall_agent.agent.models.chat_tool import ChatTool

registered_tools: dict[str, ChatTool] = {}


def register_func(package: str | ModuleType) -> None:
    """
    递归导入指定包下的所有子模块，以触发 @tool 装饰器注册。
    """
    if isinstance(package, str):
        package = importlib.import_module(package)

    if not hasattr(package, "__path__"):
        return

    for module_info in pkgutil.walk_packages(
            path=package.__path__,
            prefix=f"{package.__name__}.",
    ):
        # 跳过测试文件或私有模块
        leaf_name = module_info.name.rsplit(".", maxsplit=1)[-1]
        if leaf_name.startswith("_") or leaf_name.startswith("test_"):
            continue

        importlib.import_module(module_info.name)
