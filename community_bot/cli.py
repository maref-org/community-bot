import argparse, os, sys
from .rag import build_index

def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("reindex"); r.add_argument("--docs", required=True); r.add_argument("--db", default="data/community/rag.sqlite")
    sub.add_parser("run")
    a = ap.parse_args(argv)
    if a.cmd == "reindex":
        print(build_index(a.docs, a.db)); return 0
    if a.cmd == "run":
        from .bot import run_bot; run_bot(); return 0
    ap.print_help(); return 1

if __name__ == "__main__":
    raise SystemExit(main())
