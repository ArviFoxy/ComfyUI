from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


PATINA_MAPS = ["basecolor", "normal", "roughness", "metalness", "height"]
_IMAGE_SIZES = [
    ("1:1 (1024x1024)", "square_hd", 1024, 1024),
    ("1:1 (512x512)", "square", 512, 512),
    ("4:3 (1024x768)", "landscape_4_3", 1024, 768),
    ("3:4 (768x1024)", "portrait_4_3", 768, 1024),
    ("16:9 (1024x576)", "landscape_16_9", 1024, 576),
    ("9:16 (576x1024)", "portrait_16_9", 576, 1024),
]


def _image_size_input() -> IO.DynamicCombo.Input:
    return IO.DynamicCombo.Input(
        "image_size",
        options=[IO.DynamicCombo.Option(label, []) for label, _, _, _ in _IMAGE_SIZES]
        + [
            IO.DynamicCombo.Option(
                "custom",
                [
                    IO.Int.Input("width", default=1024, min=512, max=2048, step=16),
                    IO.Int.Input("height", default=1024, min=512, max=2048, step=16),
                ],
            )
        ],
        tooltip="Output texture size. Choose 'custom' for a width/height between 512 and 2048 "
        "(an 8K result comes from 4x upscaling the maps).",
    )


def _map_toggle_inputs() -> list[IO.Boolean.Input]:
    return [
        IO.Boolean.Input("basecolor", default=True, tooltip="Generate the basecolor (albedo) map."),
        IO.Boolean.Input("normal", default=True, tooltip="Generate the normal map."),
        IO.Boolean.Input("roughness", default=False, tooltip="Generate the roughness map."),
        IO.Boolean.Input("metalness", default=False, tooltip="Generate the metalness map."),
        IO.Boolean.Input("height", default=False, tooltip="Generate the height/displacement map."),
    ]

class PatinaPBRMapsNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PatinaPBRMapsNode",
            display_name="Patina PBR Material Maps",
            category="partner/3d/fal",
            essentials_category="3D",
            description="Generate PBR material maps (basecolor, normal, roughness, metalness, height) "
            "from a texture image.",
            inputs=[
                IO.Image.Input("image", tooltip="Input photograph or render to derive PBR maps from."),
                *_map_toggle_inputs(),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483646,
                    control_after_generate=True,
                    tooltip="Seed for reproducible denoising.",
                ),
                IO.Boolean.Input("safety_checker", default=False, advanced=True),
                IO.Boolean.Input(
                    "auto_downscale",
                    default=True,
                    optional=True,
                    advanced=True,
                    tooltip="Automatically downscale an input image whose longest side exceeds 2048px "
                            "(the model's input limit), preserving aspect ratio; smaller images are left as-is. "
                            "Disable to raise an error on oversized images instead.",
                ),
            ],
            outputs=[
                *[IO.Image.Output(m) for m in PATINA_MAPS],
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PatinaMaterialNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PatinaMaterialNode",
            display_name="Patina Material",
            category="partner/3d/fal",
            essentials_category="3D",
            description="Generate a complete seamlessly tiling PBR material (texture image + PBR maps) "
            "from a text prompt, up to 8K. Optionally drive it with an input image (img2img) "
            "or an image + mask (inpaint).",
            inputs=[
                IO.String.Input("prompt", multiline=True, tooltip="Describe the material/texture to generate."),
                _image_size_input(),
                *_map_toggle_inputs(),
                IO.Int.Input(
                    "upscale_factor",
                    default=0,
                    min=0,
                    max=4,
                    step=2,
                    tooltip="Seamless SeedVR upscaling of the PBR maps (the base texture is not upscaled).",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483646,
                    control_after_generate=True,
                    tooltip="Seed for reproducible generation.",
                ),
                IO.Combo.Input(
                    "tiling_mode",
                    options=["both", "horizontal", "vertical"],
                    default="both",
                    advanced=True,
                    tooltip="Tiling direction: omnidirectional, horizontal, or vertical.",
                ),
                IO.Int.Input(
                    "num_inference_steps",
                    default=8,
                    min=1,
                    max=8,
                    advanced=True,
                    tooltip="Denoising steps for texture generation.",
                ),
                IO.Int.Input(
                    "tile_size",
                    default=128,
                    min=32,
                    max=256,
                    step=2,
                    advanced=True,
                    tooltip="Tile size in latent space (64 = 512px, 128 = 1024px).",
                ),
                IO.Int.Input(
                    "tile_stride", default=64, min=16, max=128, step=2, advanced=True, tooltip="Tile stride in latent space."
                ),
                IO.Image.Input(
                    "image",
                    optional=True,
                    tooltip="Optional source image. Provided alone = img2img; with mask = inpaint.",
                ),
                IO.Mask.Input(
                    "mask",
                    optional=True,
                    tooltip="Optional inpaint mask (requires image). White = regenerate, black = keep.",
                ),
                IO.Float.Input(
                    "strength",
                    default=0.6,
                    min=0.01,
                    max=1.0,
                    step=0.01,
                    advanced=True,
                    tooltip="How much to transform the input image. Only used when an image is provided.",
                ),
                IO.Boolean.Input(
                    "prompt_expansion",
                    default=False,
                    advanced=True,
                    tooltip="Expand the prompt with an LLM for richer texture detail. Off by default: "
                    "expansion reframes the prompt as a photo and tends to wash out the metalness map.",
                ),
                IO.Boolean.Input("safety_checker", default=False, advanced=True),
            ],
            outputs=[
                IO.Image.Output("texture"),
                *[IO.Image.Output(m) for m in PATINA_MAPS],
                IO.String.Output("expanded_prompt"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PatinaMaterialExtractNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PatinaMaterialExtractNode",
            display_name="Patina Material Extract",
            category="partner/3d/fal",
            essentials_category="3D",
            description="Extract a seamlessly tiling PBR material (texture image + PBR maps) from a region of an "
            "input image, guided by a prompt.",
            inputs=[
                IO.Image.Input("image", tooltip="Image to extract a texture from."),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    tooltip='Describe which texture to extract from the image (e.g. "the wall").',
                ),
                _image_size_input(),
                *_map_toggle_inputs(),
                IO.Int.Input(
                    "upscale_factor",
                    default=0,
                    min=0,
                    max=4,
                    step=2,
                    tooltip="Seamless SeedVR upscaling of the PBR maps (the base texture is not upscaled).",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483646,
                    control_after_generate=True,
                    tooltip="Seed for reproducible generation.",
                ),
                IO.Float.Input(
                    "strength",
                    default=0.6,
                    min=0.01,
                    max=1.0,
                    step=0.01,
                    advanced=True,
                    tooltip="How much to transform the input image.",
                ),
                IO.Combo.Input(
                    "tiling_mode",
                    options=["both", "horizontal", "vertical"],
                    default="both",
                    advanced=True,
                    tooltip="Tiling direction: omnidirectional, horizontal, or vertical.",
                ),
                IO.Int.Input(
                    "num_inference_steps",
                    default=8,
                    min=1,
                    max=8,
                    advanced=True,
                    tooltip="Denoising steps for texture generation.",
                ),
                IO.Int.Input(
                    "tile_size",
                    default=128,
                    min=32,
                    max=256,
                    step=2,
                    advanced=True,
                    tooltip="Tile size in latent space (64 = 512px, 128 = 1024px).",
                ),
                IO.Int.Input(
                    "tile_stride", default=64, min=16, max=128, step=2, advanced=True, tooltip="Tile stride in latent space."
                ),
                IO.Boolean.Input(
                    "prompt_expansion",
                    default=False,
                    advanced=True,
                    tooltip="Expand the prompt with an LLM for richer texture detail. Off by default: "
                    "expansion reframes the prompt as a photo and tends to wash out the metalness map.",
                ),
                IO.Boolean.Input("safety_checker", default=False, advanced=True),
            ],
            outputs=[
                IO.Image.Output("texture"),
                *[IO.Image.Output(m) for m in PATINA_MAPS],
                IO.String.Output("expanded_prompt"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PatinaExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            PatinaPBRMapsNode,
            PatinaMaterialNode,
            PatinaMaterialExtractNode,
        ]


async def comfy_entrypoint() -> PatinaExtension:
    return PatinaExtension()
