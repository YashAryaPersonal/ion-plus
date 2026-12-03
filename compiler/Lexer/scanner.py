from .tokens import TokenType, Token
import re
from compiler.Errors.err import *


# scanner class thing

class IonTokenHandler():
    def __init__(self):
        self.current_line: int = 1
        self.current_col: int = 1
        
    def handle_token(self, scanner, lexeme: str, token: TokenType):
        return_value = Token(token, lexeme, self.current_line, self.current_col) 
        self.current_col += len(lexeme)
        
        if "\n" in lexeme:
            self.current_line += lexeme.count("\n")
            self.current_col = len(lexeme.split("\n")[-1])
        
        return return_value
    
    def handle_token_len(self, scanner, lexeme: str, token: TokenType):
        return_value = Token(token, len(lexeme), self.current_line, self.current_col) 
        self.current_col += len(lexeme)
            
        return return_value
    
    def handle_newline(self, scanner, lexeme):
        return_value = Token(TokenType.NEWLINE, len(lexeme), self.current_line, self.current_col)   
        self.current_line += len(lexeme)
        self.current_col = 1
        
        return return_value
    

# basic rulez

handler = IonTokenHandler()

lexer = re.Scanner([
    
    # ignore stuff
    (r"\n+", lambda s,t: handler.handle_newline(s,t)),
    (r"#.*|/\*[\s\S]*?\*/", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.COMMENT)),
    (r"[ \t]+", lambda s,t: handler.handle_token_len(scanner=s, lexeme=t, token=TokenType.WHITESPACE)),
    
    # multi-char ops
    (r"==", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_EQUAL_TO)),
    (r"<=", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_LESS_THAN_EQ)),
    (r">=", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_GREATER_THAN_EQ)),
    (r"\+=", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_ADDITION_ASSIGNMENT)),
    (r"-=", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_SUBTRACTIONAL_ASSIGNMENT)),
    (r"\*=", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_MULTIPLICATIONAL_ASSIGNMENT)),
    (r"/=", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_DIVISIONAL_ASSIGNMENT)),
    (r"\+\+", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_INCREMENT)),
    (r"--", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_DECREMENT)),
    
    # word boundries, var modifers
    (r"\batomic\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.VM_ATOMIC)),
    (r"\balloc\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.VM_ALLOC)),
    (r"\bvolatile\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.VM_VOLATILE)),
    (r"\bunsigned\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.VM_UNSIGNED)),
    (r"\bconst\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.VM_CONST)),
    
    # word boundries, datatypes
    (r"\bint\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.DT_INT)),
    (r"\bfloat\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.DT_FLOAT)),
    (r"\bchar\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.DT_CHAR)),
    (r"\bbool\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.DT_BOOL)),
    (r"\bbyte\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.DT_BYTE)),
    (r"\bptr\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.DT_PTR)),
    (r"\bnone\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.DT_NONE)),
    
    # word boundries, kewords
    (r"\baddr\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_ADDR)),
    (r"\bat\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_AT)),
    (r"\bfree\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_FREE)),
    (r"\bnull\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_NULL)),
    (r"\bstruct\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_STRUCT)),
    (r"\benum\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_ENUM)),
    (r"\btypedef\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_TYPEDEF)),
    (r"\bas\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_AS)),
    (r"\bif\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_IF)),
    (r"\belif\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_ELIF)),
    (r"\becho\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_ECHO)),
    (r"\belse\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_ELSE)),
    (r"\bwhile\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_WHILE)),
    (r"\bbreak\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_BREAK)),
    (r"\bcontinue\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_CONTINUE)),
    (r"\breturn\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_RETURN)),
    (r"\bpass\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_PASS)),
    (r"\band\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_AND)),
    (r"\bor\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_OR)),
    (r"\bnot\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_NOT)),
    (r"\bTrue\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.LITERAL_BOOLEAN_TRUE)),
    (r"\bFalse\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.LITERAL_BOOLEAN_FALSE)),
    (r"\bband\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_BITWISE_AND)),
    (r"\bbor\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_BITWISE_OR)),
    (r"\bbxor\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_BITWISE_XOR)),
    (r"\bbnand\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_BITWISE_NAND)),
    (r"\bbnot\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_BITWISE_NOT)),
    (r"\bbshl\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_BITWISE_SHIFT_LEFT)),
    (r"\bbshr\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_BITWISE_SHIFT_RIGHT)),
    (r"\bimport\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_IMPORT)),
    (r"\bfrom\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_FROM)),
    (r"\bsizeof\b", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.KW_SIZEOF)),
    
    # litral values
    (r"0b[01]+", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.BINARY_LITERAL)),
    (r"0x[0-9a-fA-F]+", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.HEXADECIMAL_LITERAL)),
    
    (r"\d+\.\d+", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.FLOAT_LITERAL)),
    (r"\d+", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.INTEGER_LITERAL)),
    (r"'[^']'", lambda s, t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.CHARACTER_LITERAL)),
    (r'"[^"\\]*"' or r"'.*?'", lambda s, t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.STRING_LITERAL)),
    
    # idents
    (r"[a-zA-Z_][a-zA-Z0-9_]*", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.IDENTIFIER)),
    
    # single-char ops and punc
    (r"\+", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_ADDITION)),
    (r"-", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_SUBTRACTION)),
    (r"\*", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_MULTIPLICATION)),
    (r"/", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_DIVISION)),
    (r"%", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_MODULO)),
    (r"=", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_ASSIGNMENT)),
    (r"<", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_LESS_THAN)),
    (r">", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.OP_GREATER_THAN)),
    (r",", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_COMMA)),
    (r"\.", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_DOT)),
    (r":", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_COLON)),
    (r";", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_SEMICOLON)),
    (r"\?", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_NULLABLE)),
    (r"\|", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_PIPE)),
    (r"\(", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_LEFT_PARENTHESIS)),
    (r"\)", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_RIGHT_PARENTHESIS)),
    (r"\[", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_LEFT_BRACKET)),
    (r"\]", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_RIGHT_BRACKET)),
    (r"\{", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_LEFT_BRACE)),
    (r"\}", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.PUNC_RIGHT_BRACE)),

    # saftey net
    (r"\S+", lambda s,t: handler.handle_token(scanner=s, lexeme=t, token=TokenType.ILLEGAL))
])
    
# helper funcs

def print_tokens(tokensList: list[Token]):
    if not tokensList == -1:
        for tokens in tokensList:
            print(tokens.token.value, end=", ")
            
            if isinstance(tokens.lexeme, str):
                print(f'"{tokens.lexeme}"', end=", ")
            else:
                print(tokens.lexeme, end=", ")
                
            print("line: ", end="")
            print(tokens.line, end=", ")
            print("col: ", end="")
            print(tokens.col)

