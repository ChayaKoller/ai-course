def calculator(a: float, b: float, operation: str) -> str:
    """Basic arithmetic on two numbers: add, subtract, multiply or divide.

    Args:
        a: First number
        b: Second number
        operation: One of: add, subtract, multiply, divide
    """
    if operation == "add":
        return str(a + b)
    if operation == "subtract":
        return str(a - b)
    if operation == "multiply":
        return str(a * b)
    if operation == "divide":
        if b == 0:
            return "Error: division by zero"
        return str(a / b)
    return f"Error: unknown operation '{operation}'"


def percentage(percent: float, total: float) -> str:
    """Calculate how much is `percent` percent of `total`.

    Args:
        percent: The percent, e.g. 20 for 20%
        total: The whole amount
    """
    return str(percent / 100 * total)


def power(base: float, exponent: float) -> str:
    """Raise `base` to the power of `exponent`.

    Args:
        base: The base number
        exponent: The exponent
    """
    return str(base ** exponent)


if __name__ == "__main__":
    print(calculator(7, 3, "multiply"))  # 21
    print(percentage(20, 150))           # 30.0
    print(power(2, 10))                  # 1024
