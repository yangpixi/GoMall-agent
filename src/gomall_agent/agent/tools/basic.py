from gomall_agent.agent.utils.decorator import tool


@tool
def add_num(num1: int, num2: int) -> int:
    """
    计算两数之和
    :param num1: 第一个数字
    :param num2: 第二个数字
    :return: 两数之和
    """
    return num1 + num2


@tool
def multiple_num(num1: int, num2: int) -> int:
    """
    计算两数之积
    :param num1: 第一个数字
    :param num2: 第二个数字
    :return: 两数之积
    """
    return num1 * num2