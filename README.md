# Local-AI

Boot up local llama.cpp models for chatting and autocomplete suggestions.

- For autocomplete, I use `Continue` in VS Code and set the Continue config to this:

    ```text
    - name: Qwen2.5 Coder 3B (Autocomplete)
    provider: openai # openai provider = OpenAI-compatible REST API (works with llama.cpp's /v1 endpoint)
    model: ggml-org/Qwen2.5-Coder-3B-Q8_0-GGUF:Q8_0
    apiBase: http://localhost:8081/v1
    roles:
        - autocomplete
    ```

## Instantiation

**Prerequisites**:

```bash
# MacOS
brew install pipx
# Linux
sudo apt install python3 python3-pip pipx glow
```

**Build from source**:

1. Clone the repo & CD into clone
2. Install [llama.cpp](https://github.com/ggml-org/llama.cpp) `brew install llama.cpp`
3. Install `pipx install .`

## Usage

💡 Edit the models loaded in cli.py

`local-ai` - Boots up the autocomplete model, so that services that need autocomplete feature like VS Code and use it.

`local-ai --chat` - Boots up only the Chat model. *This model is significantly larger than the autocomplete model and is indented for conversation*

`local-ai --all` - Boots up autocomplete, embeddings, and the chat models
