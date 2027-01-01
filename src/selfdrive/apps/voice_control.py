"""Drive the car with Arabic or English voice commands (offline, Vosk)."""

import argparse
import json
import logging

from ..cli import add_command_args
from ..control.voice import match_command
from ..net.command_client import CommandClient

DEFAULT_MODELS = {
    "ar": "models/vosk-model-ar-mgb2-0.4",
    "en": "models/vosk-model-small-en-us-0.15",
}
SAMPLE_RATE = 16000


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=sorted(DEFAULT_MODELS), default="ar")
    parser.add_argument("--model", help="Vosk model directory (overrides the --lang default)")
    add_command_args(parser)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    import pyaudio
    from vosk import KaldiRecognizer, Model

    recognizer = KaldiRecognizer(Model(args.model or DEFAULT_MODELS[args.lang]), SAMPLE_RATE)
    audio = pyaudio.PyAudio()
    stream = audio.open(
        rate=SAMPLE_RATE, channels=1, format=pyaudio.paInt16, input=True, frames_per_buffer=8192
    )
    try:
        with CommandClient(args.esp32_ip, args.command_port) as client:
            client.connect(wait=True)
            logging.info("Listening. Press Ctrl+C to quit.")
            while True:
                if not recognizer.AcceptWaveform(stream.read(8000, exception_on_overflow=False)):
                    continue
                text = json.loads(recognizer.Result()).get("text", "")
                logging.info("Heard: %s", text)
                command = match_command(text)
                if command is not None:
                    client.send(command)
    except KeyboardInterrupt:
        pass
    finally:
        stream.close()
        audio.terminate()


if __name__ == "__main__":
    main()
