from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

PIKA_H3_FLEX_ASPECT_RATIOS = ["auto", "21:9", "16:9", "3:2", "4:3", "5:4", "1:1", "4:5", "3:4", "2:3", "9:16", "9:21"]


def _seed_input() -> IO.Int.Input:
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=2147483647,
        control_after_generate=True,
        tooltip="With rewrite_prompt off, the same seed repeats the video exactly. "
        "A local run with the same seed gives a different result.",
    )


def _audio_seed_input() -> IO.Int.Input:
    return IO.Int.Input("seed", default=42, min=0, max=2147483647, control_after_generate=True)


def _h3_flex_settings_inputs(aspect_ratio_tooltip: str) -> list[IO.Input]:
    return [
        IO.Combo.Input(
            "resolution",
            options=["480p", "768p", "1080p", "2k", "4k"],
            default="768p",
            tooltip="1080p and above render at 768p and upscale once. The same seed at 480p gives a different video.",
        ),
        IO.Combo.Input(
            "aspect_ratio",
            options=PIKA_H3_FLEX_ASPECT_RATIOS,
            default="auto",
            tooltip=aspect_ratio_tooltip,
        ),
        IO.Int.Input(
            "duration",
            default=5,
            min=5,
            max=15,
            tooltip="The output length follows a frame grid: 5 seconds gives 124 frames, about 5.17 seconds.",
        ),
        IO.Boolean.Input(
            "rewrite_prompt",
            default=False,
            tooltip="Let Pika expand the prompt first. The same seed then gives a different video on each run.",
        ),
        _seed_input(),
    ]


