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

    # --- Pass 2 ---
    for item in parsed_lines:
        line_num = item["line_num"]
        op = item["opcode"]
        arg = item["operand"]
        addr = item["addr"]

        if op in ZERO_OPERAND_OPS:
            if arg is not None:
                report_error(line_num, f"Extra operand for '{op}'")
            memory[addr] = {
                "type": "inst", "op": op, "operand": None,
                "line_num": line_num, "text": item["raw_text"]
            }

        elif op in ONE_OPERAND_OPS:
            if arg is None:
                report_error(line_num, f"Missing operand for '{op}'")

            if op == "dec":
                try:
                    val = int(arg, 10)
                except ValueError:
                    report_error(line_num, f"Invalid decimal '{arg}'")
                if val < -32768 or val > 32767:
                    report_error(line_num, f"Number out of range '{arg}'")
                memory[addr] = {"type": "data", "value": to_signed_16(val), "line_num": line_num}

            elif op == "hex":
                if len(arg) > 4:
                    report_error(line_num, f"Number out of range '{arg}'")
                try:
                    val = int(arg, 16)
                except ValueError:
                    report_error(line_num, f"Invalid hex '{arg}'")
                if val < 0 or val > 0xFFFF:
                    report_error(line_num, f"Number out of range '{arg}'")
                memory[addr] = {"type": "data", "value": to_signed_16(val), "line_num": line_num}

            elif op == "skipcond":
                if arg not in ("000", "400", "800"):
                    report_error(line_num, f"Invalid Skipcond condition '{arg}'")
                memory[addr] = {
                    "type": "inst", "op": op, "operand": arg,
                    "line_num": line_num, "text": item["raw_text"]
                }

            else:
                if arg in symbol_table:
                    target_addr = symbol_table[arg]
                elif is_valid_hex_addr(arg):
                    target_addr = int(arg, 16)
                else:
                    try:
                        if int(arg, 16) >= 4096:
                            report_error(line_num, f"Address out of range '{arg}'")
                    except ValueError:
                        pass
                    report_error(line_num, f"Undefined label '{arg}'")

                memory[addr] = {
                    "type": "inst", "op": op, "operand": target_addr,
                    "line_num": line_num, "text": item["raw_text"]
                }
        else:
            report_error(line_num, f"Unknown instruction '{op}'")

    return memory
