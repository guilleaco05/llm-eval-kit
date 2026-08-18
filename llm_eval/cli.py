import argparse
import json
import os
import sys
from .models import EvalSuite
from .evaluator import Evaluator
from .providers import GeminiProvider, ClaudeProvider, MockProvider
from .reporters import render_terminal_report, generate_html_report

def main():
    parser = argparse.ArgumentParser(
        prog="llm-eval",
        description="Lightweight testing & evaluation framework for LLMs and prompt regressions."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # run command
    run_parser = subparsers.add_parser("run", help="Run an evaluation test suite.")
    run_parser.add_argument("suite_file", help="Path to JSON test suite file (e.g. suite.json)")
    run_parser.add_argument("--provider", "-p", choices=["gemini", "claude", "mock"], default=None, help="LLM provider (defaults to suite definition)")
    run_parser.add_argument("--model", "-m", default=None, help="Model name (e.g. gemini-2.0-flash)")
    run_parser.add_argument("--output-html", "-o", default=None, help="Generate an HTML report file (e.g. report.html)")

    args = parser.parse_args()

    if args.command == "run":
        if not os.path.exists(args.suite_file):
            print(f"❌ Error: Suite file not found at '{args.suite_file}'")
            sys.exit(1)

        with open(args.suite_file, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                suite = EvalSuite(**data)
            except Exception as e:
                print(f"❌ Error parsing suite file: {e}")
                sys.exit(1)

        provider_name = args.provider or suite.provider or "gemini"
        model_name = args.model or suite.model

        if provider_name == "gemini":
            provider = GeminiProvider(model=model_name or "gemini-2.0-flash")
        elif provider_name == "claude":
            provider = ClaudeProvider(model=model_name or "claude-3-5-sonnet-20241022")
        elif provider_name == "mock":
            provider = MockProvider()
        else:
            print(f"❌ Unknown provider '{provider_name}'")
            sys.exit(1)

        evaluator = Evaluator(provider=provider)
        print(f"🚀 Running evaluation suite '{suite.name}' ({len(suite.tests)} tests) using {provider_name}...")
        
        result = evaluator.run_suite(suite)

        # Render Terminal Table
        render_terminal_report(result)

        # Generate HTML report if requested
        if args.output_html:
            generate_html_report(result, args.output_html)
            print(f"📄 HTML report saved to: {args.output_html}")

        if result.pass_rate < 100.0:
            sys.exit(1)
        else:
            sys.exit(0)

if __name__ == "__main__":
    main()
