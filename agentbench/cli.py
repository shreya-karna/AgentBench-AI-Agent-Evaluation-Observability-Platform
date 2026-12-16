"""Command-line entry point."""

import argparse
import json

from agentbench.demo import run_demo


def main():
    parser = argparse.ArgumentParser(prog="agentbench", description="AgentBench CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)
    demo = subparsers.add_parser("demo", help="record and evaluate a sample agent run")
    demo.add_argument("--db", default=None, help="SQLite database path")
    args = parser.parse_args()
    if args.command == "demo":
        print(json.dumps(run_demo(args.db), indent=2))


if __name__ == "__main__":
    main()
