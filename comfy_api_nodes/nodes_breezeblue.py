import re

from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

BREEZE_VOICE = "BREEZE_VOICE"

BREEZE_MODELS = {
    "Breeze TTS 2": "breeze-tts-2",
    "Breeze TTS 2 Multilingual": "breeze-tts-2-multilingual",
}

BREEZE_LANGUAGES = {
    "Afrikaans": "af",
    "Albanian": "sq",
    "Arabic": "ar",
    "Basque": "eu",
    "Bengali": "bn",
    "Bosnian": "bs",
    "Bulgarian": "bg",
    "Catalan": "ca",
    "Chinese": "zh",
    "Czech": "cs",
    "Danish": "da",
    "Dutch": "nl",
    "English": "en",
    "Estonian": "et",
    "Filipino": "tl",
    "Finnish": "fi",
    "French": "fr",
    "Galician": "gl",
    "German": "de",
    "Greek": "el",
    "Hebrew": "he",
    "Hindi": "hi",
    "Hungarian": "hu",
    "Icelandic": "is",
    "Indonesian": "id",
    "Italian": "it",
    "Japanese": "ja",
    "Kannada": "kn",
    "Korean": "ko",
    "Lithuanian": "lt",
    "Malay": "ms",
    "Marathi": "mr",
    "Nepali": "ne",
    "Norwegian": "no",
    "Persian": "fa",
    "Polish": "pl",
    "Portuguese": "pt",
    "Romanian": "ro",
    "Russian": "ru",
    "Slovak": "sk",
    "Slovenian": "sl",
    "Spanish": "es",
    "Swahili": "sw",
    "Swedish": "sv",
    "Tamil": "ta",
    "Telugu": "te",
    "Thai": "th",
    "Turkish": "tr",
    "Ukrainian": "uk",
    "Urdu": "ur",
    "Vietnamese": "vi",
}

BREEZE_TTS2_LANGUAGES = ["English", "Chinese"]

BREEZE_VOICES = {
    "English": [
        ("Elizabeth", "voc_z6ufhy9629mg"),
        ("Julian", "voc_xeh3w54cqvnp"),
        ("Amara", "voc_rpabqqxus4p5"),
        ("Spark", "voc_x9gmqw84fead"),
        ("Chloe", "voc_8rsb3nhb7645"),
        ("Deema", "voc_9k38qhkc6qrm"),
    ],
    "Chinese": [
        ("灵动旅人", "voc_kgj4fsfnqmf4"),
        ("晨曦讲解员", "voc_xb3zjqcmwp44"),
        ("幻变小博士", "voc_mcqmgt3pp2ee"),
        ("青葱电台", "voc_rgr8satyqpwh"),
        ("云端悦音", "voc_hwvhpeezxup2"),
        ("弈林老叟", "voc_5g85wvn7gjde"),
    ],
    "Japanese": [
        ("島影の記録者", "voc_k5q8vby96mps"),
        ("若き調査員", "voc_2wd5j5wthapz"),
        ("深夜の灯火", "voc_attg42quyjxv"),
        ("暁の記録者", "voc_mumkt79acmuf"),
        ("古の匠の語り部", "voc_jqmzs44t37fc"),
    ],
    "Korean": [
        ("추억을 읽는 소년", "voc_gvxhufjatd5r"),
        ("든든한 길잡이", "voc_x4j8n2f9mbx3"),
        ("포근한 섬마을 할망", "voc_pj9kcrhdg9qs"),
        ("추억을 넘기는 손길", "voc_vs94ezaqjyhg"),
    ],
    "French": [
        ("Gérard", "voc_88zh5bnvm772"),
        ("Agnès", "voc_crfjzkqe9ekh"),
        ("Soizic", "voc_7czwp98nyvum"),
        ("Bastien", "voc_fp26jfs6c24z"),
    ],
    "German": [
        ("Birte", "voc_tmgea3src6zv"),
        ("Kai", "voc_rk4m9h4dzwvu"),
        ("Petra", "voc_s9ag425fpc49"),
        ("Birgit", "voc_vhzrhqceahuj"),
    ],
    "Portuguese": [
        ("Inês", "voc_hrj7fsfjhrx3"),
        ("Genoveva", "voc_pnx2xjexe9cu"),
        ("Pedro", "voc_p2um5x8chq7k"),
        ("Vera", "voc_qvscejy24hsw"),
    ],
    "Spanish": [
        ("Darío", "voc_wfd8yxp5hnjz"),
        ("Remedios", "voc_w76j7e9r9qfg"),
        ("Lola", "voc_qzt6e6yspj8v"),
        ("César", "voc_vfj2dkcc3925"),
    ],
}

