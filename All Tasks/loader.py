from cli import report_error

ONE_OPERAND_OPS = {
    "load", "store", "add", "subt", "mult", "div",
    "and", "or", "jump", "skipcond", "dec", "hex",
    "loadi", "storei", "addi"
}
ZERO_OPERAND_OPS = {"clear", "not", "input", "output", "halt"}

def to_signed_16(val):
    val = val & 0xFFFF
    if val >= 0x8000:
        val -= 0x10000
    return val

def is_valid_hex_addr(token):
    if len(token) == 0 or len(token) > 3:
        return False
    return all(ch in "0123456789ABCDEFabcdef" for ch in token)

def load_program(parsed_lines):
    memory = [None] * 4096
    symbol_table = {}

    # --- Pass 1 ---
    addr = 0
    for item in parsed_lines:
        if addr >= 4096:
            report_error(item["line_num"], "Program exceeds 4096 words")
        item["addr"] = addr
        lbl = item["label"]
        if lbl is not None:
            if lbl in symbol_table:
                report_error(item["line_num"], f"Duplicate label '{lbl}'")
            symbol_table[lbl] = addr
        addr += 1