class PikaH3FlexVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PikaH3FlexVideoNode",
            display_name="Pika H3 Flex Video",
            category="partner/video/Pika",
            description="Pika H3 Flex, Pika's post-trained MiniMax H3. "
            "Generate video with synchronized audio from text and optional first and last frames.",
            search_aliases=["minimax h3", "h3 flex", "pika h3", "text to video", "image to video", "first last frame"],
            inputs=[
                IO.String.Input("prompt", multiline=True, default=""),
                IO.Image.Input("first_frame", optional=True),
                IO.Image.Input("last_frame", optional=True),
                *_h3_flex_settings_inputs("auto follows the first connected frame, otherwise the prompt."),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PikaH3FlexReferenceVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PikaH3FlexReferenceVideoNode",
            display_name="Pika H3 Flex Reference to Video",
            category="partner/video/Pika",
            description="Pika H3 Flex, Pika's post-trained MiniMax H3. "
            "Generate or edit video with synchronized audio guided by reference images, videos and audio.",
            search_aliases=["minimax h3", "h3 flex", "pika h3", "video editing", "motion transfer", "reference video"],
            inputs=[
                IO.Autogrow.Input(
                    "reference_images",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("reference_image"),
                        names=[f"image_{i}" for i in range(1, 10)],
                        min=0,
                    ),
                    optional=True,
                    tooltip="Up to 9 images, referred to in the prompt as @Image1..@Image9 in connection order. "
                    "At least one image or video is required.",
                ),
                IO.Autogrow.Input(
                    "reference_videos",
                    template=IO.Autogrow.TemplateNames(
                        IO.Video.Input("reference_video"),
                        names=[f"video_{i}" for i in range(1, 4)],
                        min=0,
                    ),
                    optional=True,
                    tooltip="Up to 3 videos, referred to in the prompt as @Video1..@Video3 in connection order. "
                    "2-15 seconds each, 15 seconds in total. Billed per second.",
                ),
                IO.Autogrow.Input(
                    "reference_audios",
                    template=IO.Autogrow.TemplateNames(
                        IO.Audio.Input("reference_audio"),
                        names=[f"audio_{i}" for i in range(1, 4)],
                        min=0,
                    ),
                    optional=True,
                    tooltip="Up to 3 clips, referred to in the prompt as @Audio1..@Audio3. "
                    "2-15 seconds each, 15 seconds in total. When copied to the output, clips play in connection order, "
                    "ahead of the sound of connected videos, whichever number the prompt names.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Refer to references as @Image1, @Video1, @Audio1, or as <Picture 1>, <Video 1>, <Audio 1>.",
                ),
                IO.Boolean.Input(
                    "reference_video_audio",
                    default=True,
                    tooltip="The sound of connected videos is copied to the output. Turn this off for new ambience or "
                    "motion transfer with new music. A talking head with no dialogue in the prompt then gets invented "
                    "speech.",
                ),
                *_h3_flex_settings_inputs(
                    "auto follows a reference video, otherwise the prompt. Reference images do not affect it."
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PikaSoundtrackNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PikaSoundtrackNode",
            display_name="Pika Soundtrack",
            category="partner/video/Pika",
            description="Generate a synchronized soundtrack for a video with Pika. "
            "The picture and length are kept; only the audio is replaced.",
            search_aliases=["video to audio", "foley", "sound design"],
            inputs=[
                IO.Video.Input("video", tooltip="Up to 10 minutes."),
                IO.String.Input(
                    "instruction",
                    multiline=True,
                    default="",
                    tooltip="What the audio should be: sound effects, ambience, music or style. "
                    "Leave empty to derive it from the picture.",
                ),
                _audio_seed_input(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PikaSFXNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PikaSFXNode",
            display_name="Pika SFX",
            category="partner/audio/Pika",
            description="Generate a sound effect from a text description with Pika.",
            search_aliases=["sound effects", "text to audio", "foley"],
            inputs=[
                IO.String.Input("prompt", multiline=True, default=""),
                IO.Float.Input("duration", default=5.0, min=1.0, max=20.0, step=0.1),
                _audio_seed_input(),
            ],
            outputs=[IO.Audio.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PikaMusicNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PikaMusicNode",
            display_name="Pika Music",
            category="partner/audio/Pika",
            description="Generate music from a text description and optional lyrics, or cover a song, with Pika.",
            search_aliases=["text to music", "song", "music cover"],
            inputs=[
                IO.DynamicCombo.Input(
                    "mode",
                    options=[
                        IO.DynamicCombo.Option(
                            "text to music",
                            [
                                IO.String.Input("prompt", multiline=True, default=""),
                                IO.String.Input(
                                    "lyrics",
                                    multiline=True,
                                    default="",
                                    tooltip="Optional. Section tags like [Verse] and [Chorus] are allowed.",
                                ),
                                IO.Float.Input("duration", default=30.0, min=10.0, max=360.0, step=0.1),
                                IO.Boolean.Input(
                                    "rewrite_prompt",
                                    default=False,
                                    tooltip="Expand a short or vague prompt with a model before generating.",
                                ),
                                _audio_seed_input(),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "cover",
                            [
                                IO.Audio.Input(
                                    "source_audio",
                                    tooltip="The song to cover. The result has the same length, clamped to 5-360 seconds.",
                                ),
                                IO.String.Input("prompt", multiline=True, default=""),
                                IO.String.Input(
                                    "lyrics",
                                    multiline=True,
                                    default="",
                                    tooltip="Optional. Section tags like [Verse] and [Chorus] are allowed.",
                                ),
                                IO.Boolean.Input(
                                    "rewrite_prompt",
                                    default=False,
                                    tooltip="Expand a short or vague prompt with a model before generating.",
                                ),
                                _audio_seed_input(),
                            ],
                        ),
                    ],
                ),
            ],
            outputs=[IO.Audio.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PikaExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            PikaH3FlexVideoNode,
            PikaH3FlexReferenceVideoNode,
            PikaSoundtrackNode,
            PikaSFXNode,
            PikaMusicNode,
        ]


async def comfy_entrypoint() -> PikaExtension:
    return PikaExtension()
