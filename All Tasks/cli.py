import sys 

def report_error(line_num, message):
    sys.stderr.write(f"Error (line {line_num}): {message}\n")
    sys.exit(1)

def parse_cil_args(argv):
    if len (argv) < 2:
        sys.stderr.write("Usage: python interpreter.py program.mas [--input v1 v2 ...] [--trace]\n")
        sys.exit(1)

    filename = argv[1]
    trace = False
    input_values = []

    i = 2
    while i < len(argv):
       arg = argv[i]
       if arg == "--trace":
           trace = True
           i += 1
       elif arg == "--input":
           i += 1   
           while i < len(argv) and not argv[i].startswith("--"):
               val_str = argv[i]
               try:
                   val = int(val_str, 10)
               except ValueError:
                   report_error(0, f"invalid input value '{val_str}'")
               if val < -32768 or val > 32767:
                   report_error(0, f"Input value out of range '{val}'")
               input_values.append(val)
               i += 1       
       else:
           sys.stderr.write(f"unknown option: {arg}\n") 
           sys.exit(1)              

    return filename, input_values, trace        
