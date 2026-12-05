import pytest
from compiler.Lexer.post_lexer import *
from compiler.Lexer.scanner import *
from compiler.Lexer.tokens import *


def test_SOF_check():
    assert Scan("int x = 56565", "t.ionx")[0][0].token == TokenType.SOF