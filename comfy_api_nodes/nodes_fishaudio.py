from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

FISHAUDIO_VOICE = "FISHAUDIO_VOICE"

FISHAUDIO_VOICES = [
    ("802e3bc2b27e49c2995d23ef70e6ac89", "Energetic Male (en)"),
    ("b545c585f631496c914815291da4e893", "Friendly Women (en)"),
    ("933563129e564b19a115bedd57b7406a", "Sarah (en)"),
    ("8d21b053e2804e2a890e1cf62f267b6f", "Verity (en)"),
    ("f48d143a59a946ab87c0130fd081f349", "Polo (en)"),
    ("bf322df2096a46f18c579d0baa36f41d", "Adrian (en)"),
    ("98655a12fa944e26b274c535e5e03842", "E-girl (en)"),
    ("0327fdb5da9e4fd782899a8058c8ae2b", "Narrator (en)"),
    ("5212eb29e500460391d03af42af6552e", "Warm Conversational Voice (en)"),
    ("5c8dc6a69c0b4edfb32634db6384bf34", "Warm Storyteller (en)"),
    ("7a18a1851d2649108c48ec9f2c80eb2c", "Dramatic Character Male (en)"),
    ("c70cfb98867a4bfb9ae20d2401257b92", "Delia (en)"),
    ("f3a2b90078d54a65af4b95f63bc7798e", "Sheila (en)"),
    ("59cb5986671546eaa6ca8ae6f29f6d22", "News Narrator (zh)"),
    ("bf6c479f5a384b8d857310030035824b", "Lively Female (zh)"),
    ("faccba1a8ac54016bcfc02761285e67f", "Gentle Female (zh)"),
    ("5161d41404314212af1254556477c17d", "Energetic Female (ja)"),
    ("0089dce5fefb4c6ba9b9f2f0debe1ddc", "Calm Female (ja)"),
    ("45c5d3723c9c42f598e4776dcfd5f02d", "Calm Male (ja)"),
]

FISHAUDIO_VOICE_MAP = {label: voice_id for voice_id, label in FISHAUDIO_VOICES}


def _sampling_inputs() -> list:
    return [
        IO.Float.Input(
            "temperature",
            default=0.7,
            min=0.0,
            max=1.0,
            step=0.01,
            display_mode=IO.NumberDisplay.slider,
            tooltip="Expressiveness. Higher values are more varied, lower values are more consistent.",
        ),
        IO.Float.Input(
            "top_p",
            default=0.7,
            min=0.01,
            max=1.0,
            step=0.01,
            display_mode=IO.NumberDisplay.slider,
            tooltip="Diversity via nucleus sampling.",
        ),
    ]


def _delivery_inputs() -> list:
    return [
        IO.Float.Input(
            "speed",
            default=1.0,
            min=0.5,
            max=2.0,
            step=0.01,
            display_mode=IO.NumberDisplay.slider,
            tooltip="Speaking rate. 1.0 is normal, <1.0 slower, >1.0 faster.",
        ),
        IO.Float.Input(
            "volume",
            default=0.0,
            min=-10.0,
            max=10.0,
            step=0.5,
            display_mode=IO.NumberDisplay.slider,
            tooltip="Volume adjustment in decibels. 0 is no change.",
        ),
        IO.Boolean.Input(
            "normalize",
            default=True,
            tooltip="Normalize numbers and text for English and Chinese, "
            "improving stability for numbers and dates.",
        ),
    ]


def _voices_input(empty_voice: str) -> IO.Autogrow.Input:
    return IO.Autogrow.Input(
        "voices",
        template=IO.Autogrow.TemplatePrefix(
            IO.Custom(FISHAUDIO_VOICE).Input("voice"),
            prefix="voice",
            min=0,
            max=5,
        ),
        tooltip=f"Voices for synthesis. Leave empty for {empty_voice}. "
        "With two or more voices, mark speaker changes in the text with @Voice1, @Voice2, etc.",
    )


def _multi_speaker_inputs() -> list:
    return [_voices_input("a random voice"), *_sampling_inputs(), *_delivery_inputs()]


