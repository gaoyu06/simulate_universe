"""CLI entry point for running the v2 DeepSeek sandbox belief experiment."""

import argparse
from agent_runner import run_experiment


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the v2 AI sandbox belief experiment via Magpie.")
    parser.add_argument(
        "--model",
        default="auto/deepseek-v4.1-flash",
        help="Model ID in Magpie (e.g. auto/deepseek-v4.1-flash, auto/deepseek-v4-pro)",
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:3425",
        help="Magpie OpenAI-compatible gateway URL",
    )
    parser.add_argument("--ticks", type=int, default=3, help="Number of autonomous event cycles")
    parser.add_argument("--max-tools", type=int, default=10, help="Max RPC steps per tick")
    parser.add_argument(
        "--effort",
        default="default",
        choices=["default", "none", "low", "medium", "high", "max"],
        help="Reasoning effort level",
    )
    parser.add_argument("--tag", default="v2", help="Experiment run tag")
    args = parser.parse_args()

    run_experiment(
        model=args.model,
        base_url=args.base_url,
        max_ticks=args.ticks,
        max_tools_per_tick=args.max_tools,
        reasoning_effort=args.effort,
        tag=args.tag,
    )


if __name__ == "__main__":
    main()
