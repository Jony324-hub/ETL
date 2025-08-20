# etl

## How to run the ETL pipeline

1. For production purposes, just run `run.sh config/<path_to_directory_of_configs>`
2. For testing a specific config file, run `python run.py config/<path_to_config_file>`
3. To run just the fetcher, run `python run.py --fetcher-only config/<path_to_config_file>`
4. For testing a specific file just to ouput the data, run `python tests/test_file_parser.py file_name config/<path_to_config_file>` e.g. `python tests/test_file_parser.py tests/SiteRx\ Middleware\ Compass\ Reporting_vFinal_4.9.24.xlsx config/test/test_multiple_sheets.yaml`
