from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

VIDEO_MODELS = ["p-video-2"]
REFERENCE_VIDEO_MODELS = ["p-video-2-pro-reference"]
ASPECT_RATIOS = ["16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "1:1"]
RESOLUTIONS = ["720p", "1080p"]
FPS_OPTIONS = ["24", "48"]
DURATIONS = ["auto"] + [str(i) for i in range(1, 21)]
MAX_PROMPT_LENGTH = 5000
UPSCALE_FRAME_LIMITS = {"720p": 2400, "1080p": 1200, "2K": 600, "4K": 300}
UPSCALE_FPS_OPTIONS = ["source", "16", "24", "25", "30", "48", "50", "60"]
MAX_REFERENCE_IMAGES = 9
PRO_RESOLUTIONS = ["480p", "768p", "1080p", "2k", "4k"]
AVATAR_VOICES = [
    "Achernar (Female)",
    "Achird (Male)",
    "Algenib (Male)",
    "Algieba (Male)",
    "Alnilam (Male)",
    "Aoede (Female)",
    "Autonoe (Female)",
    "Callirrhoe (Female)",
    "Charon (Male)",
    "Despina (Female)",
    "Enceladus (Male)",
    "Erinome (Female)",
    "Fenrir (Male)",
    "Gacrux (Female)",
    "Iapetus (Male)",
    "Kore (Female)",
    "Laomedeia (Female)",
    "Leda (Female)",
    "Orus (Male)",
    "Puck (Male)",
    "Pulcherrima (Female)",
    "Rasalgethi (Male)",
    "Sadachbia (Male)",
    "Sadaltager (Male)",
    "Schedar (Male)",
    "Sulafat (Female)",
    "Umbriel (Male)",
    "Vindemiatrix (Female)",
    "Zephyr (Female)",
    "Zubenelgenubi (Male)",
]
AVATAR_LANGUAGES = [
    "English (US)",
    "English (UK)",
    "Spanish",
    "French",
    "German",
    "Italian",
    "Portuguese (Brazil)",
    "Japanese",
    "Korean",
    "Hindi",
]


def _generation_inputs() -> list:
    return [
        IO.Combo.Input(
            "duration",
            options=DURATIONS,
            default="5",
            tooltip="Length of the video in seconds. 'auto' lets the model choose the length from the prompt. "
            "Ignored when audio is connected: the video then follows the audio length, rounded up to a whole "
            "second, up to 20 seconds.",
        ),
        IO.Combo.Input(
            "resolution",
            options=RESOLUTIONS,
            default="720p",
            tooltip="Output resolution. 720p renders about 0.9 megapixels (1280x704 at 16:9), "
            "1080p about 2 megapixels (1920x1088 at 16:9).",
        ),
        IO.Combo.Input(
            "fps",
            options=FPS_OPTIONS,
            default="24",
            tooltip="Frames per second. 48 fps is not available with draft at 1080p.",
        ),
        IO.Boolean.Input(
            "draft",
            default=False,
            tooltip="Faster, less detailed render, billed at 60% of the standard rate.",
        ),
        IO.Boolean.Input(
            "generate_audio",
            default=True,
            tooltip="Generate a soundtrack for the video. Ignored when audio is connected, "
            "which becomes the soundtrack instead.",
        ),
        IO.Boolean.Input(
            "enhance_prompt",
            default=True,
            advanced=True,
            tooltip="Rewrite the prompt with more detail before generation; short prompts need it. "
            "Turn it off to reproduce a result exactly with the same seed.",
        ),
        IO.Audio.Input(
            "audio",
            optional=True,
            tooltip="Audio that drives the motion and becomes the soundtrack. At least 1 second long; "
            "audio longer than 20 seconds is truncated. Sets the video length instead of duration.",
        ),
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            step=1,
            display_mode=IO.NumberDisplay.number,
            control_after_generate=True,
            tooltip="Seed for the generation. The same seed reproduces a result exactly only when "
            "enhance_prompt is off.",
        ),
    ]


def _text_to_video_option(model_id: str) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        model_id,
        [
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip=f"Describes the video, its motion and its sound. Up to {MAX_PROMPT_LENGTH} characters.",
            ),
            IO.Combo.Input(
                "aspect_ratio",
                options=ASPECT_RATIOS,
                default="16:9",
                tooltip="Aspect ratio of the output video.",
            ),
            *_generation_inputs(),
        ],
    )


