def str_to_bool(value: str) -> bool:
    true_values = {"1", "YES", "yes", "TRUE", "True"}
    false_values = {"0", "NO", "no", "FALSE", "False"}
    if value in true_values:
        return True
    elif value in false_values or value == "":
        return False
    else:
        raise ValueError(f"Invalid boolean value: {value}")
