from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

ASPECT_RATIOS = {"16:9": 16 / 9, "9:16": 9 / 16, "1:1": 1.0, "4:3": 4 / 3, "3:4": 3 / 4, "21:9": 21 / 9}


def _prompt_input(tooltip: str | None) -> IO.String.Input:
    return IO.String.Input("prompt", multiline=True, default="", tooltip=tooltip)


def _settings_inputs(aspect_ratios: list[str], aspect_default: str, aspect_tooltip: str | None) -> list:
    return [
        IO.Int.Input("duration", default=5, min=4, max=30, step=1, display_mode=IO.NumberDisplay.number),
        IO.Combo.Input("aspect_ratio", options=aspect_ratios, default=aspect_default, tooltip=aspect_tooltip),
        IO.Combo.Input("resolution", options=["1080p"]),
        IO.Boolean.Input("generate_audio", default=True),
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=4294967295,
            control_after_generate=True,
            tooltip="Changing the seed re-runs the node; MAGI-2 results vary even with the same seed.",
        ),
    ]


class Magi2TextToVideoApi(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="Magi2TextToVideoApi",
            display_name="MAGI-2 Text to Video",
            category="partner/video/MAGI",
            description="Generate a 1080p video of 4 to 30 seconds with native audio from a text prompt.",
            inputs=[
                _prompt_input(None),
                *_settings_inputs(list(ASPECT_RATIOS), "16:9", None),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Magi2ImageToVideoApi(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="Magi2ImageToVideoApi",
            display_name="MAGI-2 Image to Video",
            category="partner/video/MAGI",
            description="Animate a first frame, or move from a first frame to a last frame, into a 1080p video "
            "of 4 to 30 seconds with native audio.",
            inputs=[
                IO.Image.Input("first_frame"),
                _prompt_input(None),
                *_settings_inputs(
                    ["auto", *ASPECT_RATIOS],
                    "auto",
                    "auto picks the ratio closest to the first frame. "
                    "MAGI-2 stretches the frames to the chosen ratio.",
                ),
                IO.Image.Input("last_frame", optional=True),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Magi2ReferenceToVideoApi(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        clip_tooltip = (
            "Clips longer than 30 s are trimmed to their first 30 s, and each type is trimmed to 30 s in total. "
            "Audio shorter than 2 s is padded with silence; video must be at least 2 s."
        )
        return IO.Schema(
            node_id="Magi2ReferenceToVideoApi",
            display_name="MAGI-2 Reference to Video",
            category="partner/video/MAGI",
            description="Generate a 1080p video of 4 to 30 seconds with native audio, guided by reference images, "
            "videos and audio to keep characters, locations, camera moves or voices consistent.",
            inputs=[
                _prompt_input(
                    "Refer to references as @Image1, @Video1, @Audio1 "
                    "(numbered per type, in input order; every image of a batch counts)."
                ),
                IO.Autogrow.Input(
                    "reference_images",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("reference_image"),
                        names=[f"image_{i}" for i in range(1, 11)],
                        min=0,
                    ),
                    tooltip="Up to 10 images in total.",
                ),
                IO.Autogrow.Input(
                    "reference_videos",
                    template=IO.Autogrow.TemplateNames(
                        IO.Video.Input("reference_video"),
                        names=[f"video_{i}" for i in range(1, 6)],
                        min=0,
                    ),
                    tooltip=clip_tooltip,
                ),
                IO.Autogrow.Input(
                    "reference_audios",
                    template=IO.Autogrow.TemplateNames(
                        IO.Audio.Input("reference_audio"),
                        names=[f"audio_{i}" for i in range(1, 6)],
                        min=0,
                    ),
                    tooltip=clip_tooltip,
                ),
                *_settings_inputs(list(ASPECT_RATIOS), "16:9", None),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MagiExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [Magi2TextToVideoApi, Magi2ImageToVideoApi, Magi2ReferenceToVideoApi]


async def comfy_entrypoint() -> MagiExtension:
    return MagiExtension()
