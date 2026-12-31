import argparse
import re
import sys

ACCOUNT_PATTERN = re.compile(r"^Username:\s*([^,]+),\s*Password:\s*(.+),\s*Email:\s*")


def convert_accounts(input_path, output_path):
    converted = []
    skipped = 0

    try:
        with open(input_path, "r", encoding="utf-8") as infile:
            for line_num, raw_line in enumerate(infile, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                match = ACCOUNT_PATTERN.match(line)
                if match:
                    username = match.group(1).strip()
                    password = match.group(2)
                    converted.append(f"{username}:{password}")
                else:
                    skipped += 1
                    print(f"Warning: Could not parse line {line_num}: {line}")
    except FileNotFoundError:
        print(f"Error: Input file '{input_path}' not found.")
        sys.exit(1)

    with open(output_path, "w", encoding="utf-8") as outfile:
        if converted:
            outfile.write("\n".join(converted) + "\n")

    print(f"Exported {len(converted)} account(s) to '{output_path}'" + (f" ({skipped} line(s) skipped)." if skipped else "."))


def main():
    parser = argparse.ArgumentParser(
        description="Convert accounts.txt into username:password lines."
    )
    parser.add_argument(
        "-i", "--input",
        default="accounts.txt",
        help="Path to input accounts.txt file (default: accounts.txt).",
    )
    parser.add_argument(
        "-o", "--output",
        default="accounts_userpass.txt",
        help="Path to output file (default: accounts_userpass.txt).",
    )
    args = parser.parse_args()
    convert_accounts(args.input, args.output)


if __name__ == "__main__":
    main()
