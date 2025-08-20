from dumpers.dumper import Dumper
from dumpers.postgres_dumper import PostgresDumper


def get_dumper(name: str, dumper_name: str, params: dict) -> Dumper:
    if dumper_name == "postgres":
        return PostgresDumper(name, params)
    else:
        raise ValueError(f"Dumper not recognized: {dumper_name}")
