import typer
import yaml
import logging
import sys
from file_parsers import get_parser_for_file


logging.getLogger("pyexcel").setLevel(logging.INFO)
logging.getLogger("lml.plugin").propagate = False

logging.getLogger("lml").propagate = False
logging.getLogger("pyexcel").propagate = False
logging.getLogger("pyexcel_io").propagate = False

# log = logging.getLogger("xls_parser")
# logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stderr)])


def test_file_parser(file_name, config_file_name):
    config = yaml.safe_load(open(config_file_name))
    parser_params = config.get("fetcher").get("params", {}).get("parser", {})
    for line in get_parser_for_file(file_name, parser_params).parse(file_name):
        print(line)


if __name__ == "__main__":
    typer.run(test_file_parser)
