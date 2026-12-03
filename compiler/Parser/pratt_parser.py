from compiler.Parser.nodes import *
from compiler.Lexer.tokens import *
from compiler.Parser.core_parser import CoreParser


class PrattParser(CoreParser):
    expression_prefixes = (
        TokenType.STRING_LITERAL,
        TokenType.BINARY_LITERAL,
        TokenType.CHARACTER_LITERAL,
        TokenType.FLOAT_LITERAL,
        TokenType.INTEGER_LITERAL,
        TokenType.HEXADECIMAL_LITERAL,
        TokenType.LITERAL_BOOLEAN_TRUE,
        TokenType.LITERAL_BOOLEAN_FALSE,
        TokenType.KW_NULL,
        TokenType.IDENTIFIER,
        TokenType.OP_SUBTRACTION,
        TokenType.PUNC_LEFT_BRACKET,
        TokenType.PUNC_LEFT_PARENTHESIS,
        TokenType.KW_NOT,
        TokenType.KW_BITWISE_NOT,
        TokenType.KW_ADDR,
        TokenType.KW_AT,
        TokenType.KW_SIZEOF,
    )

    expression_infixes_and_postfixes = (
        TokenType.OP_ASSIGNMENT,
        TokenType.OP_ADDITION_ASSIGNMENT,
        TokenType.OP_SUBTRACTIONAL_ASSIGNMENT,
        TokenType.OP_MULTIPLICATIONAL_ASSIGNMENT,
        TokenType.OP_DIVISIONAL_ASSIGNMENT,
        TokenType.OP_ADDITION,
        TokenType.OP_SUBTRACTION,
        TokenType.OP_MULTIPLICATION,
        TokenType.OP_DIVISION,
        TokenType.OP_MODULO,
        TokenType.OP_EQUAL_TO,
        TokenType.OP_LESS_THAN,
        TokenType.OP_LESS_THAN_EQ,
        TokenType.OP_GREATER_THAN,
        TokenType.OP_GREATER_THAN_EQ,
        TokenType.OP_INCREMENT,
        TokenType.OP_DECREMENT,
        TokenType.KW_AND,
        TokenType.KW_OR,
        TokenType.KW_BITWISE_AND,
        TokenType.KW_BITWISE_OR,
        TokenType.KW_BITWISE_XOR,
        TokenType.KW_BITWISE_NAND,
        TokenType.KW_BITWISE_SHIFT_LEFT,
        TokenType.KW_BITWISE_SHIFT_RIGHT,
        TokenType.PUNC_DOT,
        TokenType.PUNC_LEFT_BRACKET,
        TokenType.PUNC_LEFT_PARENTHESIS,
        TokenType.PUNC_COMMA,
    )

    def pratt_power_up(self) -> ASTNode:
        return self.parse_expression(0)

    def parse_expression(self, minimum_gravity: int = 0) -> ASTNode:
        if not self.match(*self.expression_prefixes):
            token = self.peek()
            self.error("Unexpected Token Found, An Expression must start with a prefix")
            self.consume()
            return Illegal(token.line, token.col)

        left = self.parse_prefix()

        while not self.match(TokenType.NEWLINE, TokenType.EOF, TokenType.PUNC_RIGHT_PARENTHESIS,
                             TokenType.PUNC_RIGHT_BRACKET, TokenType.PUNC_COMMA):
            if not self.match(*self.expression_infixes_and_postfixes):
                break

            operator_token = self.peek()
            gravity = self.get_gravity(operator_token)
            if gravity < minimum_gravity:
                break

            if operator_token.token in (
                TokenType.OP_INCREMENT,
                TokenType.OP_DECREMENT,
            ):
                self.consume()
                operator = self.parse_operators(operator_token)
                left = AssignmentExpression(left.line, left.col, left, operator, left)
                continue

            if operator_token.token in (
                TokenType.PUNC_DOT,
                TokenType.PUNC_LEFT_BRACKET,
                TokenType.PUNC_LEFT_PARENTHESIS,
            ):
                left = self.parse_postfix(left, operator_token)
                continue

            self.consume()

            if operator_token.token == TokenType.OP_ASSIGNMENT:
                right = self.parse_expression(gravity)
                left = AssignmentExpression(left.line, left.col, left,
                                            AssignmentOperator(operator_token.line, operator_token.col), right)
            elif operator_token.token in (
                TokenType.OP_ADDITION_ASSIGNMENT,
                TokenType.OP_SUBTRACTIONAL_ASSIGNMENT,
                TokenType.OP_MULTIPLICATIONAL_ASSIGNMENT,
                TokenType.OP_DIVISIONAL_ASSIGNMENT,
            ):
                right = self.parse_expression(gravity)
                operator = self.parse_operators(operator_token)
                left = AssignmentExpression(left.line, left.col, left, operator, right)
            else:
                right = self.parse_expression(gravity)
                operator = self.parse_operators(operator_token)

                if operator is not False:
                    left = InfixExpression(left.line, left.col, left, operator, right)
                else:
                    self.error("Unsupported operator found in expression")
                    left = Illegal(left.line, left.col)

        return left

    def parse_prefix(self) -> ASTNode:
        token = self.peek()

        if token.token == TokenType.OP_SUBTRACTION:
            line, col = token.line, token.col
            self.consume()
            operand = self.parse_expression(80)

            if isinstance(operand, IntegerLiteral):
                return IntegerLiteral(line, col, -operand.value)
            if isinstance(operand, FloatLiteral):
                return FloatLiteral(line, col, -operand.value)

            self.error("Unary subtraction only supports numeric literals")
            return Illegal(line, col)

        if token.token in (
            TokenType.INTEGER_LITERAL,
            TokenType.FLOAT_LITERAL,
            TokenType.BINARY_LITERAL,
            TokenType.STRING_LITERAL,
            TokenType.CHARACTER_LITERAL,
            TokenType.HEXADECIMAL_LITERAL,
        ):
            literal = self.parse_literal(token, token.lexeme)
            self.consume()
            return literal

        if token.token == TokenType.IDENTIFIER:
            self.consume()
            return Identifier(token.line, token.col, str(token.lexeme))

        if token.token == TokenType.LITERAL_BOOLEAN_TRUE:
            self.consume()
            return BooleanLiteral(token.line, token.col, True)

        if token.token == TokenType.LITERAL_BOOLEAN_FALSE:
            self.consume()
            return BooleanLiteral(token.line, token.col, False)

        if token.token == TokenType.KW_NULL:
            self.consume()
            return Identifier(token.line, token.col, "null")

        if token.token == TokenType.PUNC_LEFT_PARENTHESIS:
            self.consume()
            expression = self.parse_expression(0)
            self.expect(TokenType.PUNC_RIGHT_PARENTHESIS)
            return expression

        if token.token == TokenType.KW_SIZEOF:
            line, col = token.line, token.col
            self.consume()
            argument = self.parse_expression(90)
            return SizeOfExpression(line, col, argument)

        self.error("Unsupported expression prefix")
        self.consume()
        return Illegal(token.line, token.col)

    def parse_postfix(self, left: ASTNode, operator_token: Token) -> ASTNode:
        if operator_token.token == TokenType.PUNC_DOT:
            self.consume()
            if not self.match(TokenType.IDENTIFIER):
                self.error("Expected a property name after dot")
                return left
            property_node = Identifier(self.peek().line, self.peek().col, str(self.consume().lexeme))
            return MemberExpression(left.line, left.col, left, property_node)

        if operator_token.token == TokenType.PUNC_LEFT_BRACKET:
            self.consume()
            index = self.parse_expression(0)
            self.expect(TokenType.PUNC_RIGHT_BRACKET)
            return MemberExpression(left.line, left.col, left, index)

        if operator_token.token == TokenType.PUNC_LEFT_PARENTHESIS:
            self.consume()
            arguments = []

            if not self.match(TokenType.PUNC_RIGHT_PARENTHESIS):
                while True:
                    arguments.append(self.parse_expression(0))
                    if self.match(TokenType.PUNC_COMMA):
                        self.consume()
                        continue
                    break

            self.expect(TokenType.PUNC_RIGHT_PARENTHESIS)
            return CallExpression(left.line, left.col, left, arguments)

        return left