class FishAudioVoiceSelector(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FishAudioVoiceSelector",
            display_name="Fish Audio Voice Selector",
            category="partner/audio/Fish Audio",
            description="Select a voice from the Fish Audio library for text-to-speech generation.",
            inputs=[
                IO.DynamicCombo.Input(
                    "voice",
                    options=[
                        *(IO.DynamicCombo.Option(label, []) for _, label in FISHAUDIO_VOICES),
                        IO.DynamicCombo.Option(
                            "custom",
                            [
                                IO.String.Input(
                                    "voice_id",
                                    default="",
                                    tooltip="Voice model ID from fish.audio, e.g. the ID in "
                                    "https://fish.audio/m/<id>/.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Choose a voice, or 'custom' to enter any fish.audio voice model ID.",
                ),
            ],
            outputs=[
                IO.Custom(FISHAUDIO_VOICE).Output(display_name="voice"),
            ],
            is_api_node=False,
        )

    @classmethod
    def execute(cls, voice: dict) -> IO.NodeOutput:
        selected = voice["voice"]
        if selected == "custom":
            voice_id = voice["voice_id"].strip()
            if not voice_id:
                raise ValueError("Custom voice ID is empty.")
            return IO.NodeOutput(voice_id)
        voice_id = FISHAUDIO_VOICE_MAP.get(selected)
        if not voice_id:
            raise ValueError(f"Unknown voice: {selected}")
        return IO.NodeOutput(voice_id)


class FishAudioTextToSpeech(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FishAudioTextToSpeech",
            display_name="Fish Audio Text to Speech",
            category="partner/audio/Fish Audio",
            description="Convert text to speech. Supports emotion cues in the text "
            "([happy], [whispering] on s2.1-pro; (happy) on s1), plain-language [directions] and "
            "word tags such as `<whisper>...</whisper>` on s3-pro and drama-3, and multi-speaker dialogue "
            "via @Voice1/@Voice2 tags with multiple connected voices.",
            inputs=[
                IO.String.Input(
                    "text",
                    multiline=True,
                    default="",
                    tooltip="The text to convert to speech. With two or more voices connected, "
                    "mark speaker changes with @Voice1, @Voice2, etc.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("s3-pro", [_voices_input("the default voice"), *_delivery_inputs()]),
                        IO.DynamicCombo.Option("drama-3", _multi_speaker_inputs()),
                        IO.DynamicCombo.Option("s2.1-pro", _multi_speaker_inputs()),
                        IO.DynamicCombo.Option(
                            "s1",
                            [
                                IO.Custom(FISHAUDIO_VOICE).Input(
                                    "voice",
                                    optional=True,
                                    tooltip="Voice for synthesis. Leave unconnected for a random voice.",
                                ),
                                *_sampling_inputs(),
                                *_delivery_inputs(),
                            ],
                        ),
                    ],
                    tooltip="Model to use for text-to-speech.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
            ],
            outputs=[
                IO.Audio.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FishAudioSpeechToText(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FishAudioSpeechToText",
            display_name="Fish Audio Speech to Text",
            category="partner/audio/Fish Audio",
            description="Transcribe audio to text with automatic language detection.",
            inputs=[
                IO.Audio.Input(
                    "audio",
                    tooltip="Audio to transcribe.",
                ),
                IO.String.Input(
                    "language",
                    default="",
                    tooltip="ISO 639-1 language hint (e.g. 'en', 'zh'). "
                    "The language is auto-detected regardless.",
                ),
                IO.Boolean.Input(
                    "precise_timestamps",
                    default=False,
                    tooltip="Return word-level timestamped segments.",
                ),
                IO.Combo.Input(
                    "model",
                    options=["transcribe-2-pro", "transcribe-1-pro"],
                    default="transcribe-2-pro",
                    optional=True,
                    tooltip="Model to use for speech-to-text.",
                ),
            ],
            outputs=[
                IO.String.Output(id="text", display_name="text"),
                IO.String.Output(id="language_code", display_name="language_code"),
                IO.String.Output(id="segments_json", display_name="segments_json"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FishAudioInstantVoiceClone(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FishAudioInstantVoiceClone",
            display_name="Fish Audio Instant Voice Clone",
            category="partner/audio/Fish Audio",
            description="Create a private cloned voice from audio samples, instantly usable "
            "for text-to-speech. Provide 1-20 recordings, 10-30 seconds each recommended, "
            "under 270 seconds in total.",
            inputs=[
                IO.Autogrow.Input(
                    "files",
                    template=IO.Autogrow.TemplatePrefix(
                        IO.Audio.Input("audio"),
                        prefix="audio",
                        min=1,
                        max=20,
                    ),
                    tooltip="Audio recordings for voice cloning.",
                ),
                IO.Boolean.Input(
                    "enhance_audio_quality",
                    default=True,
                    tooltip="Enhance reference audio quality before training.",
                ),
            ],
            outputs=[
                IO.Custom(FISHAUDIO_VOICE).Output(display_name="voice"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FishAudioExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            FishAudioVoiceSelector,
            FishAudioTextToSpeech,
            FishAudioSpeechToText,
            FishAudioInstantVoiceClone,
        ]


async def comfy_entrypoint() -> FishAudioExtension:
    return FishAudioExtension()
