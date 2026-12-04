import typer
from pathlib import Path
from rich import print as rich_print
from compiler.Lexer.post_lexer import *
from compiler.Parser.main_parser import *


def cli(
    filename: Path,
    lex: bool = False,
    parse: bool = False,
):
    """Ion+ programming language compiler."""

    if not filename.is_file():
        typer.echo(f"File not found: {filename}", err=True)
        raise typer.Exit(1)

    typer.echo(f"`filename`: {filename}")

    source_code = filename.read_text()

    tokens, last_line, last_col = Scan(source_code, str(filename))
    parser = Parser(tokens, str(filename))

    if lex:
        typer.echo()
        print_tokens(tokens)

    if parse:
        typer.echo()
        rich_print(parser.parse())


def main():
    typer.run(cli)


if __name__ == "__main__":
    main()
    