import argparse
import subprocess
import os
import sys
from pathlib import Path

AUTOCOMPLETE_MODEL = "ggml-org/Qwen2.5-Coder-3B-Q8_0-GGUF:Q8_0"
CHAT_MODEL = "ggml-org/gemma-4-31B-it-GGUF:Q4_K_M"
EMBEDDING_MODEL = "nomic-ai/nomic-embed-text-v1.5-GGUF:Q4_K_M"


def start_process(
    model: str, port: int, extra_args: list, background: bool
) -> subprocess.Popen:
    cmd = ["llama-server", "-hf", model, "--port", str(port)] + extra_args

    # Send background outputs to Dev/null so they don't clutter the terminal
    stdout_target = subprocess.DEVNULL if background else None

    try:
        process = subprocess.Popen(cmd, stdout=stdout_target, stderr=subprocess.DEVNULL)
        return process
    except FileNotFoundError:
        print(
            "Error: `llama-server` command not found. Ensure llama.cpp is compiled and in your Path."
        )
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Local-AI CLI")
    parser.add_argument("--chat", action="store_true", help="Start ONLY the Chat model")
    parser.add_argument(
        "--all",
        action="store_true",
        help="Start the Autocomplete, Embeddings, and the Chat models",
    )

    args = parser.parse_args()

    start_autocomplete = False
    start_embedding = False
    start_chat = args.chat

    if args.all:
        start_chat=True
        start_autocomplete = True
        start_embedding = True
    elif not args.chat and not args.all:
        # Default: Just start the autocomplete model
        start_embedding = True
        start_autocomplete = True
    

    print("Bootstrapping local llama.cpp cluster...")
    active_processes = []

    try:
        if start_embedding:
            print("  -> Launching Vector Embeddings model on port: 8082")
            print(f"      Model: {EMBEDDING_MODEL}\n")
            p = start_process(EMBEDDING_MODEL, 8082, ["--embeddings", "--pooling", "mean", "-c", "1024", "-ub", "1024", "-t", "2", "--no-webui"], background=True)
            active_processes.append(p)
        if start_autocomplete:
            print("  -> Launching Autocomplete model on port: 8081")
            print(f"      Model: {AUTOCOMPLETE_MODEL}\n")
            p = start_process(AUTOCOMPLETE_MODEL, 8081, ["-c", "4096", "-np", "2", "--no-webui"], background=True)
            active_processes.append(p)
        if start_chat:
            print("  -> Launching Chat model on port: 8080")
            print(f"      Model: {CHAT_MODEL}")
            print(f"      Go to http://localhost:8080/ to chat!\n\n")
            p = start_process(CHAT_MODEL, 8080, ["-c", "16000", "-np", "2"], background=True)

            active_processes.append(p)

        print("Core coding stack active. Press Ctrl+C to quit and release models from VRAM.")

        # Keep main Python thread alive until processes finish or user interrupts
        for p in active_processes:
            p.wait()
    except KeyboardInterrupt:
        print("\nShutting down cluster and releasing VRAM...")
    finally:
        # Guaranteed clean-up hook. Kills only the servers this specific script spawned.
        for p in active_processes:
            p.terminate()
            p.wait()

if __name__ == "__main__":
    main()