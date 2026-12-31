import random
import secrets
import string
import platform
import requests
import sys
import uuid
import hmac
import os
import hashlib
import shutil
import re
import asyncio
import json
import time
from DrissionPage import errors, SessionPage
from types import SimpleNamespace
from zipfile import ZipFile
from datetime import datetime


def getResourcePath(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class UsernameGenerator:
    # SOURCE: https://github.com/mrsobakin/pungen. Kudos to @mrsobakin for the original code.
    CONSONANTS = "bcdfghjklmnpqrstvwxyz"
    VOWELS = "aeiou"

    CONS_WEIGHTED = ("tn", "rshd", "lfcm", "gypwb", "vbjxq", "z")
    VOW_WEIGHTED = ("eao", "iu")
    DOUBLE_CONS = ("he", "re", "ti", "ti", "hi", "to", "ll", "tt", "nn", "pp", "th", "nd", "st", "qu")
    DOUBLE_VOW = ("ee", "oo", "ei", "ou", "ai", "ea", "an", "er", "in", "on", "at", "es", "en", "of", "ed", "or", "as")

    def __init__(self, min_length, max_length=None):
        self.set_length(min_length, max_length)

    def set_length(self, min_length, max_length):
        if not max_length:
            max_length = min_length

        self.min_length = min_length
        self.max_length = max_length

    def generate_word(self, min_length=None, max_length=None):
        low = self.min_length if min_length is None else min_length
        high = self.max_length if max_length is None else max_length
        if high < low:
            high = low

        word, is_double = "", False
        is_consonant = random.randrange(10) > 0
        length = random.randrange(low, high + 1)

        for _ in range(length):
            if len(word) > 0:
                if word[-1] in self.CONSONANTS:
                    is_consonant = False
                elif word[-1] in self.VOWELS:
                    is_consonant = True
            if not is_double:
                if random.randrange(8) == 0 and len(word) < length - 1:
                    is_double = True
                if is_consonant:
                    word += self._get_consonant(is_double)
                else:
                    word += self._get_vowel(is_double)
                is_consonant = not is_consonant
            else:
                is_double = False

        return word[:length]

    def _random_digits(self):
        roll = random.random()
        if roll < 0.20:
            return str(random.randint(1, 9))
        elif roll < 0.55:
            if random.random() < 0.25:
                return f"0{random.randint(1, 9)}"
            return str(random.randint(10, 99))
        elif roll < 0.85:
            return str(random.randint(100, 999))
        else:
            return str(random.randint(1000, 9999))

    def generate(self):
        style = random.choices(
            ["single_digits", "compound", "single_plain", "affix"],
            weights=[35, 30, 20, 15],
            k=1
        )[0]

        if style == "single_plain":
            word = self.generate_word(max(6, self.min_length), min(13, max(8, self.max_length)))
            return word.capitalize() if random.random() < 0.45 else word

        if style == "single_digits":
            word = self.generate_word(max(5, min(self.min_length, 8)), min(10, max(7, self.max_length)))
            digits = self._random_digits()
            if random.random() < 0.45:
                word = word.capitalize()
            sep = "_" if random.random() < 0.25 else ""
            candidate = f"{word}{sep}{digits}"
            return candidate[:20]

        if style == "compound":
            part1 = self.generate_word(3, 6)
            part2 = self.generate_word(3, 6)
            use_sep = random.random() < 0.45
            case_roll = random.random()
            if case_roll < 0.40:
                p1, p2 = part1, part2
            elif case_roll < 0.70:
                p1, p2 = part1.capitalize(), part2.capitalize()
            elif case_roll < 0.90:
                p1, p2 = part1, part2.capitalize()
            else:
                p1, p2 = part1.capitalize(), part2
            sep = "_" if use_sep else ""
            digits = self._random_digits() if random.random() < 0.55 else ""
            if digits and not use_sep and random.random() < 0.15:
                candidate = f"{p1}{p2}_{digits}"
            else:
                candidate = f"{p1}{sep}{p2}{digits}"
            return candidate[:20]

        # style == "affix"
        core = self.generate_word(4, 8)
        if random.random() < 0.55:
            prefix = random.choice(["its", "itz", "im", "not", "just", "x", "ii"])
            if prefix in ("x", "ii"):
                base = f"{prefix}{core.capitalize()}"
            elif random.random() < 0.45:
                base = f"{prefix}_{core}"
            else:
                base = f"{prefix}{core.capitalize() if random.random() < 0.6 else core}"
            digits = self._random_digits() if random.random() < 0.50 else ""
            return f"{base}{digits}"[:20]
        else:
            suffix = random.choice(["x", "gg", "xd", "ix", "ly", "oo", "zz"])
            if random.random() < 0.45:
                core = core.capitalize()
            if len(suffix) <= 2 and random.random() < 0.50:
                candidate = f"{core}_{suffix}"
            else:
                digits = self._random_digits() if random.random() < 0.45 else ""
                candidate = f"{core}{suffix}{digits}"
            return candidate[:20]

    def _get_consonant(self, is_double):
        if is_double:
            return random.choice(self.DOUBLE_CONS)
        else:
            i = random.randrange(100)
            if i < 40:
                weight = 0
            elif 65 > i >= 40:
                weight = 1
            elif 80 > i >= 65:
                weight = 2
            elif 90 > i >= 80:
                weight = 3
            elif 97 > i >= 90:
                weight = 4
            else:
                return self.CONS_WEIGHTED[5]
            return self.CONS_WEIGHTED[weight][random.randrange(len(self.CONS_WEIGHTED[weight]))]

    def _get_vowel(self, is_double):
        if is_double:
            return random.choice(self.DOUBLE_VOW)
        else:
            i = random.randrange(100)
            if i < 70:
                weight = 0
            else:
                weight = 1
            return self.VOW_WEIGHTED[weight][random.randrange(len(self.VOW_WEIGHTED[weight]))]


class Main():
    THEMED_PAIRS = (
        (
            ("sleepy", "fluffy", "tiny", "soft", "happy", "silly", "little",
             "sweet", "cute", "fuzzy", "pink", "baby", "shy", "cozy", "lazy"),
            ("kitty", "cat", "puppy", "bunny", "frog", "duck", "ducky",
             "panda", "bear", "fox", "hamster", "koala", "penguin", "otter",
             "kittie", "bunni", "catto", "doggo", "bee", "dino"),
        ),
        (
            ("dark", "shadow", "ice", "fire", "ghost", "night", "cyber",
             "neon", "frost", "storm", "black", "red", "silent", "phantom",
             "royal", "golden", "hyper", "omega", "ultra", "epic", "mega"),
            ("wolf", "dragon", "ninja", "knight", "shadow", "ghost", "viper",
             "shark", "tiger", "hawk", "raven", "flame", "blade", "hunter",
             "king", "legend", "rider", "beast", "phoenix", "cobra", "titan",
             "samurai", "gamer", "master"),
        ),
        (
            ("burnt", "crispy", "soggy", "cheesy", "spicy", "sweet", "salty",
             "toasty", "iced", "hot", "cold", "choco", "milky", "butter",
             "fried", "fresh", "sour", "creamy"),
            ("toast", "waffle", "nugget", "pizza", "potato", "bacon", "cheese",
             "cookie", "donut", "muffin", "taco", "ramen", "boba", "matcha",
             "milk", "bread", "soup", "beans", "burger", "fries", "pancake",
             "cupcake", "noodle", "biscuit", "pickle", "mango", "berry"),
        ),
        (
            ("goofy", "silly", "lazy", "grumpy", "chunky", "funky", "sneaky",
             "crazy", "weird", "random", "bored", "hungry", "sleepy", "tired",
             "angry", "epic", "mega", "super", "cool", "kewl", "kool", "pro",
             "noob", "big", "lil", "chaotic"),
            ("potato", "nugget", "frog", "duck", "monkey", "chicken", "cow",
             "goat", "rat", "hamster", "toast", "cheese", "bacon", "dino",
             "shark", "fish", "cat", "dog", "goblin", "gremlin", "banana",
             "pickle", "bean", "waffle", "noodle", "guy", "dude", "bro",
             "man", "boi", "gamer", "noob", "king", "boss"),
        ),
        (
            ("soft", "peachy", "starry", "cloudii", "dreamy", "dreamii",
             "honey", "velvet", "pastel", "lunar", "sunny", "cherry", "strawb",
             "mochi", "vanilla", "angel", "rose", "minty", "sweet", "snowy",
             "glitter", "sparkly", "cozy", "lovely", "pink", "kawaii"),
            ("milk", "tea", "boba", "sky", "clouds", "moon", "stars", "bunni",
             "kittie", "angel", "rose", "petal", "berry", "peach", "pearl",
             "bloom", "vibes", "luv", "dreams", "glow", "heart", "honey",
             "sugar", "mochi", "ribbon", "cake"),
        ),
    )

    DEFAULT_ADJECTIVES = (
        "cool", "super", "mega", "epic", "dark", "shadow", "ice", "fire",
        "neon", "pro", "noob", "silly", "goofy", "sleepy", "fluffy", "tiny",
        "soft", "happy", "sweet", "cute", "crazy", "lazy", "grumpy", "sneaky",
        "crispy", "burnt", "cheesy", "spicy", "sunny", "peachy", "starry",
        "minty", "cozy", "chill", "hyper", "lucky", "golden", "silver", "pink",
        "blue", "red", "black", "purple", "lil", "big", "real", "random",
    )

    DEFAULT_NOUNS = (
        "cat", "dog", "kitty", "puppy", "bunny", "frog", "duck", "panda",
        "bear", "fox", "wolf", "dragon", "ninja", "knight", "ghost", "shark",
        "tiger", "dino", "monkey", "chicken", "goat", "hamster", "penguin",
        "pizza", "toast", "waffle", "nugget", "potato", "bacon", "cheese",
        "cookie", "donut", "taco", "ramen", "boba", "milk", "cake", "berry",
        "peach", "mango", "banana", "pickle", "bean", "star", "moon", "cloud",
        "sky", "angel", "king", "queen", "boss", "gamer", "noob", "legend",
    )

    DEFAULT_VERBS = (
        "play", "playing", "game", "gaming", "build", "building", "craft",
        "crafting", "chase", "chasing", "chill", "chilling", "dance",
        "dancing", "dash", "dream", "dreaming", "drift", "drifting", "fly",
        "flying", "glow", "jump", "jumping", "race", "racing", "roam",
        "run", "running", "skate", "skating", "sleep", "sleeping", "sneak",
        "surf", "surfing", "vibe", "vibing", "zoom", "zooming",
    )

    NATURAL_NAMES = (
        "alex", "sam", "sammy", "liam", "noah", "olivia", "emma", "maya",
        "chloe", "zoe", "kai", "leo", "milo", "lucas", "ethan", "mason",
        "logan", "owen", "caleb", "dylan", "ryan", "tyler", "jake", "max",
        "eli", "ezra", "finn", "jude", "cole", "ash", "riley", "jordan",
        "taylor", "morgan", "casey", "avery", "quinn", "skyler", "jamie",
        "robin", "charlie", "ella", "aria", "luna", "nora", "hazel", "ivy",
        "ruby", "claire", "sophie", "hannah", "grace", "lily", "mia", "ava",
        "bella", "stella", "leah", "sienna", "clara", "elena", "naomi",
        "alice", "sadie", "piper", "tessa", "jade", "kyle", "drew", "nate",
        "zack", "theo", "hugo", "felix", "oscar", "toby", "ben", "benji",
        "dan", "danny", "josh", "matt", "nick", "will", "luke", "adam",
        "evan", "ian", "seth", "cody", "troy", "david", "daniel", "michael",
        "james", "jacob", "chris", "kevin", "jason", "justin", "brandon",
        "marcus", "aiden", "jayden", "carter", "wyatt", "jack", "henry",
        "sebastian", "mateo", "diego", "marco", "nico", "luca", "sofia",
        "camila", "zara", "layla", "nadia", "hana", "yuna", "freya", "megan",
        "katie", "emily", "sarah", "lauren", "rachel", "ashley", "jessica",
        "amanda", "nicole", "maddie", "abigail", "samantha", "audrey", "brooklyn",
    )

    LAST_INITIALS = "abcdefghjklmnprstvwyz"

    NAME_PREFIXES = (
        "its", "itz", "not", "im", "just", "real", "hey", "hi", "heyits",
        "only", "lil", "callme", "hiim", "luv", "iluv", "imnot", "o", "ii",
    )

    NOUN_PREFIXES = (
        "its", "itz", "not", "the", "da", "mr", "pro", "real", "just", "dat",
        "lil", "big", "super", "mega", "epic", "cool", "kool", "official",
    )

    GAMER_NAME_SUFFIXES = (
        "plays", "playz", "games", "gaming", "gamin", "builds", "crafts",
        "blox", "rbx", "gamer", "pro", "playr", "vibes", "world", "tv",
        "gg", "xd", "xo", "live", "dev", "irl", "alt",
    )

    TAG_SUFFIXES = ("rbx", "tv", "gg", "xd", "xo", "irl", "alt")

    ROLE_BASES = (
        "cheese", "nugget", "potato", "bacon", "toast", "pizza", "waffle",
        "taco", "cookie", "donut", "ramen", "boba", "cat", "dog", "kitty",
        "puppy", "bunny", "frog", "duck", "dino", "shark", "wolf", "dragon",
        "panda", "monkey", "chicken", "goblin", "ninja", "shadow", "ghost",
        "ice", "fire", "obby", "tycoon", "block", "soccer", "skater", "cool",
        "pro", "noob", "epic", "super", "mega", "dark", "silly", "goofy",
    )

    ROLE_ENDINGS = (
        "man", "guy", "dude", "bro", "boi", "grl", "lover", "luvr", "fan",
        "king", "queen", "pro", "noob", "gamer", "master", "mastr", "boss",
        "lord", "playz", "plays", "gaming", "blox",
    )

    PHRASE_TEMPLATES = (
        ("ilove", ("cats", "dogs", "pizza", "boba", "frogs", "ducks", "tacos",
                   "nuggets", "cookies", "pandas", "wolves", "dragons", "games",
                   "music", "ramen", "cheese", "coffee", "waffles", "bunnies")),
        ("ilike", ("pizza", "cats", "dogs", "cheese", "tacos", "frogs",
                   "nuggets", "cookies", "toast", "bacon", "games", "ducks",
                   "waffles", "ramen", "boba", "dinos", "sharks", "wolves")),
        ("iluv", ("cats", "dogs", "boba", "pizza", "frogs", "kitties", "tea",
                  "bunnies", "nuggets", "tacos", "ramen", "music", "stars")),
        ("imso", ("bored", "tired", "hungry", "sleepy", "cool", "silly",
                  "random", "goofy", "lazy", "happy", "badatthis")),
        ("justa", ("guy", "dude", "gamer", "noob", "cat", "frog", "potato",
                   "nugget", "person", "human", "duck", "goose", "bread")),
        ("nota", ("bot", "noob", "pro", "cat", "frog", "potato", "gamer",
                  "fish", "duck", "bear", "shark", "human")),
        ("dontask", ("", "why", "me", "who")),
        ("whoami", ("",)),
        ("whoamiii", ("",)),
        ("idkwhat2put", ("",)),
        ("idkwhoiam", ("",)),
        ("idkanymore", ("",)),
        ("mynameis", None),
        ("hiim", None),
        ("callme", None),
        ("imnot", None),
        ("sleepyhead", ("",)),
        ("catperson", ("",)),
        ("dogperson", ("",)),
        ("pizzalover", ("",)),
        ("catlover", ("",)),
        ("doglover", ("",)),
        ("froglover", ("",)),
        ("bobalover", ("",)),
        ("obbypro", ("",)),
        ("tycoonking", ("",)),
        ("dontmindme", ("",)),
        ("born2", ("play", "win", "game", "chill", "vibe")),
        ("here2", ("play", "win", "chill", "vibe")),
        ("ready2", ("play", "win", "game")),
        ("here4", ("fun", "games", "vibes")),
        ("play4", ("fun", "wins")),
        ("2cool4", ("u", "school", "this")),
        ("2fast4", ("u", "you")),
        ("good2go", ("",)),
        ("back2play", ("",)),
        ("4ever", None),
        ("4real", None),
    )

    NUMBER_BRIDGE_PREFIXES = ("24k", "4ever", "4real", "777", "404", "007", "999", "101")
    NUMBER_BRIDGE_SUFFIXES = ("4ever", "4life", "4fun", "247")
    NUMBER_BRIDGE_WORDS = (
        "cats", "dogs", "pizza", "boba", "frogs", "gamer", "pro", "noob",
        "wolf", "dragon", "ninja", "chill", "vibes", "cookie", "toast",
        "cheese", "nugget", "kitty", "bunny", "panda", "music", "blox",
    )

    SHORT_HANDLES = (
        "kairo", "sora", "velor", "mira", "talen", "zeno", "koda", "ryker",
        "zyra", "lumi", "nyx", "orion", "lyra", "kylo", "aero", "kyra",
        "riven", "soren", "kael", "juno", "tali", "kora", "dax", "mako",
        "niko", "ren", "yuki", "hiro", "kenji", "tobi", "kuro", "shiro",
    )

    NATURAL_MISSPELLINGS = {
        "cool": ("kool", "kewl", "coool", "cooll"),
        "love": ("luv", "loove", "luvv"),
        "lover": ("luvr", "luver"),
        "boy": ("boi", "boii"),
        "girl": ("grl", "gurl"),
        "dog": ("dawg", "doggo", "doggie"),
        "cat": ("catto", "catt"),
        "kitty": ("kittie", "kity", "k1tty"),
        "bunny": ("bunni", "bunnii", "buny"),
        "gamer": ("gamr", "gmaer", "gamerr"),
        "gaming": ("gamin", "gameing"),
        "player": ("playr", "playa"),
        "plays": ("playz", "playzz"),
        "master": ("mastr", "mastar"),
        "dragon": ("dragn", "drgaon", "dragun"),
        "shadow": ("shadw", "shadwo", "sh4dow"),
        "ninja": ("ninjah", "n1nja", "ninjja"),
        "cheese": ("cheeze", "cheez", "chese"),
        "nugget": ("nuggit", "nuggie", "nuggt"),
        "potato": ("potat0", "potatto", "tato"),
        "waffle": ("waffel", "wafflez", "wafle"),
        "pizza": ("pizzza", "piza"),
        "banana": ("bananna", "banan"),
        "cookie": ("cooki", "cooky", "cookkie"),
        "monkey": ("monke", "monky"),
        "chicken": ("chikn", "chiken"),
        "frog": ("frogg", "froggy", "froggo"),
        "duck": ("ducky", "duckk"),
        "wolf": ("wolfy", "wolfz", "wolff", "w0lf"),
        "bear": ("beary", "bearr"),
        "panda": ("pandaa", "panduh"),
        "ghost": ("gh0st", "ghosty", "ghsot"),
        "frost": ("fr0st", "frozty"),
        "noob": ("n00b", "noobie", "nooby", "nub"),
        "pro": ("pr0", "proo"),
        "king": ("k1ng", "kingg"),
        "queen": ("kween", "queenn"),
        "silly": ("silli", "sily"),
        "cute": ("kyute", "cuute", "cutie"),
        "sleepy": ("sleepi", "sleepyy", "slepy"),
        "happy": ("happi", "hapy"),
        "fluffy": ("fluffi", "flufy"),
        "peachy": ("peachi", "peachyy"),
        "strawberry": ("strawb", "strawberri"),
        "vanilla": ("vanillaa", "vanila"),
        "honey": ("honeyy", "hunny"),
        "cherry": ("cherri", "chery"),
        "milk": ("mylk", "milkk"),
        "angel": ("angell", "ang3l"),
        "dark": ("d4rk", "darkk"),
        "star": ("starr", "st4r"),
        "michael": ("micheal", "mikel"),
        "alex": ("alexx", "alx"),
        "chloe": ("chloee", "khloe"),
        "maya": ("mayaa", "maia"),
        "noah": ("noahh", "noa"),
        "sophia": ("sofia", "sophiaa"),
        "emily": ("emilyy", "emilie"),
        "lucas": ("lukas", "lucass"),
        "jacob": ("jakob",),
        "zack": ("zach", "zak"),
        "its": ("itz", "itzz"),
        "the": ("da", "tha"),
        "that": ("dat",),
        "little": ("lil", "lill"),
        "super": ("supr", "supa"),
        "crazy": ("krazy", "crazzy"),
        "spooky": ("spooki", "sp00ky"),
        "vibes": ("vibez", "v1bez"),
        "cloud": ("cloudii", "cl0ud"),
        "dream": ("dreamii", "dreem"),
        "sweet": ("sweett", "sw33t"),
        "pink": ("pinkk", "p1nk"),
        "baby": ("bby", "babii"),
        "soft": ("sofft", "s0ft"),
        "bored": ("boredd", "bord"),
        "hungry": ("hungri", "hungy"),
        "bacon": ("bakon", "baconn"),
        "toast": ("toasty", "t0ast"),
        "dino": ("dinoo", "d1no"),
        "shark": ("sharky", "sharkk"),
        "tiger": ("tigr", "tigerr"),
        "fox": ("foxy", "foxx"),
        "penguin": ("pengu", "pengwin"),
        "hamster": ("hammy", "hampter"),
        "monster": ("monstr", "monsta"),
        "hunter": ("huntr", "hunta"),
        "legend": ("legnd", "lejend"),
        "awesome": ("awesum", "awsome"),
        "knight": ("knite", "nite"),
        "flame": ("fl4me", "flamz"),
        "berry": ("berri", "berryy"),
        "peach": ("peachi", "peachy"),
    }

    def downloadUngoogledChromium(self):
        system = platform.system()
        page = SessionPage()
        versions = []
        if system == "Windows":
            page.get("https://ungoogled-software.github.io/ungoogled-chromium-binaries/releases/windows/64bit/")
            for x in page.eles("@tag()=li"):
                versionText = x.ele("@tag()=a").text
                versions.append(versionText)
        else:
            print(f"{system} OS is not supported for automated installation yet. Please make sure Ungoogled Chromium is installed in order to use NopeCHA.")
            return
        try:
            versions = list(filter(lambda ver: ver and "." in ver and ver.split(".")[0].isdigit() and int(ver.split(".")[0]) <= 136, versions))
        except (ValueError, IndexError):
            versions = []
        if not versions:
            return "No compatible versions found."
        if system == "Windows":
            unGoogledChromium = f"./lib/ungoogled-chromium_{versions[0]}.1_windows_x64"
            if os.path.exists(unGoogledChromium):
                return
        prompt = input("Would you like to install Ungoogled Chromium for NopeCHA to work? [y/n] (Default: Yes): ")
        if prompt.lower() == "y" or prompt == "" or prompt == "yes":
            if system == "Windows":
                if not os.path.exists(f"{unGoogledChromium}.zip"):
                    print(f"Downloading Ungoogled Chromium version {versions[0]} for Windows...")
                    print("This may take a while, please be patient....\nPlease do not close the program/terminal.")
                    try:
                        url = f"https://github.com/ungoogled-software/ungoogled-chromium-windows/releases/download/{versions[0]}.1/ungoogled-chromium_{versions[0]}.1_windows_x64.zip"
                        r = requests.get(url, stream=True)
                        r.raise_for_status()
                        try:
                            with open(f"{unGoogledChromium}.zip", "wb") as file:
                                for chunk in r.iter_content(chunk_size=1024):
                                    if chunk:
                                        file.write(chunk)
                        finally:
                            r.close()
                        print("Download complete. Proceeding to extract the zip file...")
                    except requests.exceptions.RequestException as e:
                        return f"Download failed: {e}"
                    except PermissionError as e:
                        return f"Permission error: {e}. Please check file permissions or run with administrator privileges."
                    except IOError as e:
                        return f"File I/O error: {e}"
                else:
                    print("Zip file already exists. Proceeding to extract...")
                try:
                    tempExtractDir = f"{unGoogledChromium}_temp"

                    with ZipFile(f"{unGoogledChromium}.zip", 'r') as browserObject:
                        browserObject.extractall(tempExtractDir)

                    extractedItems = os.listdir(tempExtractDir)
                    if len(extractedItems) == 1 and os.path.isdir(os.path.join(tempExtractDir, extractedItems[0])):
                        shutil.move(os.path.join(tempExtractDir, extractedItems[0]), unGoogledChromium)
                        os.rmdir(tempExtractDir)
                    else:
                        os.makedirs(unGoogledChromium, exist_ok=True)
                        for item in extractedItems:
                            shutil.move(os.path.join(tempExtractDir, item), os.path.join(unGoogledChromium, item))
                        os.rmdir(tempExtractDir)

                    print("Extraction complete. Deleting zip file...")
                    os.remove(f"{unGoogledChromium}.zip")
                    return "Ungoogled Chromium has been downloaded successfully."
                except Exception as e:
                    try:
                        os.remove(f"{unGoogledChromium}.zip")
                        if 'tempExtractDir' in locals() and os.path.exists(tempExtractDir):
                            shutil.rmtree(tempExtractDir)
                    except Exception:
                        pass
                    return f"Extraction failed: {e}"
        else:
            return "Download cancelled by user."

    def returnUngoogledChromiumPath(self):
        system = platform.system()
        page = SessionPage()
        versions = []
        if system == "Windows":
            page.get("https://ungoogled-software.github.io/ungoogled-chromium-binaries/releases/windows/64bit/")
            for x in page.eles("@tag()=li"):
                versionText = x.ele("@tag()=a").text
                versions.append(versionText)
            try:
                versions = list(filter(lambda ver: ver and "." in ver and ver.split(".")[0].isdigit() and int(ver.split(".")[0]) <= 136, versions))
            except (ValueError, IndexError):
                versions = []
            if not versions:
                print("No compatible versions found.")
                return
            if system == "Windows":
                unGoogledChromium = f"./lib/ungoogled-chromium_{versions[0]}.1_windows_x64"
                return unGoogledChromium
        else:
            return None

    def usernameCreator(self, nameFormat=None, scrambled=False, birthday=None):
        counter = 0
        maxAttempts = 100
        if birthday is None:
            now = datetime.now()
            birthday = f"{now.month:02d}/{now.day:02d}/{now.year - 19}"
        encoded_birthday = birthday.replace("/", "%2F")

        for attempt in range(maxAttempts):
            try:
                if nameFormat:
                    username = f"{nameFormat}_{counter}"
                    counter += 1
                else:
                    if scrambled is True:
                        username = self.generateUsername(scrambled=True)
                    else:
                        username = self.generateUsername(scrambled=False)

                try:
                    resp = requests.get(
                        f"https://auth.roblox.com/v2/usernames/validate?request.username={username}&request.birthday={encoded_birthday}&request.context=Signup",
                        timeout=10
                    )
                    if resp.status_code == 429:
                        print("Username validation rate limited (HTTP 429). Waiting 2s...")
                        time.sleep(2)
                        continue
                    r = resp.json()
                except (requests.exceptions.RequestException, ValueError, KeyError) as e:
                    print(f"Error validating username {username}: {e}")
                    continue

                if r.get("code") == 0:
                    return username
                else:
                    if nameFormat and attempt >= maxAttempts - 1:
                        return self.generateUsername(scrambled=True)
                    continue
            except Exception as e:
                print(f"Error validating username: {e}")
                if attempt >= maxAttempts - 1:
                    return self.generateUsername(scrambled=True)
                continue

        return self.generateUsername(scrambled=True)

    async def checkUpdate(self):
        try:
            resp = requests.get(
                "https://api.github.com/repos/qing762/roblox-auto-signup/releases/latest",
                timeout=10
            )
            resp.raise_for_status()
            response_data = resp.json()
            latestVer = response_data.get("tag_name", "unknown")

            if getattr(sys, 'frozen', False):
                try:
                    import version  # type: ignore
                    currentVer = version.__version__
                except ImportError:
                    currentVer = "unknown"
            else:
                try:
                    with open("version.txt", "r", encoding="utf-8") as file:
                        currentVer = file.read().strip()
                except FileNotFoundError:
                    currentVer = "unknown"

            if currentVer != "unknown" and currentVer < latestVer:
                print(f"Update available: {latestVer} (Current version: {currentVer})\nYou can download the latest version from: https://github.com/qing762/roblox-auto-signup/releases/latest")
                return currentVer
            else:
                print(f"You are running the latest version: {currentVer}")
                return currentVer
        except requests.exceptions.Timeout:
            print("Update check timed out. Continuing with current version.")
            return "unknown"
        except requests.exceptions.RequestException as e:
            print(f"Failed to check for updates: {e}")
            return "unknown"
        except Exception as e:
            print(f"An error occurred during update check: {e}")
            return "unknown"

    def generatePassword(self, length=16):
        if length not in (8, 16, 32):
            raise ValueError("Password length must be 8, 16, or 32.")

        uppercase = string.ascii_uppercase
        lowercase = string.ascii_lowercase
        digits = string.digits
        special = "!@#$%^&*.-_+=?"
        all_chars = uppercase + lowercase + digits + special

        password_chars = [
            secrets.choice(uppercase),
            secrets.choice(lowercase),
            secrets.choice(digits),
            secrets.choice(special),
        ]
        password_chars.extend(secrets.choice(all_chars) for _ in range(length - len(password_chars)))
        secrets.SystemRandom().shuffle(password_chars)
        return "".join(password_chars)

    async def checkPassword(self, username, password):
        try:
            token = requests.post("https://auth.roblox.com/v2/login", headers={"User-Agent": "Mozilla/5.0"}, timeout=10).headers.get("x-csrf-token")
            data = {
                "username": username,
                "password": password
            }
            headers = {
                "accept": "application/json, text/plain, */*",
                "accept-encoding": "gzip, deflate, br, zstd",
                "accept-language": "en-US,en;q=0.6",
                "content-type": "application/json;charset=UTF-8",
                "origin": "https://www.roblox.com",
                "referer": "https://www.roblox.com",
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36",
                "x-csrf-token": token
            }
            try:
                resp = requests.post("https://auth.roblox.com/v2/passwords/validate", json=data, headers=headers, timeout=10).json()
                if resp.get("code") == 0:
                    return "\nPassword is valid"
                else:
                    return f"\nPassword does not meet the requirements: {resp.get('message', 'Unknown error')}"
            except (requests.exceptions.RequestException, ValueError, KeyError) as e:
                return f"\nPassword validation failed: {e}"
        except Exception as e:
            return f"\nPassword validation error: {e}"

    async def customization(self, tab):
        try:
            tab.listen.start('https://avatar.roblox.com/v1/avatar-inventory?sortOption=recentAdded&pageLimit=50')
            tab.get("https://www.roblox.com/my/avatar")
            result = tab.listen.wait(timeout=10)
            content = result.response.body
            assetDict = {}
            for item in content.get('avatarInventoryItems', []):
                if 'itemCategory' in item and 'itemSubType' in item['itemCategory']:
                    assetType = item["itemCategory"]["itemSubType"]
                    if assetType not in assetDict:
                        assetDict[assetType] = []
                    assetDict[assetType].append(item)
            tab.listen.stop()

            selectedAssets = {}
            for assetType, assets in assetDict.items():
                selectedAssets[assetType] = random.choice(assets)

            for assetType, asset in selectedAssets.items():
                try:
                    for z in tab.ele(".hlist item-cards-stackable").eles("tag:li"):
                        if z.ele("tag:a").attr("data-item-name") == asset.get("itemName"):
                            z.ele("tag:a").click()
                            break
                except Exception as e:
                    print(f"Warning: Could not click asset {asset.get('itemName', 'unknown')}: {e}")
        except Exception as e:
            print(f"Warning: Avatar customization failed: {e}")
            return

        bodyType = random.choice([i for i in range(0, 101, 5)])
        try:
            tab.run_js_loaded(f'document.getElementById("body type-scale").value = {bodyType};')
            tab.run_js_loaded('document.getElementById("body type-scale").dispatchEvent(new Event("input"));')
        except errors.JavaScriptError:
            tab.run_js_loaded(f'''
                var slider = document.querySelector('input[aria-label="Body Type Scale"]');
                if (slider) {{
                    var muiSlider = slider.closest('.MuiSlider-root');
                    var rect = muiSlider.getBoundingClientRect();
                    var targetValue = {bodyType};
                    var percentage = targetValue / 100;
                    var targetX = rect.left + (rect.width * percentage);
                    var targetY = rect.top + (rect.height / 2);

                    muiSlider.dispatchEvent(new MouseEvent('mousedown', {{
                        bubbles: true,
                        clientX: targetX,
                        clientY: targetY,
                        button: 0
                    }}));

                    var nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                    nativeInputValueSetter.call(slider, targetValue);

                    slider.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    slider.dispatchEvent(new Event('change', {{ bubbles: true }}));

                    muiSlider.dispatchEvent(new MouseEvent('mouseup', {{
                        bubbles: true,
                        clientX: targetX,
                        clientY: targetY,
                        button: 0
                    }}));
                }}
            ''')
            await asyncio.sleep(2)

    def testProxy(self, proxy):
        if not proxy or not proxy.strip():
            return False, "Empty proxy provided"

        try:

            proxy = proxy.strip()

            if not proxy.startswith(('http://', 'https://', 'socks4://', 'socks5://')):
                if re.match(r'^\d+\.\d+\.\d+\.\d+:\d+$', proxy):
                    proxy = "http://" + proxy
                else:
                    return False, f"Invalid proxy format: {proxy}. Expected format: protocol://host:port or IP:PORT"

            if any(char in proxy for char in ['&', '|', ';', '$', '`', '(', ')', '<', '>']):
                return False, f"Proxy contains invalid characters: {proxy}"

            response = requests.get("http://www.google.com", proxies={"http": proxy, "https": proxy}, timeout=10)
            if response.status_code == 200:
                return True, f"Proxy {proxy} is working"
            else:
                return False, f"Proxy {proxy} returned status code {response.status_code}"
        except requests.exceptions.Timeout:
            return False, f"Proxy {proxy} timed out"
        except requests.exceptions.ConnectionError:
            return False, f"Proxy {proxy} connection failed"
        except Exception as e:
            return False, f"Proxy {proxy} test failed: {str(e)}"

    MAIL_PROVIDERS = (
        "mail_tm",
        "tempmail_lol",
        "maildrop",
        "guerrillamail",
        "mail_gw",
    )

    MAIL_API_BASES = {
        "mail_tm": "https://api.mail.tm",
        "mail_gw": "https://api.mail.gw",
    }

    def _getEmailDomains(self, api_base):
        response = requests.get(
            f"{api_base}/domains",
            headers={"accept": "application/ld+json"},
            timeout=(5, 10),
        )
        response.raise_for_status()
        data = response.json()
        if isinstance(data, list):
            members = data
        else:
            members = data.get("hydra:member") or data.get("member") or []
        return [
            item["domain"]
            for item in members
            if isinstance(item, dict) and item.get("domain") and item.get("isActive", True)
        ]

    def _buildEmailLocalPart(self):
        email_base = re.sub(r'[^a-z0-9]', '', self.generateUsername(scrambled=False).lower())
        if len(email_base) < 10 or not any(ch.isdigit() for ch in email_base):
            email_base += str(random.randint(100, 9999))
        return email_base[:24]

    def _createMailTmStyleEmail(self, provider, password):
        api_base = self.MAIL_API_BASES[provider]
        headers = {
            "accept": "application/ld+json",
            "Content-Type": "application/json",
        }
        domainList = self._getEmailDomains(api_base)
        if not domainList:
            raise Exception("No domains available")

        domain = random.choice(domainList)
        address = f"{self._buildEmailLocalPart()}@{domain}"

        emailID = requests.post(
            f"{api_base}/accounts",
            json={"address": address, "password": password},
            headers=headers,
            timeout=(5, 10),
        )
        if emailID.status_code != 201:
            raise Exception(f"HTTP {emailID.status_code} creating account")

        emailID_data = emailID.json()
        account_id = emailID_data.get("id")
        if not account_id:
            raise Exception("Account ID missing in response")

        token_response = requests.post(
            f"{api_base}/token",
            json={"address": address, "password": password},
            headers=headers,
            timeout=(5, 10),
        )
        if token_response.status_code != 200:
            raise Exception(f"Token request failed with status {token_response.status_code}")

        token = token_response.json().get("token")
        if not token:
            raise Exception("Token not found in response")

        self._email_sessions[address] = {
            "provider": provider,
            "api_base": api_base,
            "token": token,
            "password": password,
            "id": account_id,
        }
        return address, password, token, emailID

    def _createTempMailLolEmail(self, password):
        resp = requests.post(
            "https://api.tempmail.lol/v2/inbox/create",
            json={},
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            timeout=(5, 10),
        )
        if resp.status_code not in (200, 201):
            raise Exception(f"HTTP {resp.status_code} creating inbox")
        data = resp.json()
        address = data.get("address")
        token = data.get("token")
        if not address or not token:
            raise Exception("Missing address or token in response")

        self._email_sessions[address] = {
            "provider": "tempmail_lol",
            "token": token,
            "messages": [],
        }
        return address, token, token, token

    def _createMaildropEmail(self, password):
        mailbox = self._buildEmailLocalPart()
        query = "query ($mailbox: String!) { inbox(mailbox: $mailbox) { id } }"
        resp = requests.post(
            "https://api.maildrop.cc/graphql",
            json={"query": query, "variables": {"mailbox": mailbox}},
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            timeout=(5, 10),
        )
        resp.raise_for_status()
        payload = resp.json()
        if "errors" in payload or "data" not in payload:
            raise Exception(f"GraphQL error: {payload.get('errors')}")

        address = f"{mailbox}@maildrop.cc"
        self._email_sessions[address] = {
            "provider": "maildrop",
            "mailbox": mailbox,
        }
        return address, "N/A (maildrop.cc)", mailbox, mailbox

    def _createGuerrillaMailEmail(self, password):
        http_session = requests.Session()
        resp = http_session.get(
            "https://api.guerrillamail.com/ajax.php",
            params={"f": "get_email_address", "lang": "en"},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=(5, 10),
        )
        resp.raise_for_status()
        data = resp.json()
        address = data.get("email_addr")
        sid_token = data.get("sid_token")
        if not address or not sid_token:
            raise Exception("Missing email_addr or sid_token in response")

        self._email_sessions[address] = {
            "provider": "guerrillamail",
            "session": http_session,
            "sid_token": sid_token,
        }
        return address, sid_token, sid_token, sid_token

    async def generateEmail(self, password=None):
        if password is None:
            password = self.generatePassword()
        if not hasattr(self, "_email_sessions"):
            self._email_sessions = {}

        providers = list(self.MAIL_PROVIDERS)
        preferred = getattr(self, "_preferred_mail_provider", None)
        if preferred in providers:
            providers.remove(preferred)
            providers.insert(0, preferred)

        maxRetries = 3
        last_summary = "No providers succeeded"

        for attempt in range(maxRetries):
            attempt_errors = []
            for provider in providers:
                try:
                    if provider in self.MAIL_API_BASES:
                        result = self._createMailTmStyleEmail(provider, password)
                    elif provider == "tempmail_lol":
                        result = self._createTempMailLolEmail(password)
                    elif provider == "maildrop":
                        result = self._createMaildropEmail(password)
                    elif provider == "guerrillamail":
                        result = self._createGuerrillaMailEmail(password)
                    else:
                        continue
                    self._preferred_mail_provider = provider
                    return result
                except Exception as e:
                    attempt_errors.append(f"{provider}: {e}")
                    continue

            last_summary = " | ".join(attempt_errors) if attempt_errors else "No providers succeeded"
            if attempt < maxRetries - 1:
                print(f"Error creating email ({last_summary}). Retrying attempt {attempt + 2}/{maxRetries}...")
                await asyncio.sleep(3)

        raise Exception(f"Failed to create email after {maxRetries} attempts: {last_summary}")

    @staticmethod
    def _normalizeHtmlField(html_val):
        if isinstance(html_val, list):
            return html_val
        if isinstance(html_val, str) and html_val:
            return [html_val]
        return []

    def fetchVerification(self, address=None, password=None, emailID=None):
        if not address or not password or not emailID:
            raise ValueError("Address, password, and emailID must be provided.")
        if not hasattr(self, "_email_sessions"):
            self._email_sessions = {}

        session = self._email_sessions.get(address)
        if session is None:
            provider = getattr(self, "_preferred_mail_provider", "mail_tm")
            api_base = self.MAIL_API_BASES.get(provider, self.MAIL_API_BASES["mail_tm"])
            json_headers = {
                "accept": "application/ld+json",
                "Content-Type": "application/json",
            }
            token_resp = requests.post(
                f"{api_base}/token",
                json={"address": address, "password": password},
                headers=json_headers,
                timeout=(5, 10),
            )
            token_resp.raise_for_status()
            session = {
                "provider": provider if provider in self.MAIL_API_BASES else "mail_tm",
                "api_base": api_base,
                "token": token_resp.json()["token"],
                "password": password,
            }
            self._email_sessions[address] = session

        provider = session.get("provider", "mail_tm")

        if provider == "tempmail_lol":
            resp = requests.get(
                "https://api.tempmail.lol/v2/inbox",
                params={"token": session["token"]},
                headers={"Accept": "application/json"},
                timeout=(5, 10),
            )
            resp.raise_for_status()
            emails = resp.json().get("emails") or []
            for item in emails:
                text_body = item.get("body") or ""
                html_list = self._normalizeHtmlField(item.get("html"))
                session["messages"].append(SimpleNamespace(
                    id_=str(item.get("date", "")),
                    from_=item.get("from"),
                    to=item.get("to"),
                    subject=item.get("subject"),
                    intro=text_body[:120],
                    text=text_body if text_body else (html_list[0] if html_list else ""),
                    html=html_list,
                    data=item,
                ))
            return list(session["messages"])

        if provider == "maildrop":
            mailbox = session["mailbox"]
            list_query = "query ($mailbox: String!) { inbox(mailbox: $mailbox) { id headerfrom subject date } }"
            resp = requests.post(
                "https://api.maildrop.cc/graphql",
                json={"query": list_query, "variables": {"mailbox": mailbox}},
                headers={"Content-Type": "application/json", "Accept": "application/json"},
                timeout=(5, 10),
            )
            resp.raise_for_status()
            inbox_items = (resp.json().get("data") or {}).get("inbox") or []
            messages = []
            msg_query = "query ($mailbox: String!, $id: String!) { message(mailbox: $mailbox, id: $id) { id headerfrom subject date data html } }"
            for item in inbox_items:
                msg_id = item.get("id")
                if not msg_id:
                    continue
                msg_resp = requests.post(
                    "https://api.maildrop.cc/graphql",
                    json={"query": msg_query, "variables": {"mailbox": mailbox, "id": msg_id}},
                    headers={"Content-Type": "application/json", "Accept": "application/json"},
                    timeout=(5, 10),
                )
                if msg_resp.status_code != 200:
                    continue
                full_msg = (msg_resp.json().get("data") or {}).get("message") or {}
                html_list = self._normalizeHtmlField(full_msg.get("html"))
                raw_data = full_msg.get("data") or ""
                messages.append(SimpleNamespace(
                    id_=msg_id,
                    from_=full_msg.get("headerfrom") or item.get("headerfrom"),
                    to=address,
                    subject=full_msg.get("subject") or item.get("subject"),
                    intro=(full_msg.get("subject") or "")[:120],
                    text=html_list[0] if html_list else raw_data,
                    html=html_list,
                    data=full_msg,
                ))
            return messages

        if provider == "guerrillamail":
            http_session = session["session"]
            sid_token = session["sid_token"]
            resp = http_session.get(
                "https://api.guerrillamail.com/ajax.php",
                params={"f": "check_email", "seq": "0", "sid_token": sid_token},
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=(5, 10),
            )
            resp.raise_for_status()
            mail_list = resp.json().get("list") or []
            messages = []
            for item in mail_list:
                mail_id = str(item.get("mail_id", ""))
                mail_from = str(item.get("mail_from", ""))
                if not mail_id or mail_id == "1" or "guerrillamail" in mail_from.lower():
                    continue
                msg_resp = http_session.get(
                    "https://api.guerrillamail.com/ajax.php",
                    params={"f": "fetch_email", "email_id": mail_id, "sid_token": sid_token},
                    headers={"User-Agent": "Mozilla/5.0"},
                    timeout=(5, 10),
                )
                if msg_resp.status_code != 200:
                    continue
                full_msg = msg_resp.json()
                mail_body = full_msg.get("mail_body") or ""
                html_list = self._normalizeHtmlField(mail_body)
                messages.append(SimpleNamespace(
                    id_=mail_id,
                    from_=full_msg.get("mail_from") or mail_from,
                    to=address,
                    subject=full_msg.get("mail_subject") or item.get("mail_subject"),
                    intro=item.get("mail_excerpt") or "",
                    text=mail_body,
                    html=html_list,
                    data=full_msg,
                ))
            return messages

        # mail.tm / mail.gw
        api_base = session["api_base"]
        json_headers = {
            "accept": "application/ld+json",
            "Content-Type": "application/json",
        }
        auth_headers = {
            "accept": "application/ld+json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {session['token']}",
        }

        resp = requests.get(f"{api_base}/messages?page=1", headers=auth_headers, timeout=(5, 10))
        if resp.status_code == 401:
            token_resp = requests.post(
                f"{api_base}/token",
                json={"address": address, "password": password},
                headers=json_headers,
                timeout=(5, 10),
            )
            token_resp.raise_for_status()
            session["token"] = token_resp.json()["token"]
            auth_headers["Authorization"] = f"Bearer {session['token']}"
            resp = requests.get(f"{api_base}/messages?page=1", headers=auth_headers, timeout=(5, 10))

        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list):
            members = data
        else:
            members = data.get("hydra:member") or data.get("member") or []

        messages = []
        for message_data in members:
            msg_id = message_data.get("id")
            if not msg_id:
                continue
            msg_resp = requests.get(f"{api_base}/messages/{msg_id}", headers=auth_headers, timeout=(5, 10))
            if msg_resp.status_code != 200:
                continue
            full_msg = msg_resp.json()
            messages.append(SimpleNamespace(
                id_=msg_id,
                from_=message_data.get("from"),
                to=message_data.get("to"),
                subject=message_data.get("subject"),
                intro=message_data.get("intro"),
                text=full_msg.get("text"),
                html=self._normalizeHtmlField(full_msg.get("html")),
                data=message_data,
            ))
        return messages

    def _loadWordLists(self):
        if hasattr(self, '_word_lists'):
            return self._word_lists

        def load_words(relative_path, fallback):
            try:
                with open(getResourcePath(relative_path), 'r', encoding='utf-8') as f:
                    raw_words = f.read().split()
                cleaned = sorted({
                    w.strip().lower()
                    for w in raw_words
                    if w.strip().isalpha() and 3 <= len(w.strip()) <= 10
                })
                if cleaned:
                    return cleaned
            except Exception:
                pass
            return list(fallback)

        self._word_lists = {
            "verbs": load_words('lib/verbs.txt', self.DEFAULT_VERBS),
            "nouns": load_words('lib/nouns.txt', self.DEFAULT_NOUNS),
            "adjectives": load_words('lib/adjectives.txt', self.DEFAULT_ADJECTIVES),
        }
        return self._word_lists

    @staticmethod
    def _isValidRobloxUsername(username, min_length=5):
        return (
            min_length <= len(username) <= 20
            and bool(re.fullmatch(r'[A-Za-z0-9_]+', username))
            and username.count('_') <= 1
            and not username.startswith('_')
            and not username.endswith('_')
            and not username.isdigit()
            and sum(ch.isalpha() for ch in username) >= 2
            and "roblox" not in username.lower()
        )

    @staticmethod
    def _randomDateOrNumber(allow_empty=True, min_digits=1, prefer_year=False):
        if allow_empty and random.random() < 0.18:
            return ""

        if prefer_year:
            weights = [46, 20, 14, 10, 10, 0]
        elif min_digits >= 2:
            weights = [30, 24, 13, 15, 18, 0]
        else:
            weights = [28, 22, 12, 14, 16, 8]

        kind = random.choices(
            ["full_year", "short_year_or_two", "birthday", "lazy_run", "random_tail", "single"],
            weights=weights,
            k=1
        )[0]

        if kind == "full_year":
            year_pool = (
                [2007, 2008]
                + [2009, 2010] * 2
                + [2011, 2012, 2013, 2014] * 4
                + [2015, 2016] * 2
                + [2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
            )
            return str(random.choice(year_pool))

        if kind == "short_year_or_two":
            roll = random.random()
            if roll < 0.55:
                return random.choice(["07", "08", "09", "10", "11", "12", "13", "14", "15", "16"])
            elif roll < 0.78:
                return random.choice(["99", "00", "01", "05", "06", "17", "21", "22", "23", "24", "25", "42", "64", "77", "88"])
            return str(random.randint(10, 99))

        if kind == "birthday":
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            if random.random() < 0.55:
                return f"{month:02d}{day:02d}"
            return f"{month}{day:02d}"

        if kind == "lazy_run":
            return random.choice([
                "123", "1234", "12345", "321", "007", "000", "111", "222",
                "333", "444", "555", "777", "888", "999", "101", "202", "404",
                "456", "678", "2000", "3000", "9000", "1212", "1313",
            ])

        if kind == "random_tail":
            roll = random.random()
            if roll < 0.45:
                return str(random.randint(100, 999))
            elif roll < 0.78:
                return str(random.randint(1000, 9999))
            return str(random.randint(10000, 99999))

        return str(random.randint(1, 9))

    def _mutateWord(self, word, allow_typo=True, allow_stretch=True, allow_leet=True):
        lower = word.lower()
        options = []

        if lower in self.NATURAL_MISSPELLINGS:
            options.append(("curated", 50))
        if allow_stretch and len(lower) >= 3 and lower[-1] in "aeiouxyknsz":
            options.append(("stretch", 24))
        if allow_typo and len(lower) >= 5:
            options.append(("typo", 16))
        if allow_leet and len(lower) >= 4 and any(ch in "oeia" for ch in lower):
            options.append(("leet", 10))

        if not options:
            return lower

        choices, weights = zip(*options)
        mode = random.choices(choices, weights=weights, k=1)[0]

        if mode == "curated":
            return random.choice(self.NATURAL_MISSPELLINGS[lower])

        if mode == "stretch":
            last = lower[-1]
            extra = 1 if random.random() < 0.72 else 2
            return lower + (last * extra)

        if mode == "typo":
            typo_type = random.random()
            if typo_type < 0.55:
                idx = random.randint(1, len(lower) - 3)
                if lower[idx] != lower[idx + 1]:
                    return lower[:idx] + lower[idx + 1] + lower[idx] + lower[idx + 2:]
            if typo_type < 0.80:
                idx = random.randint(1, len(lower) - 2)
                return lower[:idx] + lower[idx] + lower[idx:]
            vowels = [i for i in range(1, len(lower) - 1) if lower[i] in "aeiou"]
            if vowels:
                idx = random.choice(vowels)
                return lower[:idx] + lower[idx + 1:]
            return lower

        return self._applyLeetSpeak(lower, max_replacements=1)

    @staticmethod
    def _applyLeetSpeak(text, max_replacements=2):
        chars = list(text)
        alpha_count = sum(ch.isalpha() for ch in chars)
        if alpha_count < 4:
            return text

        target_roll = random.random()
        if max_replacements >= 3 and alpha_count >= 8 and target_roll < 0.10:
            target = 3
        elif max_replacements >= 2 and alpha_count >= 6 and target_roll < 0.40:
            target = 2
        else:
            target = 1

        replaced = 0

        # Naturally replace doubled vowels together (e.g., cool -> c00l, sleepy -> sl33py)
        double_pairs = {"oo": "00", "ee": "33", "ii": "11"}
        pair_positions = [
            i for i in range(len(chars) - 1)
            if (chars[i] + chars[i + 1]).lower() in double_pairs
        ]
        if pair_positions and random.random() < 0.60:
            idx = random.choice(pair_positions)
            pair = double_pairs[(chars[idx] + chars[idx + 1]).lower()]
            chars[idx], chars[idx + 1] = pair[0], pair[1]
            replaced += 1

        leet_weights = {
            "o": ("0", 4),
            "e": ("3", 4),
            "i": ("1", 4),
            "a": ("4", 4),
            "s": ("5", 1),
            "t": ("7", 1),
        }

        while replaced < target:
            remaining_alpha = sum(ch.isalpha() for ch in chars)
            if remaining_alpha <= 3:
                break
            candidates = []
            weights = []
            for idx, ch in enumerate(chars):
                lower_ch = ch.lower()
                if lower_ch in leet_weights:
                    candidates.append(idx)
                    weights.append(leet_weights[lower_ch][1])
            if not candidates:
                break
            pick = random.choices(candidates, weights=weights, k=1)[0]
            chars[pick] = leet_weights[chars[pick].lower()][0]
            replaced += 1

        return "".join(chars)

    @staticmethod
    def _styleParts(
        parts,
        number="",
        prefix_mode=False,
        tag_suffix=False,
        allow_all_caps=True,
        allow_mid_number=True,
    ):
        if len(parts) == 1:
            word = parts[0]
            case_roll = random.random()
            if allow_all_caps and case_roll < 0.08:
                word = word.upper()
            elif case_roll < 0.38:
                word = word.capitalize()
            if (
                number
                and not prefix_mode
                and "_" not in word
                and len(number) <= 4
                and number in ("777", "404", "007", "999", "123", "101", "2011", "2012", "2013", "2014", "2015")
                and random.random() < 0.08
            ):
                sep = "_" if random.random() < 0.45 else ""
                candidate = f"{number}{sep}{word}"
                return f"{number}{word}" if len(candidate) > 20 and sep else candidate
            sep = "_" if (number and "_" not in word and random.random() < 0.20) else ""
            candidate = f"{word}{sep}{number}"
            if len(candidate) > 20 and sep:
                candidate = f"{word}{number}"
            return candidate

        first, second = parts[0], parts[1]
        has_existing_sep = ("_" in first) or ("_" in second)
        avoid_triple = len(first) >= 2 and len(second) >= 1 and first[-2:].lower() == second[0].lower() * 2

        if tag_suffix:
            use_sep = (not has_existing_sep) and (avoid_triple or random.random() < 0.65)
            sep = "_" if use_sep else ""
            styled_first = first.capitalize() if random.random() < 0.28 else first
            styled_second = second
        elif prefix_mode and first in ("o", "ii"):
            sep = "_" if (first == "ii" and not has_existing_sep and random.random() < 0.45) else ""
            styled_first = first
            styled_second = second.capitalize() if not sep else second
        elif prefix_mode:
            use_sep = (not has_existing_sep) and (avoid_triple or random.random() < 0.26)
            sep = "_" if use_sep else ""
            case_roll = random.random()
            if case_roll < 0.62:
                styled_first, styled_second = first, second
            elif case_roll < 0.88:
                styled_first, styled_second = first, second.capitalize()
            else:
                styled_first, styled_second = first.capitalize(), second.capitalize()
        else:
            use_sep = (not has_existing_sep) and (avoid_triple or random.random() < 0.20)
            sep = "_" if use_sep else ""
            case_roll = random.random()
            if allow_all_caps and case_roll < 0.06:
                styled_first, styled_second = first.upper(), second.upper()
            elif case_roll < 0.64:
                styled_first, styled_second = first, second
            elif case_roll < 0.82:
                styled_first, styled_second = first.capitalize(), second.capitalize()
            elif case_roll < 0.93:
                styled_first, styled_second = first, second.capitalize()
            else:
                styled_first, styled_second = first.capitalize(), second

        base = f"{styled_first}{sep}{styled_second}"
        if not number:
            return base

        can_place_mid = (
            allow_mid_number
            and 1 <= len(number) <= 4
            and not (prefix_mode and first in ("o", "ii"))
            and not has_existing_sep
        )
        mid_chance = 0.36 if tag_suffix else 0.24
        if can_place_mid and random.random() < mid_chance:
            if tag_suffix:
                mid_sep = "_" if random.random() < 0.62 else ""
                candidate = f"{styled_first}{number}{mid_sep}{styled_second}"
            else:
                sep_roll = random.random()
                if sep_roll < 0.68:
                    candidate = f"{styled_first}{number}{styled_second}"
                elif sep_roll < 0.90:
                    candidate = f"{styled_first}{number}_{styled_second}"
                else:
                    candidate = f"{styled_first}_{number}{styled_second}"
            if len(candidate) > 20:
                candidate = f"{styled_first}{number}{styled_second}"
            if len(candidate) > 20:
                candidate = base
            return candidate

        num_sep = "_" if ("_" not in base and random.random() < 0.10) else ""
        candidate = f"{base}{num_sep}{number}"
        if len(candidate) > 20 and num_sep:
            candidate = f"{base}{number}"
        if len(candidate) > 20 and sep and not avoid_triple:
            candidate = f"{styled_first}{styled_second}{number}"
        if len(candidate) > 20:
            candidate = base
        return candidate

    def _generateNaturalUsername(self):
        words = self._loadWordLists()
        nouns = words["nouns"]
        verbs = words["verbs"]

        patterns = [
            "name_initial_date",
            "name_number",
            "themed_adj_noun",
            "casual_role",
            "name_gamer_suffix",
            "prefix_combo",
            "short_phrase",
            "aesthetic_soft",
            "name_favorite",
            "number_bridge",
            "wrapped_classic",
            "initials_date",
            "verb_noun",
            "short_handle",
        ]
        weights = [14, 12, 12, 11, 10, 8, 8, 6, 5, 5, 3, 2, 2, 2]

        for _ in range(40):
            pattern = random.choices(patterns, weights=weights, k=1)[0]
            prefix_mode = False
            tag_suffix = False
            allow_all_caps = True
            allow_mid_number = True
            allow_leet_pass = True
            prefer_year = False
            min_digits = 1

            if pattern == "name_initial_date":
                allow_leet_pass = False
                name = random.choice(self.NATURAL_NAMES)
                if random.random() < 0.18:
                    name = self._mutateWord(name, allow_typo=False, allow_stretch=True, allow_leet=False)
                initial = random.choice(self.LAST_INITIALS)
                if random.random() < 0.25:
                    parts = [f"{name}_{initial}"]
                else:
                    parts = [f"{name}{initial}"]
                prefer_year = True
                min_digits = 2
                allow_empty_num = False

            elif pattern == "name_number":
                allow_leet_pass = random.random() < 0.20
                name = random.choice(self.NATURAL_NAMES)
                if random.random() < 0.25:
                    name = self._mutateWord(name, allow_typo=False, allow_stretch=True, allow_leet=False)
                parts = [name]
                prefer_year = True
                min_digits = 2
                allow_empty_num = False

            elif pattern == "themed_adj_noun":
                adj_pool, noun_pool = random.choice(self.THEMED_PAIRS)
                adj = random.choice(adj_pool)
                noun = random.choice(noun_pool)
                if adj == noun:
                    continue
                if random.random() < 0.30:
                    if random.random() < 0.5:
                        adj = self._mutateWord(adj)
                    else:
                        noun = self._mutateWord(noun)
                parts = [adj, noun]
                allow_empty_num = (len(adj) + len(noun)) >= 10

            elif pattern == "casual_role":
                base = random.choice(self.ROLE_BASES)
                ending = random.choice(self.ROLE_ENDINGS)
                if base == ending:
                    continue
                if random.random() < 0.28:
                    if random.random() < 0.55:
                        base = self._mutateWord(base)
                    else:
                        ending = self._mutateWord(ending, allow_typo=False)
                parts = [base, ending]
                prefer_year = random.random() < 0.45
                allow_empty_num = (len(base) + len(ending)) >= 11

            elif pattern == "name_gamer_suffix":
                name = random.choice(self.NATURAL_NAMES)
                suffix = random.choice(self.GAMER_NAME_SUFFIXES)
                tag_suffix = suffix in self.TAG_SUFFIXES
                if random.random() < 0.16:
                    name = self._mutateWord(name, allow_typo=False, allow_stretch=True, allow_leet=False)
                parts = [name, suffix]
                prefer_year = random.random() < 0.40
                allow_empty_num = (len(name) + len(suffix)) >= 10

            elif pattern == "prefix_combo":
                prefix_mode = True
                allow_all_caps = False
                if random.random() < 0.55:
                    prefix = random.choice(self.NAME_PREFIXES)
                    target = random.choice(self.NATURAL_NAMES)
                    if random.random() < 0.22:
                        target = self._mutateWord(target, allow_typo=False, allow_stretch=True, allow_leet=False)
                else:
                    prefix = random.choice(self.NOUN_PREFIXES)
                    target = random.choice(nouns)
                    if random.random() < 0.25:
                        target = self._mutateWord(target)
                parts = [prefix, target]
                prefer_year = random.random() < 0.40
                allow_empty_num = (len(prefix) + len(target)) >= 9

            elif pattern == "short_phrase":
                allow_all_caps = False
                lead, tail_opts = random.choice(self.PHRASE_TEMPLATES)
                if tail_opts is None:
                    tail = random.choice(self.NATURAL_NAMES)
                else:
                    tail = random.choice(tail_opts)
                if tail:
                    if "_" not in lead and random.random() < 0.22:
                        phrase = f"{lead}_{tail}"
                    else:
                        phrase = f"{lead}{tail}"
                else:
                    phrase = lead
                parts = [phrase]
                prefer_year = random.random() < 0.50
                allow_empty_num = len(phrase) >= 10 or any(ch.isdigit() for ch in phrase)

            elif pattern == "aesthetic_soft":
                allow_all_caps = False
                allow_mid_number = random.random() < 0.35
                aes_adj, aes_noun = self.THEMED_PAIRS[4]
                roll = random.random()
                if roll < 0.40:
                    w1 = random.choice(("luv", "iluv", "soft", "peachy", "sweet", "angel", "starry", "dreamii"))
                    w2 = random.choice(self.NATURAL_NAMES)
                    if random.random() < 0.30:
                        w2 = self._mutateWord(w2, allow_typo=False, allow_stretch=True, allow_leet=False)
                    parts = [w1, w2]
                else:
                    w1 = random.choice(aes_adj)
                    w2 = random.choice(aes_noun)
                    if w1 == w2:
                        continue
                    if random.random() < 0.35:
                        w1 = self._mutateWord(w1, allow_typo=False, allow_stretch=True, allow_leet=True)
                    parts = [w1, w2]
                allow_empty_num = (len(parts[0]) + len(parts[1])) >= 9

            elif pattern == "name_favorite":
                name = random.choice(self.NATURAL_NAMES)
                fav = random.choice(nouns)
                if random.random() < 0.20:
                    fav = self._mutateWord(fav)
                parts = [name, fav]
                prefer_year = random.random() < 0.45
                allow_empty_num = (len(name) + len(fav)) >= 10

            elif pattern == "number_bridge":
                allow_all_caps = False
                bridge_roll = random.random()
                if bridge_roll < 0.38:
                    lead_num = random.choice(self.NUMBER_BRIDGE_PREFIXES)
                    target = random.choice(self.NATURAL_NAMES if random.random() < 0.65 else self.SHORT_HANDLES)
                    sep = "_" if random.random() < 0.45 else ""
                    styled_target = target.capitalize() if (not sep and random.random() < 0.45) else target
                    candidate = f"{lead_num}{sep}{styled_target}"
                    if random.random() < 0.30:
                        tail_num = self._randomDateOrNumber(allow_empty=False, min_digits=2, prefer_year=False)
                        if len(candidate) + len(tail_num) <= 20:
                            candidate += tail_num
                elif bridge_roll < 0.70:
                    word = random.choice(self.NUMBER_BRIDGE_WORDS)
                    bridge_suffix = random.choice(self.NUMBER_BRIDGE_SUFFIXES)
                    sep = "_" if random.random() < 0.20 else ""
                    styled_word = word.capitalize() if random.random() < 0.35 else word
                    candidate = f"{styled_word}{sep}{bridge_suffix}"
                    if bridge_suffix != "247" and random.random() < 0.30:
                        tail_num = self._randomDateOrNumber(allow_empty=False, min_digits=2, prefer_year=True)
                        if len(candidate) + len(tail_num) <= 20:
                            candidate += tail_num
                else:
                    if random.random() < 0.50:
                        w1 = random.choice(self.NATURAL_NAMES)
                        w2 = random.choice(self.GAMER_NAME_SUFFIXES)
                    else:
                        adj_pool, noun_pool = random.choice(self.THEMED_PAIRS)
                        w1 = random.choice(adj_pool)
                        w2 = random.choice(noun_pool)
                    mid_num = self._randomDateOrNumber(allow_empty=False, min_digits=2, prefer_year=random.random() < 0.5)
                    if len(mid_num) > 4:
                        mid_num = mid_num[:4]
                    is_tag = w2 in self.TAG_SUFFIXES
                    sep = "_" if random.random() < (0.60 if is_tag else 0.28) else ""
                    c_roll = random.random()
                    if is_tag:
                        s1 = w1.capitalize() if c_roll < 0.30 else w1
                        s2 = w2
                    elif c_roll < 0.60:
                        s1, s2 = w1, w2
                    elif c_roll < 0.85:
                        s1, s2 = w1.capitalize(), w2.capitalize()
                    else:
                        s1, s2 = w1, w2.capitalize()
                    candidate = f"{s1}{mid_num}{sep}{s2}"
                    if len(candidate) > 20 and sep:
                        candidate = f"{s1}{mid_num}{s2}"
                if random.random() < 0.14:
                    candidate = self._applyLeetSpeak(candidate, max_replacements=1)
                if self._isValidRobloxUsername(candidate):
                    return candidate
                continue

            elif pattern == "wrapped_classic":
                allow_all_caps = False
                core_roll = random.random()
                if core_roll < 0.45:
                    core = random.choice(self.NATURAL_NAMES)
                elif core_roll < 0.80:
                    adj_pool, noun_pool = self.THEMED_PAIRS[1]
                    core = random.choice(adj_pool).capitalize() + random.choice(noun_pool).capitalize()
                else:
                    core = random.choice(self.SHORT_HANDLES)
                if random.random() < 0.20:
                    core = self._applyLeetSpeak(core, max_replacements=2)
                wrapper = random.choice(["xX_Xx", "xx_xx", "ii_", "x_"])
                num = self._randomDateOrNumber(allow_empty=True, min_digits=2, prefer_year=True)
                if wrapper == "xX_Xx":
                    styled_core = core if any(c.isupper() for c in core) else core.capitalize()
                    candidate = f"xX{styled_core}{num}Xx"
                    if len(candidate) > 20:
                        candidate = f"xX{styled_core}Xx"
                elif wrapper == "xx_xx":
                    sep = "_" if random.random() < 0.45 else ""
                    candidate = f"xx{sep}{core.lower()}{num}xx"
                    if len(candidate) > 20:
                        candidate = f"xx{sep}{core.lower()}xx"
                elif wrapper == "ii_":
                    sep = "_" if random.random() < 0.45 else ""
                    styled_core = core.lower() if sep else core.capitalize()
                    candidate = f"ii{sep}{styled_core}{num}"
                    if len(candidate) > 20:
                        candidate = f"ii{sep}{styled_core}"
                else:
                    candidate = f"x{core.capitalize()}{num}"
                    if len(candidate) > 20:
                        candidate = f"x{core.capitalize()}"
                if self._isValidRobloxUsername(candidate):
                    return candidate
                continue

            elif pattern == "initials_date":
                allow_leet_pass = False
                length = random.choice([2, 3])
                letters = "".join(random.choice(self.LAST_INITIALS) for _ in range(length))
                parts = [letters]
                prefer_year = True
                min_digits = 3
                allow_empty_num = False

            elif pattern == "verb_noun":
                v = random.choice(verbs)
                n = random.choice(nouns)
                if random.random() < 0.25:
                    n = self._mutateWord(n)
                parts = [v, n]
                allow_empty_num = (len(v) + len(n)) >= 10

            else:
                handle = random.choice(self.SHORT_HANDLES)
                if random.random() < 0.45:
                    suffix = random.choice(self.GAMER_NAME_SUFFIXES)
                    tag_suffix = suffix in self.TAG_SUFFIXES
                    parts = [handle, suffix]
                    allow_empty_num = (len(handle) + len(suffix)) >= 9
                else:
                    parts = [handle]
                    min_digits = 2
                    prefer_year = True
                    allow_empty_num = False

            use_leet_pass = allow_leet_pass and random.random() < 0.14
            if use_leet_pass and len(parts) == 2 and sum(len(p) for p in parts) >= 7 and random.random() < 0.45:
                number = ""
            else:
                number = self._randomDateOrNumber(
                    allow_empty=allow_empty_num,
                    min_digits=min_digits,
                    prefer_year=prefer_year,
                )

            candidate = self._styleParts(
                parts,
                number=number,
                prefix_mode=prefix_mode,
                tag_suffix=tag_suffix,
                allow_all_caps=allow_all_caps,
                allow_mid_number=allow_mid_number,
            )
            if use_leet_pass:
                candidate = self._applyLeetSpeak(candidate, max_replacements=3 if len(parts) == 2 else 2)
            if self._isValidRobloxUsername(candidate):
                return candidate

        return UsernameGenerator(6, 14).generate()

    def generateUsername(self, scrambled=None):
        if scrambled is False:
            try:
                return self._generateNaturalUsername()
            except Exception as e:
                print(f"Error generating natural username: {e}. Falling back to scrambled username.")
                gen = UsernameGenerator(6, 14)
                return gen.generate()
        else:
            gen = UsernameGenerator(6, 14)
            return gen.generate()

    async def followUser(self, user, tab):
        userIDList = []
        for x in user:
            try:
                response = requests.post("https://users.roblox.com/v1/usernames/users", json={"usernames": [x]}, timeout=10)
                response.raise_for_status()
                data = response.json()

                if not data.get("data") or len(data["data"]) == 0:
                    print(f"User {x} not found!")
                    continue

                userID = data["data"][0]["id"]
                url = f"https://www.roblox.com/users/{userID}/profile"
                tab.get(url)

                await asyncio.sleep(2)

                try:
                    tab.ele('xpath://*[@id="user-profile-header-contextual-menu-button"]', timeout=5).click()
                    tab.ele('xpath://*[@id="radix-9"]/div/div/button[1]', timeout=5).click()
                    userIDList.append(userID)
                    print(f"Successfully followed user {x}")
                except errors.ElementNotFoundError:
                    print(f"Could not find follow button for user {x}")
                except Exception as e:
                    print(f"Error clicking follow button for user {x}: {e}")

                await asyncio.sleep(0.5)
            except requests.exceptions.Timeout:
                print(f"Timeout when looking up user {x}")
            except requests.exceptions.RequestException as e:
                print(f"Network error when looking up user {x}: {e}")
            except KeyError as e:
                print(f"User {x} not found or invalid response format: {e}")
            except Exception as e:
                print(f"Unexpected error when following user {x}: {e}")
        return userIDList

    async def saveAccount(self, account):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open("./accounts.txt", "a", encoding="utf-8") as f:
                f.write(
                    f"Username: {account['username']}, Password: {account['password']}, Email: {account['email']}, Email Password: {account['emailPassword']} (Created at {timestamp})\n"
                )
        except Exception as e:
            print(f"Error writing to accounts.txt: {e}")

        try:
            with open("./cookies.json", "r", encoding="utf-8") as file:
                existingData = json.load(file)
        except FileNotFoundError:
            existingData = []
        except Exception as e:
            print(f"Error reading cookies.json: {e}")
            existingData = []

        accountData = {
            "username": account["username"],
            "password": account["password"],
            "email": account["email"],
            "emailPassword": account["emailPassword"],
            "cookies": account["cookies"]
        }
        existingData.append(accountData)

        try:
            with open("./cookies.json", "w", encoding="utf-8") as jsonFile:
                json.dump(existingData, jsonFile, indent=4)
        except Exception as e:
            print(f"Error writing to cookies.json: {e}")


if __name__ == "__main__":
    print("This is a library file. Please run main.py instead.")
