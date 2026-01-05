# Chatterbox TTS Project

This project uses the `chatterbox-tts` library to generate speech from text. It supports generating conversations from a JSON template, as well as simple text-to-speech from text files or raw strings.

## Features
- **Multi-Speaker Conversations**: Define conversations with multiple participants in a JSON file.
- **Voice Cloning/Assignment**: Assign specific voices to participants using reference audio files.
- **Audio Stitching**: Automatically stitches generated audio segments into a single WAV file for each conversation.
- **Simple Inputs**: Supports `.txt` files and direct string inputs.

## Installation

This project is managed using `uv`.

1.  **Install `uv`** (if not already installed):
    ```bash
    pip install uv
    ```

2.  **Install Dependencies**:
    ```bash
    uv pip install -r requirements.txt
    ```
    *Note: The first run might take some time as it downloads the TTS models (~2GB).*

## Usage

### 1. Generate from JSON (Conversations)
The primary mode is using a JSON file to define conversations.

```bash
uv run python main.py conversation_template.json
```

**JSON Structure:**
```json
{
  "voices": {
    "Alice": "path/to/alice_voice.wav",
    "Bob": "path/to/bob_voice.wav"
  },
  "conversations": [
    {
      "type": "Duo",
      "participants": ["Alice", "Bob"],
      "dialogue": [
        { "speaker": "Alice", "text": "Hello Bob!", "exaggeration": 0.7 },
        { "speaker": "Bob", "text": "Hi Alice!" }
      ]
    }
  ]
}
```
- **`voices`**: Map speaker names to paths of reference audio files (WAV/MP3). The system will clone the voice from these files. If a file is not found or not provided, a default voice is used.
- **`conversations`**: A list of conversation objects containing `dialogue`.
- **`exaggeration`** (Optional): A float value (e.g., 0.0 to 1.0) to control the emotional intensity/exaggeration of the speech for a specific turn. Default is usually around 0.5.
- **`cfg_weight`** (Optional): A float value (e.g., 0.0 to 1.0) to control the classifier-free guidance weight. Higher values can lead to better adherence to the text/prompt but might reduce diversity. Default is usually around 0.7.

**Output**:
- Individual WAV files for each turn (e.g., `conv_0_turn_0_Alice.wav`).
- A combined WAV file for the whole conversation (e.g., `conversation_1_Duo.wav`).

### 2. Generate from Text File
```bash
uv run python main.py input.txt
```

### 3. Generate from String
```bash
uv run python main.py "Hello, this is a test."
```

## Models
The project uses the `chatterbox-tts` pretrained model. It is downloaded automatically to your cache directory on the first run.
To use different voices, simply provide different reference audio files in the `voices` section of your JSON input.
