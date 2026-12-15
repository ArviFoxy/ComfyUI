from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


class ClarityCrystalUpscaleNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ClarityCrystalUpscaleNode",
            display_name="Clarity AI Crystal Upscale",
            category="partner/image/Clarity AI",
            description="Upscale an image with Clarity AI's Crystal Upscaler, a high-fidelity upscaler that stays "
            "faithful to the original and restores faces, skin, and fine texture. Maximum output: 100 megapixels.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "crystal-upscaler",
                            [
                                IO.Image.Input("image"),
                                IO.Float.Input(
                                    "scale_factor",
                                    default=2.0,
                                    min=1.0,
                                    max=200.0,
                                    step=0.1,
                                    display_mode=IO.NumberDisplay.number,
                                    tooltip="Factor to multiply the image width and height by. "
                                    "The output is limited to 100 megapixels.",
                                ),
                                IO.Int.Input(
                                    "creativity",
                                    default=0,
                                    min=0,
                                    max=10,
                                    display_mode=IO.NumberDisplay.slider,
                                    tooltip="Higher values let the model reconstruct more detail instead of "
                                    "strictly preserving the original. Has no effect on images whose shorter "
                                    "side is 256 pixels or less.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ClarityCrystalVideoUpscaleNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ClarityCrystalVideoUpscaleNode",
            display_name="Clarity AI Crystal Video Upscale",
            category="partner/video/Clarity AI",
            description="Upscale a video with Clarity AI's Crystal Video Upscaler, a high-fidelity upscaler that stays "
            "faithful to the source. Output is limited to 9 megapixels per frame (for example 4000x2250), and long "
            "clips come back at a lower resolution. Clips above 30 fps cost 2x, above 60 fps 3x, and so on.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "crystal-video-upscaler",
                            [
                                IO.Video.Input("video"),
                                IO.Float.Input(
                                    "scale_factor",
                                    default=2.0,
                                    min=1.0,
                                    max=200.0,
                                    step=0.1,
                                    display_mode=IO.NumberDisplay.number,
                                    tooltip="Factor to multiply the video width and height by. The output is "
                                    "limited to 9 megapixels per frame and 360 megapixel-seconds per clip, so "
                                    "large or long videos are upscaled by less.",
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


class ClarityAIExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [ClarityCrystalUpscaleNode, ClarityCrystalVideoUpscaleNode]


async def comfy_entrypoint() -> ClarityAIExtension:
    return ClarityAIExtension()