def _image_to_video_option(model_id: str) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        model_id,
        [
            IO.Image.Input(
                "first_frame",
                tooltip="Image the video starts from. The output keeps the aspect ratio of this image.",
            ),
            IO.Image.Input(
                "last_frame",
                optional=True,
                tooltip="Image the video ends on. Its aspect ratio must be close to the first frame's.",
            ),
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip=f"Describes how the scene moves and sounds. Up to {MAX_PROMPT_LENGTH} characters.",
            ),
            *_generation_inputs(),
        ],
    )


def _reference_to_video_option(model_id: str) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        model_id,
        [
            IO.Autogrow.Input(
                "images",
                template=IO.Autogrow.TemplatePrefix(
                    IO.Image.Input("image"), prefix="image_", min=0, max=MAX_REFERENCE_IMAGES
                ),
                tooltip="Reference images, referred to in the prompt as @Image1 to @Image9 in connection order. "
                "Up to 9 images, counting the first and last frames, and up to 12 references in total.",
            ),
            IO.Autogrow.Input(
                "videos",
                template=IO.Autogrow.TemplatePrefix(IO.Video.Input("video"), prefix="video_", min=0, max=3),
                tooltip="Reference videos, referred to in the prompt as @Video1 to @Video3 in connection order. "
                "Each 2 to 15 seconds at up to 60 fps, 15 seconds in total. Videos above 1080p are downscaled.",
            ),
            IO.Autogrow.Input(
                "audios",
                template=IO.Autogrow.TemplatePrefix(IO.Audio.Input("audio"), prefix="audio_", min=0, max=3),
                tooltip="Reference audio, referred to in the prompt as @Audio1 to @Audio3 in connection order. "
                "Up to 15 seconds in total.",
            ),
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip=f"Describes the video. Refer to the references as @Image1, @Video1 or @Audio1. "
                f"Up to {MAX_PROMPT_LENGTH} characters.",
            ),
            IO.Image.Input("first_frame", optional=True),
            IO.Image.Input("last_frame", optional=True),
            IO.Boolean.Input(
                "keep_audio",
                default=False,
                tooltip="Use the connected audio as the soundtrack and generate the video to match it. "
                "Needs exactly one audio. Shorter audio is followed by generated sound, longer audio is cut to "
                "the duration, and audio within 1 second of the duration sets the video length.",
            ),
            IO.Combo.Input("duration", options=[str(i) for i in range(5, 15)], default="5"),
            IO.Combo.Input(
                "resolution",
                options=PRO_RESOLUTIONS,
                default="768p",
                tooltip="1080p, 2k and 4k upscale the 768p video.",
            ),
            IO.Combo.Input(
                "mode",
                options=["cost", "speed"],
                default="speed",
                tooltip="'cost' is cheaper, 'speed' renders faster.",
            ),
            IO.Combo.Input(
                "aspect_ratio",
                options=["adaptive", *ASPECT_RATIOS],
                default="16:9",
                tooltip="'adaptive' uses the most common aspect ratio among the references; "
                "when enhance_prompt is on, the prompt rewrite picks the ratio instead.",
            ),
            IO.Combo.Input(
                "enhance_prompt",
                options=["off", "turbo", "max"],
                default="turbo",
                advanced=True,
                tooltip="Rewrite the prompt with more detail before generation; 'max' is slower. "
                "Keep it on when the prompt refers to references by number. "
                "A first or last frame always uses 'turbo'.",
            ),
            IO.Int.Input(
                "seed",
                default=42,
                min=0,
                max=2147483647,
                step=1,
                display_mode=IO.NumberDisplay.number,
                control_after_generate=True,
                tooltip="Seed for the generation. The same seed reproduces a result exactly only when "
                "enhance_prompt is off.",
            ),
        ],
    )


class PrunaTextToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PrunaTextToVideoNode",
            display_name="Pruna P-Video-2 Text to Video",
            category="partner/video/Pruna",
            description="Generates a video from a text prompt using Pruna video models, "
            "with optional generated sound or an audio track to drive it.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_text_to_video_option(model_id) for model_id in VIDEO_MODELS],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PrunaImageToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PrunaImageToVideoNode",
            display_name="Pruna P-Video-2 Image to Video",
            category="partner/video/Pruna",
            description="Animates an image into a video using Pruna video models, "
            "with an optional last frame, generated sound or audio track.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_image_to_video_option(model_id) for model_id in VIDEO_MODELS],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PrunaPVideoUpscaleNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PrunaPVideoUpscaleNode",
            display_name="Pruna P-Video Upscale",
            category="partner/video/Pruna",
            description="Upscales a video to 720p, 1080p, 2K or 4K using Pruna P-Video Upscale, "
            "keeping its aspect ratio and audio.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Video to upscale, up to 512 MiB.",
                ),
                IO.Combo.Input(
                    "target",
                    options=list(UPSCALE_FRAME_LIMITS),
                    default="1080p",
                    tooltip="Output pixel area: 720p about 0.9 megapixels, 1080p 2.1, 2K 3.7, 4K 8.3. "
                    "A video already this large keeps its size and is only enhanced. Maximum length: "
                    "2400, 1200, 600 or 300 frames, about 100, 50, 25 or 12.5 seconds at 24 fps.",
                ),
                IO.Combo.Input(
                    "fps",
                    options=UPSCALE_FPS_OPTIONS,
                    default="source",
                    tooltip="Output frame rate. 'source' keeps the rate of the video, up to 60. "
                    "A higher rate is interpolated. Output above 30 fps costs twice as much, except with turbo.",
                ),
                IO.Boolean.Input(
                    "turbo",
                    default=False,
                    tooltip="Faster upscale with softer detail, at a lower price.",
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PrunaReferenceToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PrunaReferenceToVideoNode",
            display_name="Pruna P-Video-2 Pro Reference to Video",
            category="partner/video/Pruna",
            description="Generates a video from a prompt guided by reference images, videos and audio "
            "using Pruna video models.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_reference_to_video_option(model_id) for model_id in REFERENCE_VIDEO_MODELS],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PrunaAvatarNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PrunaAvatarNode",
            display_name="Pruna P-Video-2 Pro Avatar",
            category="partner/video/Pruna",
            description="Generates a talking video from a portrait and speech using Pruna P-Video-2 Pro Avatar: "
            "your own audio, or a script spoken with text-to-speech.",
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip="Portrait the video starts from. The video keeps its aspect ratio from 1:2 to 4:1; "
                    "more extreme images, such as 1:5, are cropped to 9:16 or 16:9.",
                ),
                IO.DynamicCombo.Input(
                    "speech",
                    options=[
                        IO.DynamicCombo.Option(
                            "script",
                            [
                                IO.String.Input(
                                    "script",
                                    multiline=True,
                                    default="",
                                    tooltip="Words the person speaks with text-to-speech. The video matches "
                                    "the length of the speech; speech longer than 3 minutes is cut at 3 minutes.",
                                ),
                                IO.Combo.Input("voice", options=AVATAR_VOICES, default="Zephyr (Female)"),
                                IO.Combo.Input("language", options=AVATAR_LANGUAGES, default="English (US)"),
                                IO.String.Input(
                                    "voice_prompt",
                                    default="Say the following.",
                                    tooltip="How the script is spoken: tone, pacing, accent, emotion. "
                                    "It is not spoken itself.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "audio",
                            [
                                IO.Audio.Input(
                                    "audio",
                                    tooltip="Speech the person lip-syncs, at least 1 second. The video matches "
                                    "its length; audio longer than 3 minutes is cut at 3 minutes.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Drive the video with a text-to-speech script or your own audio.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="The person is talking.",
                    tooltip=f"Describes what the video shows. Up to {MAX_PROMPT_LENGTH} characters.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=PRO_RESOLUTIONS,
                    default="768p",
                    tooltip="1080p, 2k and 4k upscale the 768p video. 2k is limited to 150 seconds and 4k to 60 seconds.",
                ),
                IO.Boolean.Input(
                    "enhance_prompt",
                    default=True,
                    advanced=True,
                    tooltip="Add the motion seen in the portrait, such as background, lights and body movement, "
                    "to the prompt. Turn it off to use the prompt as written and to reproduce a result exactly "
                    "with the same seed.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed for the generation. The same seed reproduces a result exactly only when "
                    "enhance_prompt is off.",
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PrunaExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            PrunaTextToVideoNode,
            PrunaImageToVideoNode,
            PrunaPVideoUpscaleNode,
            PrunaReferenceToVideoNode,
            PrunaAvatarNode,
        ]


async def comfy_entrypoint() -> PrunaExtension:
    return PrunaExtension()