BREEZE_REMIX_PRESETS = {
    "Age: teenage": "AGE_02_02",
    "Age: young-adult": "AGE_03_01",
    "Age: middle-aged": "AGE_04_01",
    "Age: elderly": "AGE_05_01",
    "Gender: male imitating female": "GEN_01_01",
    "Gender: female imitating male": "GEN_02_01",
    "Pitch: higher pitch": "PIT_01_02",
    "Pitch: lower pitch": "PIT_02_01",
    "Pace: faster": "PAC_01_01",
    "Pace: slower": "PAC_02_01",
    "Energy: energetic": "ENE_01_01",
    "Energy: low-energy": "ENE_02_02",
    "Emotion: excited": "EMO_01_01",
    "Emotion: angry": "EMO_02_02",
    "Emotion: sad": "EMO_03_01",
    "Emotion: afraid": "EMO_04_02",
    "Emotion: awkward": "EMO_05_01",
    "Emotion: sarcastic": "EMO_06_01",
    "Emotion: restrained grief": "EMO_07_02",
    "Emotion: painful": "EMO_08_01",
    "Role-play: stage actor": "ROL_01_01",
    "Role-play: news anchor": "ROL_02_02",
    "Role-play: bedtime storyteller": "ROL_03_01",
    "Delivery: laughing speech": "DEL_01_01",
    "Delivery: crying speech": "DEL_02_01",
    "Delivery: whispered": "DEL_03_01",
    "Delivery: singing": "DEL_04_01",
}


def _language_input(tooltip: str) -> IO.DynamicCombo.Input:
    names = BREEZE_TTS2_LANGUAGES + [name for name in BREEZE_LANGUAGES if name not in BREEZE_TTS2_LANGUAGES]
    return IO.DynamicCombo.Input(
        "language",
        options=[
            IO.DynamicCombo.Option(
                name,
                [IO.Combo.Input("model", options=list(BREEZE_MODELS))] if name in BREEZE_TTS2_LANGUAGES else [],
            )
            for name in names
        ],
        tooltip=tooltip,
    )


def _strength_input(tooltip: str) -> IO.Float.Input:
    return IO.Float.Input(
        "strength",
        default=4.0,
        min=1.0,
        max=10.0,
        step=0.1,
        display_mode=IO.NumberDisplay.slider,
        tooltip=tooltip,
    )


def _seed_input() -> IO.Int.Input:
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=2147483647,
        control_after_generate=True,
        tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless of seed.",
    )


class BreezeVoiceSelector(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="BreezeVoiceSelector",
            display_name="Breeze Voice Selector",
            category="partner/audio/Breeze",
            description="Pick a featured Breeze voice, or enter any Breeze voice id.",
            inputs=[
                IO.DynamicCombo.Input(
                    "language",
                    options=[
                        *(
                            IO.DynamicCombo.Option(language, [IO.Combo.Input("voice", options=[n for n, _ in voices])])
                            for language, voices in BREEZE_VOICES.items()
                        ),
                        IO.DynamicCombo.Option(
                            "custom",
                            [
                                IO.String.Input(
                                    "voice_id",
                                    default="",
                                    tooltip="Any Breeze voice id, e.g. a created voice shown by Preview as Text.",
                                ),
                            ],
                        ),
                    ],
                ),
            ],
            outputs=[
                IO.Custom(BREEZE_VOICE).Output(display_name="voice"),
            ],
            is_api_node=False,
        )

    @classmethod
    def execute(cls, language: dict) -> IO.NodeOutput:
        if language["language"] == "custom":
            voice_id = language["voice_id"].strip()
            if not re.fullmatch(r"[A-Za-z0-9_-]+", voice_id):
                raise ValueError("Custom voice id must be a Breeze voice id: letters, digits, '_' and '-' only.")
            return IO.NodeOutput(voice_id)
        return IO.NodeOutput(dict(BREEZE_VOICES[language["language"]])[language["voice"]])


