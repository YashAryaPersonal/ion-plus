from compiler.Parser.nodes import *
from compiler.Lexer.tokens import *
from compiler.Errors.err import *
from compiler.Parser.pratt_parser import PrattParser


class Parser(PrattParser):
    def parse_declaration_func_or_val(self):
        if self.peek().token in (TokenType.SOF, TokenType.NEWLINE):
            if self.peek(2).token == TokenType.OP_ASSIGNMENT:
                return self.parse_vardec()
            if self.peek(2).token == TokenType.PUNC_LEFT_PARENTHESIS:
                pass
        else:
            self.error("Unexpected syntax found")

    def parse_vardec(self, modifier=False):
        modifiers: list[Modifier] = []

        if modifier:
            while self.match(
                TokenType.VM_ALLOC,
                TokenType.VM_ATOMIC,
                TokenType.VM_CONST,
                TokenType.VM_UNSIGNED,
                TokenType.VM_VOLATILE,
            ):
                modifiers.append(self.parse_modifier())
                self.consume()

        if self.parse_type(self.peek()) is not False:
            var_line, var_col = self.peek().line, self.peek().col
            var_type = self.parse_type(self.consume())

            var_name = Identifier(
                self.peek().line,
                self.peek().col,
                self.consume().lexeme,
            )
            self.expect(TokenType.OP_ASSIGNMENT)
            var_value = self.pratt_power_up()

            return VariableDeclaration(
                var_line,
                var_col,
                var_type,
                var_name,
                var_value,
                modifiers,
            )

        self.error("Unexpected Variable")

    def parse(self):
        return_tree: Program = Program(name=self.filename)

        while self.peek().token != TokenType.EOF:
            if self.match(
                TokenType.DT_BOOL,
                TokenType.DT_BYTE,
                TokenType.DT_CHAR,
                TokenType.DT_FLOAT,
                TokenType.DT_INT,
                TokenType.DT_NONE,
                TokenType.DT_PTR,
            ):
                return_tree.appendBody(self.parse_declaration_func_or_val())

            elif self.match(
                TokenType.VM_ALLOC,
                TokenType.VM_ATOMIC,
                TokenType.VM_CONST,
                TokenType.VM_UNSIGNED,
                TokenType.VM_VOLATILE,
            ):
                return_tree.appendBody(self.parse_vardec(modifier=True))

            elif self.match(TokenType.NEWLINE, TokenType.SOF):
                token = self.consume()
                if token.token == TokenType.SOF:
                    print("Parsing Started...(SOF Found)")

            else:
                self.consume()
                self.error("Unexpected token found")

        if self.errFound:
            sys.exit(1)

        return return_tree