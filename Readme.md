# Usage
    usage: python main.py [-h] --users USERS [USERS ...] [--min-price MIN_PRICE] [-o OUTPUT]

    options:
    -h, --help            show this help message and exit
    --users USERS [USERS ...]
                            Space-separated list of usernames whose inventory should be collected
    --min-price MIN_PRICE
                            Minimum card price to use as a filter
    -o OUTPUT, --output OUTPUT
                            Filepath to write the resulting json output to

# Troubleshooting
Make sure that you have installed the requirements.

If you are receiving an error, try setting `headless=False` in the code, so you can see exactly where the navigation fails.

Parsing currently takes quite some time, so expect runtimes of up to 2-3 minutes per user (depending on the number of listings).
