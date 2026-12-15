"""
ComfyUI X Rodin3D(Deemos) API Nodes

Rodin API docs: https://developer.hyper3d.ai/

"""

from inspect import cleandoc

from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

COMMON_PARAMETERS = [
    IO.Int.Input(
        "Seed",
        default=0,
        min=0,
        max=65535,
        display_mode=IO.NumberDisplay.number,
        optional=True,
    ),
    IO.Combo.Input("Material_Type", options=["PBR", "Shaded"], default="PBR", optional=True),
    IO.Combo.Input(
        "Polygon_count",
        options=["4K-Quad", "8K-Quad", "18K-Quad", "50K-Quad", "200K-Triangle"],
        default="18K-Quad",
        optional=True,
    ),
]


class Rodin3D_Regular(IO.ComfyNode):
    """Generate 3D Assets using Rodin API"""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Rodin3D_Regular",
            display_name="Rodin 3D Generate - Regular Generate",
            category="partner/3d/Rodin",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                IO.Image.Input("Images"),
                *COMMON_PARAMETERS,
            ],
            outputs=[
                IO.String.Output(display_name="3D Model Path"),  # for backward compatibility only
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Rodin3D_Detail(IO.ComfyNode):
    """Generate 3D Assets using Rodin API"""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Rodin3D_Detail",
            display_name="Rodin 3D Generate - Detail Generate",
            category="partner/3d/Rodin",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                IO.Image.Input("Images"),
                *COMMON_PARAMETERS,
            ],
            outputs=[
                IO.String.Output(display_name="3D Model Path"),  # for backward compatibility only
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Rodin3D_Smooth(IO.ComfyNode):
    """Generate 3D Assets using Rodin API"""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Rodin3D_Smooth",
            display_name="Rodin 3D Generate - Smooth Generate",
            category="partner/3d/Rodin",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                IO.Image.Input("Images"),
                *COMMON_PARAMETERS,
            ],
            outputs=[
                IO.String.Output(display_name="3D Model Path"),  # for backward compatibility only
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Rodin3D_Sketch(IO.ComfyNode):
    """Generate 3D Assets using Rodin API"""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Rodin3D_Sketch",
            display_name="Rodin 3D Generate - Sketch Generate",
            category="partner/3d/Rodin",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                IO.Image.Input("Images"),
                IO.Int.Input(
                    "Seed",
                    default=0,
                    min=0,
                    max=65535,
                    display_mode=IO.NumberDisplay.number,
                    optional=True,
                ),
            ],
            outputs=[
                IO.String.Output(display_name="3D Model Path"),  # for backward compatibility only
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Rodin3D_Gen2(IO.ComfyNode):
    """Generate 3D Assets using Rodin API"""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Rodin3D_Gen2",
            display_name="Rodin 3D Generate - Gen-2 Generate",
            category="partner/3d/Rodin",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                IO.Image.Input("Images"),
                IO.Int.Input(
                    "Seed",
                    default=0,
                    min=0,
                    max=65535,
                    display_mode=IO.NumberDisplay.number,
                    optional=True,
                ),
                IO.Combo.Input("Material_Type", options=["PBR", "Shaded"], default="PBR", optional=True),
                IO.Combo.Input(
                    "Polygon_count",
                    options=[
                        "4K-Quad",
                        "8K-Quad",
                        "18K-Quad",
                        "50K-Quad",
                        "2K-Triangle",
                        "20K-Triangle",
                        "150K-Triangle",
                        "500K-Triangle",
                    ],
                    default="500K-Triangle",
                    optional=True,
                ),
                IO.Boolean.Input("TAPose", default=False, advanced=True),
            ],
            outputs=[
                IO.String.Output(display_name="3D Model Path"),  # for backward compatibility only
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


_MODE_REGULAR = "Regular"
_MODE_FAST = "Fast"
_MODE_EXTREME_HIGH = "Extreme-High"

_REGULAR_POLY_OPTIONS = [
    "Default",
    "4K-Quad",
    "8K-Quad",
    "18K-Quad",
    "50K-Quad",
    "2K-Triangle",
    "20K-Triangle",
    "150K-Triangle",
    "500K-Triangle",
    "1M-Triangle",
]

_TEXTURE_MODE_OPTIONS = ["Default", "legacy", "extreme-low", "low", "medium", "high"]
_GEOMETRY_FORMAT_OPTIONS = ["glb", "fbx", "obj", "stl"]
_MATERIAL_OPTIONS = ["PBR", "Shaded", "All", "None"]


def _build_mode_input(name: str = "mode") -> IO.DynamicCombo.Input:
    return IO.DynamicCombo.Input(
        name,
        options=[
            IO.DynamicCombo.Option(
                _MODE_REGULAR,
                [
                    IO.Combo.Input(
                        "tier",
                        options=["Gen-2.5-Low", "Gen-2.5-Medium", "Gen-2.5-High"],
                        default="Gen-2.5-High",
                        tooltip="Quality tier. Higher tiers produce higher-fidelity geometry.",
                    ),
                    IO.Combo.Input(
                        "polygon_count",
                        options=_REGULAR_POLY_OPTIONS,
                        default="Default",
                        tooltip="Preset face count. 'Default' uses the server's default for the selected tier.",
                    ),
                    IO.Boolean.Input(
                        "creative",
                        default=False,
                        tooltip="Creative mode (Medium/High only). Enhances generative robustness.",
                    ),
                ],
            ),
            IO.DynamicCombo.Option(
                _MODE_FAST,
                [
                    IO.Combo.Input(
                        "tier",
                        options=[
                            "Gen-2.5-Extreme-Low",
                            "Gen-2.5-Low",
                            "Gen-2.5-Medium",
                            "Gen-2.5-High",
                        ],
                        default="Gen-2.5-Low",
                    ),
                    IO.Int.Input(
                        "mesh_faces",
                        default=20000,
                        min=1000,
                        max=20000,
                        display_mode=IO.NumberDisplay.number,
                        tooltip="Mesh face count (1K-20K in Fast mode).",
                    ),
                ],
            ),
            IO.DynamicCombo.Option(
                _MODE_EXTREME_HIGH,
                [
                    IO.Combo.Input("mesh_mode", options=["Raw", "Quad"], default="Raw"),
                    IO.Int.Input(
                        "mesh_faces",
                        default=1000000,
                        min=20000,
                        max=2000000,
                        display_mode=IO.NumberDisplay.number,
                        tooltip=(
                            "Mesh face count. Raw mode: 20K-2M. "
                            "Quad mode: keep under 200K (upstream may reject higher values)."
                        ),
                    ),
                    IO.Boolean.Input(
                        "is_micro",
                        default=False,
                        tooltip="Enable micro detail (Extreme-High only).",
                    ),
                    IO.Boolean.Input(
                        "creative",
                        default=False,
                        tooltip="Creative mode. Enhances generative robustness.",
                    ),
                ],
            ),
        ],
        tooltip=(
            "Generation mode. Regular = balanced. Fast = 1K-20K faces for rapid prototyping. "
            "Extreme-High = 20K-2M faces with optional micro details."
        ),
    )


def _build_common_inputs(*, include_image_only: bool) -> list:
    inputs: list = [
        IO.Combo.Input("material", options=_MATERIAL_OPTIONS, default="Shaded"),
        IO.Combo.Input("geometry_file_format", options=_GEOMETRY_FORMAT_OPTIONS, default="glb"),
        IO.Combo.Input(
            "texture_mode",
            options=_TEXTURE_MODE_OPTIONS,
            default="Default",
            optional=True,
            tooltip="Texture quality preset. 'Default' uses the server's default for the selected tier.",
        ),
        IO.Int.Input(
            "seed",
            default=0,
            min=0,
            max=65535,
            display_mode=IO.NumberDisplay.number,
            control_after_generate=True,
            optional=True,
        ),
        IO.Boolean.Input(
            "TAPose", default=False, optional=True, advanced=True, tooltip="T/A pose for human-like models."
        ),
        IO.Boolean.Input(
            "hd_texture", default=False, optional=True, advanced=True, tooltip="High-quality texture enhancement."
        ),
        IO.Boolean.Input(
            "texture_delight",
            default=False,
            optional=True,
            advanced=True,
            tooltip="Remove baked lighting from textures.",
        ),
    ]
    if include_image_only:
        inputs.append(
            IO.Boolean.Input(
                "use_original_alpha",
                default=False,
                optional=True,
                advanced=True,
                tooltip="Preserve image transparency.",
            )
        )
    inputs.extend(
        [
            IO.Boolean.Input(
                "addon_highpack",
                default=False,
                optional=True,
                advanced=True,
                tooltip="HighPack addon: 4K textures and ~16x faces in Quad mode.",
            ),
            IO.Int.Input(
                "bbox_width",
                default=0,
                min=0,
                max=300,
                display_mode=IO.NumberDisplay.number,
                optional=True,
                advanced=True,
                tooltip="Bounding-box width (side to side). Set to 0 with the others to skip bbox.",
            ),
            IO.Int.Input(
                "bbox_height",
                default=0,
                min=0,
                max=300,
                display_mode=IO.NumberDisplay.number,
                optional=True,
                advanced=True,
                tooltip="Bounding-box height (vertical).",
            ),
            IO.Int.Input(
                "bbox_length",
                default=0,
                min=0,
                max=300,
                display_mode=IO.NumberDisplay.number,
                optional=True,
                advanced=True,
                tooltip="Bounding-box length (front to back).",
            ),
            IO.Int.Input(
                "height_cm",
                default=0,
                min=0,
                max=10000,
                display_mode=IO.NumberDisplay.number,
                optional=True,
                advanced=True,
                tooltip="Approximate model height in centimeters (0 to skip).",
            ),
        ]
    )
    return inputs


class Rodin3D_Gen25_Image(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Rodin3D_Gen25_Image",
            display_name="Rodin 3D Gen-2.5 - Image to 3D",
            category="partner/3d/Rodin",
            description=(
                "Generate a 3D model from 1-5 reference images via Rodin Gen-2.5. "
                "Pick a mode (Fast / Regular / Extreme-High) to tune quality vs. cost."
            ),
            inputs=[
                IO.Autogrow.Input(
                    "images",
                    template=IO.Autogrow.TemplatePrefix(IO.Image.Input("image"), prefix="image", min=1, max=5),
                    tooltip="1-5 images. The first image is used for materials when multi-view.",
                ),
                _build_mode_input(),
                *_build_common_inputs(include_image_only=True),
            ],
            outputs=[IO.File3DAny.Output(display_name="model_file")],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Rodin3D_Gen25_Text(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Rodin3D_Gen25_Text",
            display_name="Rodin 3D Gen-2.5 - Text to 3D",
            category="partner/3d/Rodin",
            description=(
                "Generate a 3D model from a text prompt via Rodin Gen-2.5. "
                "Pick a mode (Fast / Regular / Extreme-High) to tune quality vs. cost."
            ),
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text prompt for the 3D model.",
                ),
                _build_mode_input(),
                *_build_common_inputs(include_image_only=False),
            ],
            outputs=[IO.File3DAny.Output(display_name="model_file")],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Rodin3DExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            Rodin3D_Regular,
            Rodin3D_Detail,
            Rodin3D_Smooth,
            Rodin3D_Sketch,
            Rodin3D_Gen2,
            Rodin3D_Gen25_Image,
            Rodin3D_Gen25_Text,
        ]


async def comfy_entrypoint() -> Rodin3DExtension:
    return Rodin3DExtension()
