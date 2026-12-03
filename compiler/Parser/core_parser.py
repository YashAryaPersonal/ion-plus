from compiler.Parser.nodes import * 
from compiler.Lexer.tokens import *
from compiler.Errors.err import *


class CoreParser():
    def __init__(self, tokens: list[Token], filename: str):
        self.filename = filename
        self.tokens = tokens
        self.pointer: int = 0
        self.symbol_table: list[str] = field(default_factory=str)
        
        self.errFound = False
        
    def peek(self, dis: int = 0):
        return self.tokens[self.pointer + dis]
    
    def consume(self):
        return_val = self.peek()
        self.pointer += 1
        return return_val
    
    def match(self, *tokentypes):
        if self.peek().token in tokentypes:
            return True
        else:
            return False
    
    def error(self, msg):
        self.errFound = True
        appearErr(SyntaxError(msg, self.peek().line, self.peek().col, self.filename))
        
    def expect(self, tok: TokenType):
        if self.peek().token == tok:
            return self.consume()
        else:
            self.error("Unexpected token found")

    def parse_type(self, dt_tk: Token):
        match dt_tk.token:
            case TokenType.DT_BOOL: return Bool(self.peek().line, self.peek().col)
            case TokenType.DT_BYTE: return Byte(self.peek().line, self.peek().col)
            case TokenType.DT_CHAR: return Char(self.peek().line, self.peek().col)
            case TokenType.DT_FLOAT: return Float(self.peek().line, self.peek().col)
            case TokenType.DT_INT: return Int(self.peek().line, self.peek().col)
            case TokenType.DT_NONE: return NoneType(self.peek().line, self.peek().col)
            case TokenType.DT_PTR: return Ptr(self.peek().line, self.peek().col)
            case _: return False

    def parse_literal(self, dt_tk: Token, value):
        match dt_tk.token:
            case TokenType.INTEGER_LITERAL: return IntegerLiteral(self.peek().line, self.peek().col, value)
            case TokenType.FLOAT_LITERAL: return FloatLiteral(self.peek().line, self.peek().col, value)
            case TokenType.BINARY_LITERAL: return BinaryLiteral(self.peek().line, self.peek().col, value)
            case TokenType.STRING_LITERAL: return StringLiteral(self.peek().line, self.peek().col, value)
            case TokenType.CHARACTER_LITERAL: return CharLiteral(self.peek().line, self.peek().col, value)
            case TokenType.HEXADECIMAL_LITERAL: return HexadecimalLiteral(self.peek().line, self.peek().col, value)
            case _: return False

    def parse_operators(self, dt_tk: Token):
        match dt_tk.token:
            case TokenType.OP_ADDITION: return Addition(self.peek().line, self.peek().col)
            case TokenType.OP_SUBTRACTION: return Substraction(self.peek().line, self.peek().col)
            case TokenType.OP_MULTIPLICATION: return Multiplication(self.peek().line, self.peek().col)
            case TokenType.OP_DIVISION: return Division(self.peek().line, self.peek().col)
            case TokenType.OP_EQUAL_TO: return EqualTo(self.peek().line, self.peek().col)
            case TokenType.OP_LESS_THAN: return LessThan(self.peek().line, self.peek().col)
            case TokenType.OP_LESS_THAN_EQ: return LessThanEq(self.peek().line, self.peek().col)
            case TokenType.OP_GREATER_THAN: return GreaterThan(self.peek().line, self.peek().col)
            case TokenType.OP_GREATER_THAN_EQ: return GreaterThanEq(self.peek().line, self.peek().col)
            case TokenType.KW_BITWISE_AND: return BitAnd(self.peek().line, self.peek().col)
            case TokenType.KW_BITWISE_OR: return BitOr(self.peek().line, self.peek().col)
            case TokenType.KW_BITWISE_XOR: return BitXor(self.peek().line, self.peek().col)
            case TokenType.KW_BITWISE_NAND: return BitNand(self.peek().line, self.peek().col)
            case TokenType.KW_BITWISE_SHIFT_LEFT: return ShiftLeft(self.peek().line, self.peek().col)
            case TokenType.KW_BITWISE_SHIFT_RIGHT: return ShiftRight(self.peek().line, self.peek().col)
            case TokenType.OP_INCREMENT: return IncrementalAssignment(self.peek().line, self.peek().col)
            case TokenType.OP_DECREMENT: return DecrementalAssignment(self.peek().line, self.peek().col)
            case TokenType.OP_ADDITION_ASSIGNMENT: return AdditionalAssignment(self.peek().line, self.peek().col)
            case TokenType.OP_SUBTRACTIONAL_ASSIGNMENT: return SubtractionalAssignment(self.peek().line, self.peek().col)
            case TokenType.OP_MULTIPLICATIONAL_ASSIGNMENT: return MultiplicationalAssignment(self.peek().line, self.peek().col)
            case TokenType.OP_DIVISIONAL_ASSIGNMENT: return DivisionalAssignment(self.peek().line, self.peek().col)
            case _: return False

    def parse_modifier(self):
        match self.peek().token:
            case TokenType.VM_ALLOC: return Alloc(self.peek().line, self.peek().col)
            case TokenType.VM_ATOMIC: return Atomic(self.peek().line, self.peek().col)
            case TokenType.VM_CONST: return Const(self.peek().line, self.peek().col)
            case TokenType.VM_UNSIGNED: return Unsigned(self.peek().line, self.peek().col)
            case TokenType.VM_VOLATILE: return Volatile(self.peek().line, self.peek().col)
            case _: return False
            
    def get_gravity(self, token: Token) -> int:
        match token.token:
            case TokenType.OP_ASSIGNMENT | TokenType.OP_ADDITION_ASSIGNMENT | TokenType.OP_SUBTRACTIONAL_ASSIGNMENT | TokenType.OP_MULTIPLICATIONAL_ASSIGNMENT | TokenType.OP_DIVISIONAL_ASSIGNMENT:
                return 10
            case TokenType.KW_OR:
                return 20
            case TokenType.KW_AND:
                return 30
            case TokenType.KW_BITWISE_OR | TokenType.KW_BITWISE_XOR | TokenType.KW_BITWISE_AND | TokenType.KW_BITWISE_NAND:
                return 40
            case TokenType.OP_EQUAL_TO | TokenType.OP_LESS_THAN | TokenType.OP_LESS_THAN_EQ | TokenType.OP_GREATER_THAN | TokenType.OP_GREATER_THAN_EQ:
                return 50
            case TokenType.KW_BITWISE_SHIFT_LEFT | TokenType.KW_BITWISE_SHIFT_RIGHT:
                return 60
            case TokenType.OP_ADDITION | TokenType.OP_SUBTRACTION:
                return 70
            case TokenType.OP_MULTIPLICATION | TokenType.OP_DIVISION | TokenType.OP_MODULO:
                return 80
            case TokenType.PUNC_DOT | TokenType.PUNC_LEFT_BRACKET | TokenType.PUNC_LEFT_PARENTHESIS:
                return 90
            case _:
                return 0