#!/usr/bin/env python3
# TalkScript v1 — made for Termux / Linux
# by kex101

import os
import sys
import shutil
import subprocess
import zipfile
import tarfile

try:
    import requests
except ImportError:
    requests = None


class TalkShell:
    def __init__(self):
        self.vars = {}
        self.aliases = {}
        self.cwd = os.getcwd()
        print("✨ Welcome to TalkScript v1")
        print("💬 Type 'help' to see commands.\n")

    def parse(self, line):
        # Expand variables
        for var, val in self.vars.items():
            line = line.replace(f"${var}", val)
        return line.strip().split()

    def run_command(self, line):
        if not line.strip():
            return
        parts = self.parse(line)
        cmd = parts[0]
        args = parts[1:]

        # Handle aliases
        if cmd in self.aliases:
            line = self.aliases[cmd]
            return self.run_command(line)

        # TalkScript built-in commands
        if cmd == "help":
            self.help()
        elif cmd == "say":
            print(" ".join(args))
        elif cmd == "show":
            self.show(args)
        elif cmd == "go":
            self.cd(args)
        elif cmd == "make":
            self.make_file(args)
        elif cmd == "drop":
            self.delete(args)
        elif cmd == "write":
            self.write_file(args)
        elif cmd == "read":
            self.read_file(args)
        elif cmd == "let":
            self.set_var(args)
        elif cmd == "run":
            self.run_system(args)
        elif cmd == "add":
            self.install_pkg(args)
        elif cmd == "alias":
            self.make_alias(args)
        elif cmd == "build":
            self.make_dir(args)
        elif cmd == "download":
            self.download(args)
        elif cmd == "compress":
            self.compress(args)
        elif cmd == "extract":
            self.extract(args)
        elif cmd == "clear":
            os.system("clear")
        elif cmd == "exit":
            print("👋 Goodbye!")
            sys.exit(0)
        else:
            print(f"❓ Unknown command: {cmd}")

    # ========== Core Commands ==========

    def help(self):
        print("""
📘 TalkScript v1 Commands:
  say <text>           - Print text
  let NAME=VALUE       - Set variable
  show                 - List files
  go <dir>             - Change directory
  make <file>          - Create file
  write <file> <text>  - Write to file
  read <file>          - Read file
  drop <file>          - Delete file
  build <dir>          - Make directory
  run <cmd>            - Run system command
  add <pkg>            - Install package
  alias <a> <cmd>      - Create alias
  download <url> <out> - Download file
  compress <name.zip> <file/dir> - Zip files
  extract <file.zip>   - Extract archive
  clear                - Clear screen
  exit                 - Quit shell
""")

    def show(self, args):
        for item in os.listdir(self.cwd):
            print(item)

    def cd(self, args):
        if not args:
            print("Usage: go <dir>")
            return
        path = os.path.join(self.cwd, args[0])
        if os.path.isdir(path):
            self.cwd = os.path.abspath(path)
            os.chdir(self.cwd)
            print(f"📂 Moved to {self.cwd}")
        else:
            print("No such directory.")

    def make_file(self, args):
        if not args:
            print("Usage: make <filename>")
            return
        with open(args[0], "w") as f:
            f.write("")
        print(f"📄 Created {args[0]}")

    def write_file(self, args):
        if len(args) < 2:
            print("Usage: write <file> <text>")
            return
        with open(args[0], "a") as f:
            f.write(" ".join(args[1:]) + "\n")
        print(f"✏️  Wrote to {args[0]}")

    def read_file(self, args):
        if not args:
            print("Usage: read <file>")
            return
        try:
            with open(args[0], "r") as f:
                print(f.read())
        except FileNotFoundError:
            print("File not found.")

    def delete(self, args):
        if not args:
            print("Usage: drop <file>")
            return
        path = args[0]
        if os.path.isfile(path):
            os.remove(path)
            print(f"🗑️  Deleted {path}")
        elif os.path.isdir(path):
            shutil.rmtree(path)
            print(f"🗑️  Removed folder {path}")
        else:
            print("No such file or directory.")

    def set_var(self, args):
        if not args or "=" not in args[0]:
            print("Usage: let NAME=VALUE")
            return
        name, val = args[0].split("=", 1)
        self.vars[name] = val
        print(f"💾 Variable {name} set to {val}")

    def run_system(self, args):
        if not args:
            print("Usage: run <command>")
            return
        os.system(" ".join(args))

    def install_pkg(self, args):
        if not args:
            print("Usage: add <package>")
            return
        os.system(f"pkg install {' '.join(args)} -y")

    def make_alias(self, args):
        if len(args) < 2:
            print("Usage: alias <name> <command>")
            return
        name, cmd = args[0], " ".join(args[1:])
        self.aliases[name] = cmd
        print(f"🔗 Alias '{name}' = '{cmd}'")

    def make_dir(self, args):
        if not args:
            print("Usage: build <folder>")
            return
        os.makedirs(args[0], exist_ok=True)
        print(f"📁 Directory '{args[0]}' created.")

    def download(self, args):
        if len(args) < 2:
            print("Usage: download <url> <out>")
            return
        if not requests:
            print("⚠️  Install 'requests' to use download: pip install requests")
            return
        url, out = args
        r = requests.get(url)
        open(out, "wb").write(r.content)
        print(f"⬇️  Downloaded to {out}")

    def compress(self, args):
        if len(args) < 2:
            print("Usage: compress <archive.zip> <target>")
            return
        zipname, target = args
        with zipfile.ZipFile(zipname, 'w', zipfile.ZIP_DEFLATED) as zipf:
            if os.path.isdir(target):
                for root, dirs, files in os.walk(target):
                    for file in files:
                        zipf.write(os.path.join(root, file))
            else:
                zipf.write(target)
        print(f"🗜️  Compressed into {zipname}")

    def extract(self, args):
        if not args:
            print("Usage: extract <file.zip>")
            return
        fname = args[0]
        if fname.endswith(".zip"):
            with zipfile.ZipFile(fname, "r") as zipf:
                zipf.extractall(".")
        elif fname.endswith(".tar.gz"):
            with tarfile.open(fname, "r:gz") as tar:
                tar.extractall(".")
        print(f"📦 Extracted {fname}")

    # ========== Interactive Shell ==========

    def repl(self):
        while True:
            try:
                line = input("talk> ")
                self.run_command(line)
            except (KeyboardInterrupt, EOFError):
                print("\n👋 Exiting TalkScript.")
                break
            except Exception as e:
                print("⚠️ Error:", e)


if __name__ == "__main__":
    shell = TalkShell()
    shell.repl()
          
