import argparse
import sys
import types


def load_main_class():
    """Import Main from lib.lib without requiring browser/network packages."""
    optional_stubs = {
        "DrissionPage": {"errors": None, "SessionPage": None},
        "pymailtm": {"MailTm": None, "Account": None},
        "requests": {},
    }
    for mod_name, attrs in optional_stubs.items():
        try:
            __import__(mod_name)
        except ImportError:
            stub = types.ModuleType(mod_name)
            for attr, val in attrs.items():
                setattr(stub, attr, val)
            sys.modules[mod_name] = stub

    from lib.lib import Main
    return Main


def prompt_settings():
    random_password_length = None
    custom_password = input(
        "\033[1m"
        "\n(RECOMMENDED) Press enter in order to use a randomised password"
        "\033[0m"
        "\nPassword (dry-run, no online complexity check): "
    )
    if custom_password == "":
        while True:
            length_choice = input(
                "\nChoose the randomised password length [8/16/32] (Default: 16): "
            ).strip()
            if length_choice == "":
                random_password_length = 16
                break
            elif length_choice in ["8", "16", "32"]:
                random_password_length = int(length_choice)
                break
            else:
                print("\nPlease enter a valid option (8, 16, or 32).")

    name_prefix = input(
        "\033[1m"
        "\n(RECOMMENDED) Press enter in order to use randomized usernames"
        "\033[0m"
        "\nIf you prefer your own name prefix (e.g. 'qing' -> 'qing_0', 'qing_1'), enter it here.\nName prefix: "
    ).strip()

    scrambled = False
    if not name_prefix:
        while True:
            choice = input(
                "\nWould you like to use a scrambled username?"
                "\nIf no, the script will generate a natural username using varied styles. [y/n] (Default: No): "
            ).strip().lower()
            if choice in ["y", "n", ""]:
                scrambled = choice == "y"
                break
            print("\nPlease enter a valid option.")

    while True:
        raw_count = input("\nNumber of sample credentials to generate (Default: 10): ").strip()
        if raw_count == "":
            count = 10
            break
        try:
            count = int(raw_count)
            if count <= 0:
                print("Please enter a positive number.")
                continue
            break
        except ValueError:
            print("Please enter a valid number.")

    return {
        "count": count,
        "custom_password": custom_password,
        "random_password_length": random_password_length,
        "name_prefix": name_prefix,
        "scrambled": scrambled,
    }


def parse_args():
    parser = argparse.ArgumentParser(
        description="Dry-run tester for username and password generation (no browser, API calls, or saved files)."
    )
    parser.add_argument("-n", "--count", type=int, default=10, help="Number of samples to generate (default: 10).")
    parser.add_argument(
        "-l", "--length", type=int, choices=[8, 16, 32], default=16,
        help="Randomised password length: 8, 16, or 32 (default: 16)."
    )
    parser.add_argument("-p", "--password", type=str, default="", help="Use a fixed custom password instead of randomised.")
    parser.add_argument("--prefix", type=str, default="", help="Use a custom username prefix (prefix_0, prefix_1, ...).")
    parser.add_argument("--scrambled", action="store_true", help="Use scrambled usernames instead of natural usernames.")
    return parser.parse_args()


def generate_samples(lib, count, custom_password, random_password_length, name_prefix, scrambled):
    samples = []
    for idx in range(count):
        if name_prefix:
            username = f"{name_prefix}_{idx}"
        else:
            username = lib.generateUsername(scrambled=scrambled)

        if random_password_length is not None:
            password = lib.generatePassword(random_password_length)
        else:
            password = custom_password

        samples.append((idx + 1, username, password))
    return samples


def print_samples(samples):
    user_width = max(len("Username"), max(len(u) for _, u, _ in samples))
    pass_width = max(len("Password"), max(len(p) for _, _, p in samples))

    header = f"{'#':>3}  {'Username':<{user_width}}  {'Len':>3}  {'Password':<{pass_width}}  {'Len':>3}"
    print("\n" + header)
    print("-" * len(header))
    for idx, username, password in samples:
        print(f"{idx:>3}  {username:<{user_width}}  {len(username):>3}  {password:<{pass_width}}  {len(password):>3}")
    print()


def main():
    Main = load_main_class()
    lib = Main()

    if len(sys.argv) == 1:
        settings = prompt_settings()
    else:
        args = parse_args()
        if args.count <= 0:
            print("Error: --count must be a positive integer.")
            sys.exit(1)
        settings = {
            "count": args.count,
            "custom_password": args.password,
            "random_password_length": None if args.password else args.length,
            "name_prefix": args.prefix.strip(),
            "scrambled": args.scrambled,
        }

    samples = generate_samples(
        lib=lib,
        count=settings["count"],
        custom_password=settings["custom_password"],
        random_password_length=settings["random_password_length"],
        name_prefix=settings["name_prefix"],
        scrambled=settings["scrambled"],
    )
    print_samples(samples)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled.")
