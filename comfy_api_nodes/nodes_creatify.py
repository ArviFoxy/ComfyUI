from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

BOREAL_ASPECT_RATIOS = {"16:9": 16 / 9, "9:16": 9 / 16, "1:1": 1.0, "4:3": 4 / 3, "3:4": 3 / 4}


def _seed_input(tooltip: str) -> IO.Int.Input:
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=2147483647,
        control_after_generate=True,
        tooltip=tooltip,
    )


def _boreal_settings_inputs(aspect_ratio_tooltip: str) -> list[IO.Input]:
    return [
        IO.Combo.Input("resolution", options=["768p", "1088p", "2k"], default="768p"),
        IO.Combo.Input(
            "aspect_ratio",
            options=["auto", *BOREAL_ASPECT_RATIOS],
            default="auto",
            tooltip=aspect_ratio_tooltip,
        ),
        IO.Int.Input("duration", default=5, min=1, max=15, tooltip="At 2k the maximum is 14 seconds."),
        IO.Combo.Input(
            "prompt_enhancement",
            options=["auto", "ads", "general", "none"],
            default="auto",
            tooltip="auto and ads rewrite the prompt for a video ad and can add spoken lines; general rewrites it "
            "for any other video; none renders the prompt as written.",
        ),
        _seed_input(
            "Seed controls whether the node should re-run. Creatify picks its own randomness: "
            "with prompt_enhancement none the same inputs give the same video."
        ),
    ]


class CreatifyBorealH3VideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="CreatifyBorealH3VideoNode",
            display_name="Creatify Boreal-H3 Video",
            category="partner/video/Creatify",
            description="Creatify Boreal-H3, Creatify's post-trained H3 model built for video ads. "
            "Generate video with sound from text, optionally starting from a first frame and ending on a last frame.",
            search_aliases=["boreal", "h3", "text to video", "image to video", "first last frame"],
            inputs=[
                IO.String.Input("prompt", multiline=True, default=""),
                IO.Image.Input("first_frame", optional=True),
                IO.Image.Input("last_frame", optional=True, tooltip="Needs a first frame."),
                *_boreal_settings_inputs(
                    "Used without a first frame. With a first frame keep auto: the video follows the frame's ratio."
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class CreatifyBorealH3ReferenceVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="CreatifyBorealH3ReferenceVideoNode",
            display_name="Creatify Boreal-H3 Reference to Video",
            category="partner/video/Creatify",
            description="Creatify Boreal-H3, Creatify's post-trained H3 model built for video ads. "
            "Generate video with sound guided by reference images, videos and audio.",
            search_aliases=["boreal", "h3", "reference to video", "reference video", "motion transfer"],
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
                    "At least one image or video is required, 12 references at most in total.",
                ),
                IO.Autogrow.Input(
                    "reference_videos",
                    template=IO.Autogrow.TemplateNames(
                        IO.Video.Input("reference_video"),
                        names=[f"video_{i}" for i in range(1, 4)],
                        min=0,
                    ),
                    optional=True,
                    tooltip="Up to 3 videos of at least 1 second, referred to as @Video1..@Video3. Billed for at most "
                    "15 seconds of video in total. Their sound is reused when the prompt asks to continue it; "
                    "a new line in the prompt replaces it.",
                ),
                IO.Autogrow.Input(
                    "reference_audios",
                    template=IO.Autogrow.TemplateNames(
                        IO.Audio.Input("reference_audio"),
                        names=[f"audio_{i}" for i in range(1, 4)],
                        min=0,
                    ),
                    optional=True,
                    tooltip="Up to 3 clips, referred to as @Audio1..@Audio3. Speech guides the voice, not the words; "
                    "instrumental music can become the soundtrack.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Refer to references as @Image1, @Video1, @Audio1.",
                ),
                *_boreal_settings_inputs("auto follows the first reference image, otherwise the first reference video."),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class CreatifyAurora2AvatarNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="CreatifyAurora2AvatarNode",
            display_name="Creatify Aurora 2.0 Avatar",
            category="partner/video/Creatify",
            description="Creatify Aurora 2.0: turn one photo and a speech or song clip into a talking or singing video. "
            "The video is as long as the audio and keeps it unchanged.",
            search_aliases=["aurora", "avatar", "talking head", "lip sync", "photo to video", "singing"],
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip="At least 256 pixels on each side, aspect ratio between 1:4 and 4:1. "
                    "The video keeps the photo's aspect ratio.",
                ),
                IO.Audio.Input(
                    "audio",
                    tooltip="Speech or song, up to 60 seconds (14 at 2k). Billed per started second.",
                ),
                IO.Combo.Input("resolution", options=["480p", "720p", "1080p", "2k"], default="720p"),
                IO.String.Input(
                    "text_prompt",
                    multiline=True,
                    default="",
                    tooltip="Optional: scene, camera, lighting, expression or motion.",
                ),
                _seed_input("Seed controls whether the node should re-run; results are non-deterministic regardless of seed."),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class CreatifyExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            CreatifyBorealH3VideoNode,
            CreatifyBorealH3ReferenceVideoNode,
            CreatifyAurora2AvatarNode,
        ]


async def comfy_entrypoint() -> CreatifyExtension:
    return CreatifyExtension()
