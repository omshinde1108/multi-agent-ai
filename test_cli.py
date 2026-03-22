#!/usr/bin/env python3
"""
Quick CLI test — runs the agent pipeline directly without the web server.
Useful for debugging agents or testing new models.

Usage:
    python scripts/test_cli.py "Write a Python function to reverse a string"
    python scripts/test_cli.py "Explain how REST APIs work" --model mistral
"""

import sys
import argparse
import json

# Add project root to path
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.crew import run_crew


def main():
    parser = argparse.ArgumentParser(description="NEXUS AI — CLI Task Runner")
    parser.add_argument("task", help="The task to run through the agent pipeline")
    parser.add_argument("--model", default="llama3", help="Ollama model to use (default: llama3)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of formatted text")
    args = parser.parse_args()

    print(f"\n{'═'*60}")
    print(f"  NEXUS AI — CLI Runner")
    print(f"  Model : {args.model}")
    print(f"  Task  : {args.task[:60]}{'…' if len(args.task) > 60 else ''}")
    print(f"{'═'*60}\n")

    result = run_crew(task=args.task, model=args.model)

    if args.json:
        print(json.dumps(result, indent=2))
        return

    # Pretty print
    print(f"Status   : {result['status'].upper()}")
    print(f"Duration : {result['duration']}s")
    print(f"Session  : {result['session_id']}")

    print(f"\n{'─'*60}")
    print("AGENT OUTPUTS:")
    print(f"{'─'*60}")
    for agent, output in result["agent_outputs"].items():
        print(f"\n[{agent.upper()}]")
        print(output[:800] + ("…" if len(output) > 800 else ""))

    print(f"\n{'═'*60}")
    print("FINAL RESULT (Reviewer):")
    print(f"{'═'*60}\n")
    print(result["final_result"])
    print()


if __name__ == "__main__":
    main()
