from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

SEED_TOOLTIP = "Seed controls whether the node should re-run; results are non-deterministic regardless of seed."


def _seed_input() -> IO.Int.Input:
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=2147483647,
        control_after_generate=True,
        tooltip=SEED_TOOLTIP,
    )


def _remake_characters_input() -> IO.Autogrow.Input:
    return IO.Autogrow.Input(
        "characters",
        template=IO.Autogrow.TemplatePrefix(IO.Image.Input("character"), prefix="character_", min=1, max=10),
        tooltip="Up to 10 characters, one image each, numbered in connection order.",
    )


def _remix_inputs(max_duration: int) -> list[IO.Input]:
    return [
        IO.Image.Input(
            "image",
            tooltip="The character that replaces the main person in the video. One image.",
        ),
        IO.Video.Input(
            "video",
            tooltip="The motion source. Only the main (front, center) person is replaced; others stay. "
            f"0.5-{max_duration} s, up to 100 MB.",
        ),
        IO.Combo.Input(
            "model",
            options=["V3", "V4"],
            default="V4",
            tooltip="V4 keeps the character's proportions and details; "
            "V3 slims the character toward human proportions.",
        ),
    ]


class ViggleVideoRemixNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ViggleVideoRemixNode",
            display_name="Viggle Video Remix",
            category="partner/video/Viggle",
            description="Replace the main person in a video with a character from an image, keeping the "
            "video's motion, using Viggle. Cost scales with output duration.",
            inputs=[
                *_remix_inputs(max_duration=90),
                IO.DynamicCombo.Input(
                    "background",
                    options=[
                        IO.DynamicCombo.Option("original", []),
                        IO.DynamicCombo.Option("solid", [IO.Color.Input("color", default="#00b140")]),
                    ],
                    tooltip="original keeps the video's scene; solid paints a flat color behind the character.",
                ),
                _seed_input(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ViggleVideoRemixTransparentNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ViggleVideoRemixTransparentNode",
            display_name="Viggle Video Remix (Transparent)",
            category="partner/video/Viggle",
            description="Replace the main person in a video with a character from an image using Viggle, and "
            "return the frames plus a mask of the character. Use Join Image with Alpha and Save WEBM to write "
            "a transparent video. Cost scales with output duration.",
            inputs=[
                *_remix_inputs(max_duration=60),
                _seed_input(),
            ],
            outputs=[
                IO.Image.Output("images", tooltip="Frames at 25 fps."),
                IO.Mask.Output(
                    "mask",
                    tooltip="1 where the background is. Use Join Image with Alpha and Save WEBM for a "
                    "transparent video; add Invert Mask before Image Composite Masked.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ViggleRemakeNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ViggleRemakeNode",
            display_name="Viggle Remake",
            category="partner/video/Viggle",
            description="Replace people in a video with characters from images using Viggle Remake, keeping the "
            "video's motion, camera, timing and audio. Cost scales with the driving video's duration.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="The driving video, up to 100 MB: 5-16 s for normal and planner, 5-60 s for agent. "
                    "The output is 24 fps.",
                ),
                IO.DynamicCombo.Input(
                    "mode",
                    options=[
                        IO.DynamicCombo.Option(
                            "planner",
                            [
                                _remake_characters_input(),
                                IO.String.Input(
                                    "targets",
                                    multiline=True,
                                    default="",
                                    tooltip="One line per character, in order: which person it replaces, "
                                    "e.g. 'the dancer in red'. Leave empty to replace the main person with "
                                    "character 1; other characters are then unused.",
                                ),
                                _seed_input(),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "normal",
                            [
                                IO.Image.Input("character", tooltip="Replaces the main person in the video."),
                                _seed_input(),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "agent",
                            [
                                _remake_characters_input(),
                                IO.String.Input(
                                    "instruction",
                                    multiline=True,
                                    default="",
                                    tooltip="Describe the edit in plain words, e.g. 'replace the dancer in white "
                                    "with the first character'.",
                                ),
                                _seed_input(),
                            ],
                        ),
                    ],
                    tooltip="planner plans the edit first, about 736p. normal is the cheapest: 480p, one "
                    "character, and it may restyle the scene. agent lets an AI agent run the whole edit, about "
                    "736p, and takes videos up to 60 s.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ViggleExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            ViggleVideoRemixNode,
            ViggleVideoRemixTransparentNode,
            ViggleRemakeNode,
        ]


async def comfy_entrypoint() -> ViggleExtension:
    return ViggleExtension()
