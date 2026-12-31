import click
import json as std_json
from . import load_csv, load_json, compare, human_text, csv_text


@click.command()
@click.version_option()
@click.argument(
    "previous",
    type=click.Path(exists=True, file_okay=True, dir_okay=False, allow_dash=False),
)
@click.argument(
    "current",
    type=click.Path(exists=True, file_okay=True, dir_okay=False, allow_dash=False),
)
@click.option(
    "--key", type=str, default=None, help="Column to use as a unique ID for each row"
)
@click.option(
    "--format",
    type=click.Choice(["csv", "tsv", "json"]),
    default=None,
    help="Explicitly specify input format (csv, tsv, json) instead of auto-detecting",
)
@click.option(
    "--json", type=bool, default=False, help="Output changes as JSON", is_flag=True
)
@click.option(
    "--csv", "csv_output", is_flag=True, help="Output normalized changes as CSV"
)
@click.option(
    "--singular",
    type=str,
    default=None,
    help="Singular word to use, e.g. 'tree' for '1 tree'",
)
@click.option(
    "--plural",
    type=str,
    default=None,
    help="Plural word to use, e.g. 'trees' for '2 trees'",
)
@click.option(
    "--show-unchanged",
    is_flag=True,
    help="Show unchanged fields for rows with at least one change",
)
@click.option(
    "extras",
    "--extra",
    type=(str, str),
    multiple=True,
    help="key: format string - define extra fields to display",
)
def cli(previous, current, key, format, json, csv_output, singular, plural, show_unchanged, extras):
    "Diff two CSV or JSON files"
    dialect = {
        "csv": "excel",
        "tsv": "excel-tab",
    }

    if json and csv_output:
        raise click.UsageError(
            "Choose either JSON or CSV output",
            ctx=click.get_current_context(),
        )
    if extras and (json or csv_output):
        raise click.UsageError(
            "Extra fields are not supported in JSON or CSV output mode",
            ctx=click.get_current_context(),
        )

    def load(filename):
        if format == "json":
            return load_json(open(filename), key=key)
        else:
            return load_csv(
                open(filename, newline=""), key=key, dialect=dialect.get(format)
            )

    previous_data = load(previous)
    current_data = load(current)

    diff = compare(previous_data, current_data, show_unchanged)
    if json:
        print(std_json.dumps(diff, indent=4))
    elif csv_output:
        print(csv_text(diff, key), end="")
    else:
        print(
            human_text(diff, key, singular, plural, current=current_data, extras=extras)
        )
