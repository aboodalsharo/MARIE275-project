from cli import report_error


def parse_file(filename):
    try:
        file = open(filename, "r", encoding="utf-8")
        raw_lines = file.readlines()
        file.close()
    except OSError:
        report_error(0, f"Cannot open file '{filename}'")

    parsed_lines = []
    line_num = 1

    for raw_line in raw_lines:
        if "/" in raw_line:
            parts = raw_line.split("/", 1)
            raw_line = parts[0]

        line = raw_line.strip()

        if line == "":
            line_num = line_num + 1
            continue

        label = None
        if "," in line:
            parts = line.split(",", 1)
            label = parts[0].strip()
            rest = parts[1].strip()

            if label == "" or not label[0].isalpha():
                report_error(line_num, f"Invalid label name '{label}'")

            for ch in label:
                if not (ch.isalnum() or ch == "_"):
                    report_error(line_num, f"Invalid label name '{label}'")

            if rest == "":
                report_error(line_num, "Label with no instruction")
        else:
            rest = line

        tokens = rest.split()
        opcode = tokens[0].lower()

        if len(tokens) == 1:
            operand = None
        elif len(tokens) == 2:
            operand = tokens[1]
        else:
            report_error(line_num, "Too many operands")

        parsed_lines.append({
            "line_num": line_num,
            "label": label,
            "opcode": opcode,
            "operand": operand,
            "raw_text": rest
        })

        line_num = line_num + 1

    return parsed_lines
