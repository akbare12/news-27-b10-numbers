import os, shutil
def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if not os.path.isfile(src):
        raise SystemExit("entry.png missing next to main.py")
    dst = os.path.join(out, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote " + dst)
if __name__ == "__main__":
    main()
