from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


class HiggsfieldMotionTransferNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="HiggsfieldMotionTransferNode",
            display_name="Higgsfield Genjutsu Motion Transfer",
            category="partner/video/Higgsfield",
            description="Recast a video with new characters, locations or styles from reference images while "
            "keeping its motion, camera movement and timing.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "genjutsu-v1.0",
                            [
                                IO.Video.Input(
                                    "video",
                                    tooltip="Source video whose motion, camera movement, timing and audio are "
                                    "kept. At least 4 seconds; only the first 30 seconds are used.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_images",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Image.Input("reference_image"),
                                        names=[f"image_{i}" for i in range(1, 9)],
                                        min=1,
                                    ),
                                    tooltip="1 to 8 images of the characters, locations or styles to use.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Optional. Describe the result, for example which reference "
                                    "replaces which person, or a new setting.",
                                ),
                                IO.Combo.Input("resolution", options=["480p", "720p", "1080p"], default="720p"),
                                IO.Int.Input(
                                    "seed",
                                    default=42,
                                    min=0,
                                    max=2147483647,
                                    control_after_generate=True,
                                    tooltip="Seed controls whether the node should re-run; "
                                    "results are non-deterministic regardless of seed.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HiggsfieldExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [HiggsfieldMotionTransferNode]


async def comfy_entrypoint() -> HiggsfieldExtension:
    return HiggsfieldExtension()