class BreezeTextToSpeech(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="BreezeTextToSpeech",
            display_name="Breeze Text to Speech",
            category="partner/audio/Breeze",
            description="Convert text to speech with Breeze TTS 2.",
            inputs=[
                IO.Custom(BREEZE_VOICE).Input("voice"),
                IO.String.Input(
                    "text",
                    multiline=True,
                    default="",
                    tooltip="Up to 1000 characters. Audio tags such as (laughs) or (sighs) are performed, not read.",
                ),
                _language_input(
                    "Language of the text. English and Chinese can use either model; other languages use "
                    "Breeze TTS 2 Multilingual. A voice sounds best in its own language: for another language, "
                    "use a copy made with Breeze Voice Localize.",
                ),
                IO.DynamicCombo.Input(
                    "delivery",
                    options=[
                        IO.DynamicCombo.Option(
                            "neutral",
                            [
                                IO.Boolean.Input(
                                    "speaker_boost",
                                    default=False,
                                    tooltip="Keep the voice closer to its original sound.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "directed",
                            [
                                IO.String.Input(
                                    "instructions",
                                    multiline=True,
                                    default="",
                                    tooltip="How to perform the text, written in the same language as the text.",
                                ),
                                _strength_input("How strongly the voice follows the instructions."),
                            ],
                        ),
                    ],
                ),
                IO.Float.Input(
                    "speed",
                    default=1.0,
                    min=0.5,
                    max=2.0,
                    step=0.05,
                    display_mode=IO.NumberDisplay.slider,
                    tooltip="Changes the tempo without changing the pitch.",
                ),
                _seed_input(),
            ],
            outputs=[
                IO.Audio.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BreezeVoiceDesign(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="BreezeVoiceDesign",
            display_name="Breeze Voice Design",
            category="partner/audio/Breeze",
            description="Create a new voice from a text description.",
            inputs=[
                IO.String.Input(
                    "description",
                    multiline=True,
                    default="",
                    tooltip="Describe the voice, 3 to 500 characters: age, gender, accent, tone, pace.",
                ),
                IO.String.Input(
                    "preview_text",
                    multiline=True,
                    default="",
                    tooltip="The line the new voice speaks in the preview, up to 500 characters. "
                    "Write it in the selected language: the voice is built from this preview.",
                ),
                _language_input(
                    "Language of the preview text. English and Chinese can use either model; other languages use "
                    "Breeze TTS 2 Multilingual.",
                ),
                _strength_input("How closely the voice follows the description."),
                _seed_input(),
            ],
            outputs=[
                IO.Custom(BREEZE_VOICE).Output(display_name="voice"),
                IO.Audio.Output(display_name="preview"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BreezeVoiceClone(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="BreezeVoiceClone",
            display_name="Breeze Voice Clone",
            category="partner/audio/Breeze",
            description="Create a voice from a recording of one speaker.",
            inputs=[
                IO.Audio.Input(
                    "audio",
                    tooltip="One speaker, at least 3 seconds. Only the first 60 seconds are used.",
                ),
                IO.Boolean.Input("remove_background_noise", default=False),
                _seed_input(),
            ],
            outputs=[
                IO.Custom(BREEZE_VOICE).Output(display_name="voice"),
                IO.Audio.Output(display_name="preview"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BreezeVoiceRemix(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="BreezeVoiceRemix",
            display_name="Breeze Voice Remix",
            category="partner/audio/Breeze",
            description="Create a changed copy of a voice in the same language, from a description or a preset.",
            inputs=[
                IO.Custom(BREEZE_VOICE).Input("voice"),
                IO.DynamicCombo.Input(
                    "change",
                    options=[
                        IO.DynamicCombo.Option(
                            "custom",
                            [
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Describe how the voice should change, e.g. older and husky.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "preset",
                            [IO.Combo.Input("preset", options=list(BREEZE_REMIX_PRESETS))],
                        ),
                    ],
                ),
                _strength_input("Higher values change the voice more."),
                _seed_input(),
            ],
            outputs=[
                IO.Custom(BREEZE_VOICE).Output(display_name="voice"),
                IO.Audio.Output(display_name="preview"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BreezeVoiceLocalize(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="BreezeVoiceLocalize",
            display_name="Breeze Voice Localize",
            category="partner/audio/Breeze",
            description="Create a copy of a voice that speaks another language natively.",
            inputs=[
                IO.Custom(BREEZE_VOICE).Input("voice"),
                IO.Combo.Input(
                    "language",
                    options=list(BREEZE_LANGUAGES),
                    default="English",
                    tooltip="Language the new voice speaks.",
                ),
                _seed_input(),
            ],
            outputs=[
                IO.Custom(BREEZE_VOICE).Output(display_name="voice"),
                IO.Audio.Output(display_name="preview"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BreezeExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            BreezeVoiceSelector,
            BreezeTextToSpeech,
            BreezeVoiceDesign,
            BreezeVoiceClone,
            BreezeVoiceRemix,
            BreezeVoiceLocalize,
        ]


async def comfy_entrypoint() -> BreezeExtension:
    return BreezeExtension()
