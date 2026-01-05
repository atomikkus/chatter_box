import argparse
import json
import os
from pathlib import Path
import torch
import soundfile as sf
import numpy as np
from chatterbox.tts_turbo import ChatterboxTurboTTS

# Initialize TTS globally
# Use CPU for compatibility, or check for MPS
device = "mps" if torch.backends.mps.is_available() else "cpu"
print(f"Using device: {device}")
try:
    tts = ChatterboxTurboTTS.from_pretrained(device)
except Exception as e:
    print(f"Failed to load model: {e}")
    # We might fail if huggingface hub is not accessible or model not found
    # But let's assume it works or we catch it.
    tts = None

def load_json(file_path):
    with open(file_path, 'r') as f:
        return json.load(f)

def load_text(file_path):
    with open(file_path, 'r') as f:
        return f.read()

import numpy as np

def generate_audio(text, speaker="default", voice_path=None, exaggeration=None, cfg_weight=None, output_file=None):
    if tts is None:
        print("TTS model not initialized.")
        return None

    print(f"Generating audio for '{text[:20]}...' with speaker '{speaker}' (exaggeration={exaggeration}, cfg_weight={cfg_weight})")
    try:
        # generate returns a tensor: [1, samples]
        # Pass voice_path as audio_prompt_path if provided
        # Pass exaggeration and cfg_weight if provided
        kwargs = {}
        if voice_path:
            kwargs['audio_prompt_path'] = voice_path
        if exaggeration is not None:
            kwargs['exaggeration'] = float(exaggeration)
        if cfg_weight is not None:
            kwargs['cfg_weight'] = float(cfg_weight)
            
        audio_tensor = tts.generate(text, **kwargs)
        audio_numpy = audio_tensor.squeeze().cpu().numpy()
        
        if output_file:
            sf.write(output_file, audio_numpy, tts.sr)
            print(f"Saved to {output_file}")
            
        return audio_numpy
    except Exception as e:
        print(f"Error generating audio: {e}")
        import traceback
        traceback.print_exc()
        return None

def process_conversation(data):
    voices = data.get("voices", {})
    
    if "conversations" in data:
        for i, conv in enumerate(data["conversations"]):
            print(f"Processing conversation {i+1} ({conv['type']})")
            conversation_audio = []
            
            for j, turn in enumerate(conv["dialogue"]):
                speaker = turn["speaker"]
                text = turn["text"]
                exaggeration = turn.get("exaggeration")
                cfg_weight = turn.get("cfg_weight")
                
                # Look up voice path for speaker
                voice_path = voices.get(speaker)
                if voice_path and not os.path.exists(voice_path):
                    print(f"Warning: Voice file for {speaker} not found at {voice_path}. Using default.")
                    voice_path = None
                
                audio = generate_audio(text, speaker, voice_path, exaggeration, cfg_weight, None)
                
                if audio is not None:
                    conversation_audio.append(audio)
                    # Add a small silence between turns?
                    silence = np.zeros(int(tts.sr * 0.5)) # 0.5 seconds silence
                    conversation_audio.append(silence)

            if conversation_audio:
                # Concatenate all audio segments
                full_audio = np.concatenate(conversation_audio)
                combined_filename = f"conversation_{i+1}_{conv['type']}.wav"
                sf.write(combined_filename, full_audio, tts.sr)
                print(f"Saved combined conversation to {combined_filename}")

def main():
    parser = argparse.ArgumentParser(description="Chatterbox TTS Generator")
    parser.add_argument("input", help="Input file (JSON or TXT) or raw string")
    parser.add_argument("--type", choices=["json", "txt", "string"], default=None, help="Input type (optional, auto-detected if file)")
    
    args = parser.parse_args()
    
    input_data = args.input
    input_type = args.type

    if input_type is None:
        if os.path.exists(input_data):
            ext = Path(input_data).suffix.lower()
            if ext == ".json":
                input_type = "json"
            elif ext == ".txt":
                input_type = "txt"
            else:
                # Fallback or treat as string if file doesn't exist? 
                # But here os.path.exists is true.
                input_type = "txt" 
        else:
            input_type = "string"

    print(f"Input type detected: {input_type}")

    if input_type == "json":
        data = load_json(input_data)
        process_conversation(data)
    elif input_type == "txt":
        text = load_text(input_data)
        generate_audio(text)
    elif input_type == "string":
        generate_audio(input_data)

if __name__ == "__main__":
    main()
