from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension
from comfy_api_nodes.apis.tripo import (
    TRIPO_BIPED_ANIMATIONS,
    TripoAnimation,
    TripoModelVersion,
    TripoOrientation,
    TripoOutFormat,
    TripoRigModelVersion,
    TripoRigType,
    TripoSpec,
    TripoStyle,
    TripoTextureModelVersion,
)

SEED_MAX = 2**31 - 1


FACE_LIMIT_TOOLTIP = (
    "Maximum face count. -1 lets Tripo pick adaptively (about 1.4M faces on v3.1, 1.9M on v3.5; "
    "with detailed geometry 2M and 4.7M). Tripo clamps quad meshes silently at 150,000."
)


def model_outputs(
    legacy: bool,
    glb_tooltip: str = "Empty when quad is enabled.",
    fbx_tooltip: str = "Only populated when quad is enabled.",
) -> list:
    outputs = [
        IO.Custom("MODEL_TASK_ID").Output(display_name="model task_id"),
        IO.File3DGLB.Output(display_name="GLB", tooltip=glb_tooltip),
        IO.File3DFBX.Output(display_name="FBX", tooltip=fbx_tooltip),
    ]
    return [IO.String.Output(display_name="model_file"), *outputs] if legacy else outputs


def style_input() -> IO.Combo.Input:
    return IO.Combo.Input(
        "style",
        options=TripoStyle,
        default="None",
        optional=True,
        tooltip="No longer supported by Tripo and ignored. Kept for older workflows.",
    )


def texture_inputs() -> list:
    return [
        IO.Boolean.Input(
            "texture",
            default=True,
            optional=True,
            tooltip="Generate texture maps. Off returns bare geometry and ignores pbr.",
        ),
        IO.Boolean.Input(
            "pbr",
            default=True,
            optional=True,
            tooltip="PBR material maps (base color, metallic, roughness, normal). Requires texture.",
        ),
    ]


def seed_input(name: str) -> IO.Int.Input:
    return IO.Int.Input(name, default=42, min=0, max=SEED_MAX, optional=True, advanced=True)


def texture_quality_input() -> IO.Combo.Input:
    return IO.Combo.Input(
        "texture_quality",
        default="standard",
        options=["standard", "detailed", "extreme"],
        optional=True,
        advanced=True,
        tooltip="detailed = HD textures, extreme = 8K Ultra textures.",
    )


def upscale_input() -> IO.Boolean.Input:
    return IO.Boolean.Input(
        "upscale",
        default=False,
        optional=True,
        tooltip="Upscale the input image before generation (on Text to Model, the generated concept image). "
        "Large gain for images under about 256 px, little above. Only with model_version v3.5-20261108.",
    )


def texture_alignment_input() -> IO.Combo.Input:
    return IO.Combo.Input(
        "texture_alignment",
        default="original_image",
        options=["original_image", "geometry"],
        optional=True,
        advanced=True,
    )


def orientation_input() -> IO.Combo.Input:
    return IO.Combo.Input(
        "orientation",
        options=TripoOrientation,
        default=TripoOrientation.DEFAULT,
        optional=True,
        advanced=True,
    )


def geometry_inputs(auto_size: bool) -> list:
    return [
        IO.Int.Input("face_limit", default=-1, min=-1, max=5000000, optional=True, advanced=True, tooltip=FACE_LIMIT_TOOLTIP),
        IO.Boolean.Input(
            "quad",
            default=False,
            optional=True,
            advanced=True,
            tooltip="Quad mesh output. Tripo delivers quad meshes as FBX, so the result "
            "arrives on the FBX output and the GLB output stays empty.",
        ),
        IO.Combo.Input(
            "geometry_quality",
            default="standard",
            options=["standard", "detailed"],
            optional=True,
            advanced=True,
        ),
        IO.Boolean.Input(
            "smart_low_poly",
            default=False,
            optional=True,
            advanced=True,
            tooltip="Low-poly mesh with clean, hand-crafted style topology (500-20,000 faces, quad 500-10,000). "
            "Best for simple subjects; complex ones may fail.",
        ),
        IO.Boolean.Input(
            "auto_size",
            default=auto_size,
            optional=True,
            advanced=True,
            tooltip="Scale textured models to their real-world size in meters. Tripo stores the size as the model's "
            "scene transform and bakes it in when the model is converted, rigged or retargeted; ignored without texture.",
        ),
    ]


def hidden_inputs() -> list:
    return [


        IO.Hidden.unique_id,
    ]


def text_to_model_inputs(legacy: bool) -> list:
    return [
        IO.String.Input("prompt", multiline=True),
        IO.String.Input("negative_prompt", multiline=True, optional=True, tooltip="Up to 255 characters."),
        IO.Combo.Input(
            "model_version", options=TripoModelVersion, default=TripoModelVersion.v3_1_20260211, optional=True
        ),
        *([style_input()] if legacy else []),
        *texture_inputs(),
        seed_input("image_seed"),
        seed_input("model_seed"),
        seed_input("texture_seed"),
        texture_quality_input(),
        *geometry_inputs(auto_size=True),
        upscale_input(),
    ]


class TripoTextToModelNode(IO.ComfyNode):
    """
    Generates 3D models synchronously based on a text prompt using Tripo's API.
    """

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoTextToModelNode",
            display_name="Tripo: Text to Model (Legacy)",
            category="partner/3d/Tripo",
            inputs=text_to_model_inputs(legacy=True),
            outputs=model_outputs(legacy=True),
            hidden=hidden_inputs(),
            is_output_node=True,
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoTextToModelNodeV2(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoTextToModelNodeV2",
            display_name="Tripo: Text to Model",
            category="partner/3d/Tripo",
            inputs=text_to_model_inputs(legacy=False),
            outputs=model_outputs(legacy=False),
            hidden=hidden_inputs(),
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def image_to_model_inputs(legacy: bool) -> list:
    return [
        IO.Image.Input("image"),
        IO.Combo.Input(
            "model_version",
            options=TripoModelVersion,
            default=TripoModelVersion.v3_1_20260211,
            tooltip="The model version to use for generation",
            optional=True,
        ),
        *([style_input()] if legacy else []),
        *texture_inputs(),
        seed_input("model_seed"),
        orientation_input(),
        seed_input("texture_seed"),
        texture_quality_input(),
        texture_alignment_input(),
        *geometry_inputs(auto_size=True),
        upscale_input(),
    ]


class TripoImageToModelNode(IO.ComfyNode):
    """
    Generates 3D models synchronously based on a single image using Tripo's API.
    """

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoImageToModelNode",
            display_name="Tripo: Image to Model (Legacy)",
            category="partner/3d/Tripo",
            inputs=image_to_model_inputs(legacy=True),
            outputs=model_outputs(legacy=True),
            hidden=hidden_inputs(),
            is_output_node=True,
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoImageToModelNodeV2(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoImageToModelNodeV2",
            display_name="Tripo: Image to Model",
            category="partner/3d/Tripo",
            inputs=image_to_model_inputs(legacy=False),
            outputs=model_outputs(legacy=False),
            hidden=hidden_inputs(),
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoMultiviewToModelNode(IO.ComfyNode):
    """
    Generates 3D models synchronously based on up to four images (front, left, back, right) using Tripo's API.
    """

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoMultiviewToModelNode",
            display_name="Tripo: Multiview to Model",
            category="partner/3d/Tripo",
            inputs=[
                IO.Image.Input("image"),
                IO.Image.Input("image_left", optional=True),
                IO.Image.Input("image_back", optional=True),
                IO.Image.Input("image_right", optional=True),
                IO.Combo.Input(
                    "model_version",
                    options=TripoModelVersion,
                    default=TripoModelVersion.v3_1_20260211,
                    optional=True,
                    tooltip="The model version to use for generation",
                ),
                orientation_input(),
                *texture_inputs(),
                seed_input("model_seed"),
                seed_input("texture_seed"),
                texture_quality_input(),
                texture_alignment_input(),
                *geometry_inputs(auto_size=False),
                upscale_input(),
            ],
            outputs=model_outputs(legacy=True),
            hidden=hidden_inputs(),
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoImageToMultiviewNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoImageToMultiviewNode",
            display_name="Tripo: Image to Multiview",
            category="partner/3d/Tripo",
            description="Generates front, left, back and right views of the subject. Feed them into "
            "Tripo: Multiview to Model, or refine them first with Tripo: Edit Multiview.",
            inputs=[IO.Image.Input("image")],
            outputs=[
                IO.Custom("MULTIVIEW_TASK_ID").Output(display_name="multiview task_id"),
                IO.Image.Output(display_name="front"),
                IO.Image.Output(display_name="left"),
                IO.Image.Output(display_name="back"),
                IO.Image.Output(display_name="right"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoEditMultiviewNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoEditMultiviewNode",
            display_name="Tripo: Edit Multiview",
            category="partner/3d/Tripo",
            description="Edits the views of a Tripo: Image to Multiview result with per-view text instructions. "
            "Views without an instruction stay unchanged. Feed the images into Tripo: Multiview to Model; "
            "an edited set cannot be edited again.",
            inputs=[
                IO.Custom("MULTIVIEW_TASK_ID").Input("multiview_task_id"),
                IO.String.Input("front_prompt", default="", multiline=True, optional=True),
                IO.String.Input("left_prompt", default="", multiline=True, optional=True),
                IO.String.Input("back_prompt", default="", multiline=True, optional=True),
                IO.String.Input("right_prompt", default="", multiline=True, optional=True),
            ],
            outputs=[
                IO.Image.Output(display_name="front"),
                IO.Image.Output(display_name="left"),
                IO.Image.Output(display_name="back"),
                IO.Image.Output(display_name="right"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def texture_model_inputs(legacy: bool) -> list:
    return [
        IO.Custom("MODEL_TASK_ID,SEGMENT_TASK_ID").Input("model_task_id"),
        *(
            [
                IO.Boolean.Input(
                    "texture",
                    default=True,
                    optional=True,
                    tooltip="Ignored: this node always generates textures. Kept for older workflows.",
                )
            ]
            if legacy
            else []
        ),
        IO.Boolean.Input(
            "pbr",
            default=True,
            optional=True,
            tooltip="PBR material maps (base color, metallic, roughness, normal); off gives a plain color texture.",
        ),
        seed_input("texture_seed"),
        texture_quality_input(),
        texture_alignment_input(),
        IO.String.Input(
            "texture_prompt",
            default="",
            multiline=True,
            optional=True,
            tooltip="Optional text guidance for texturing. Required in practice for imported "
            "models (Tripo: Import Model), which carry no source image to infer colors from. "
            "Cannot be combined with reference images.",
        ),
        IO.Combo.Input(
            "model_version",
            options=TripoTextureModelVersion,
            default=TripoTextureModelVersion.v3_0_20250812,
            optional=True,
        ),
        IO.Image.Input(
            "style_image",
            optional=True,
            tooltip="Reference image for the artistic style of the textures. Only used together with texture_prompt.",
        ),
        IO.DynamicCombo.Input(
            "reference",
            options=[
                IO.DynamicCombo.Option("none", []),
                IO.DynamicCombo.Option(
                    "image",
                    [IO.Image.Input("reference_image", tooltip="Single reference image the textures should follow.")],
                ),
                IO.DynamicCombo.Option(
                    "multiview",
                    [
                        IO.Image.Input("image_front", tooltip="Front view (0°)."),
                        IO.Image.Input("image_left", tooltip="Left view (90°)."),
                        IO.Image.Input("image_back", tooltip="Back view (180°)."),
                        IO.Image.Input("image_right", tooltip="Right view (270°)."),
                    ],
                ),
            ],
            optional=True,
            tooltip="Reference images guiding the textures. Cannot be combined with texture_prompt or style_image.",
        ),
        IO.String.Input(
            "part_names",
            default="",
            optional=True,
            advanced=True,
            tooltip="Comma-separated part names from Tripo: Segment Model to texture. Empty textures every part.",
        ),
    ]


def texture_model_outputs(legacy: bool) -> list:
    return model_outputs(
        legacy,
        glb_tooltip="Empty when the source is a quad mesh or an FBX import.",
        fbx_tooltip="Tripo returns FBX for quad meshes and FBX imports; empty otherwise.",
    )


class TripoTextureNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoTextureNode",
            display_name="Tripo: Texture model (Legacy)",
            category="partner/3d/Tripo",
            inputs=texture_model_inputs(legacy=True),
            outputs=texture_model_outputs(legacy=True),
            hidden=hidden_inputs(),
            is_output_node=True,
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoTextureNodeV2(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoTextureNodeV2",
            display_name="Tripo: Texture model",
            category="partner/3d/Tripo",
            inputs=texture_model_inputs(legacy=False),
            outputs=texture_model_outputs(legacy=False),
            hidden=hidden_inputs(),
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoRigNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoRigNode",
            display_name="Tripo: Rig model",
            category="partner/3d/Tripo",
            inputs=[
                IO.Custom("MODEL_TASK_ID").Input("original_model_task_id"),
                IO.Combo.Input(
                    "model_version",
                    options=TripoRigModelVersion,
                    default=TripoRigModelVersion.v1_0_20240301,
                    optional=True,
                    tooltip="v1.0: humanoid (biped) characters only, 90+ animation presets. "
                    "v2.5: non-humanoid creatures (quadruped, hexapod, octopod, avian, serpentine, aquatic).",
                ),
                IO.Combo.Input(
                    "rig_type",
                    options=["auto", *[t.value for t in TripoRigType]],
                    default="auto",
                    optional=True,
                    tooltip="Skeleton type. 'auto' runs Tripo's free rig check first and uses the recommended type.",
                ),
                IO.Combo.Input(
                    "spec",
                    options=TripoSpec,
                    default=TripoSpec.TRIPO,
                    optional=True,
                    tooltip="Bone naming: Tripo native or Mixamo-compatible. Tripo cannot retarget its animation presets "
                    "onto a v1.0 rig made with the mixamo spec; use tripo for Tripo: Retarget rigged model.",
                ),
                IO.Combo.Input(
                    "out_format",
                    options=TripoOutFormat,
                    default=TripoOutFormat.GLB,
                    optional=True,
                    tooltip="Output file format; the result arrives on the matching output.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("RIG_TASK_ID").Output(display_name="rig task_id"),
                IO.File3DGLB.Output(display_name="GLB", tooltip="Populated when out_format is glb."),
                IO.File3DFBX.Output(display_name="FBX", tooltip="Populated when out_format is fbx."),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoRetargetNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoRetargetNode",
            display_name="Tripo: Retarget rigged model",
            category="partner/3d/Tripo",
            inputs=[
                IO.Custom("RIG_TASK_ID").Input("original_model_task_id"),
                IO.Combo.Input(
                    "animation",
                    options=[*[a.value for a in TripoAnimation], *TRIPO_BIPED_ANIMATIONS],
                    tooltip="preset:* animations work with both rig models. preset:biped:* animations are made for rigs "
                    "from model v1.0-20240301; a v2.5 rig accepts only chop, climb, dive, fall, hurt, idle, jump, run, "
                    "shoot, slash, turn and walk.",
                ),
                IO.Combo.Input(
                    "out_format",
                    options=TripoOutFormat,
                    default=TripoOutFormat.GLB,
                    optional=True,
                    tooltip="Output file format; the result arrives on the matching output.",
                ),
                IO.Boolean.Input(
                    "export_with_geometry",
                    default=True,
                    optional=True,
                    advanced=True,
                    tooltip="Include the mesh in the export; off exports the animated skeleton only.",
                ),
                IO.Boolean.Input(
                    "animate_in_place",
                    default=False,
                    optional=True,
                    advanced=True,
                    tooltip="Play the animation in place, without root displacement.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("RETARGET_TASK_ID").Output(display_name="retarget task_id"),
                IO.File3DGLB.Output(display_name="GLB", tooltip="Populated when out_format is glb."),
                IO.File3DFBX.Output(display_name="FBX", tooltip="Populated when out_format is fbx."),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoRigCheckNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoRigCheckNode",
            display_name="Tripo: Rig Check",
            category="partner/3d/Tripo",
            description="Checks whether a model can be rigged and which skeleton type Tripo recommends.",
            inputs=[IO.Custom("MODEL_TASK_ID").Input("model_task_id")],
            outputs=[
                IO.Boolean.Output(display_name="riggable"),
                IO.String.Output(
                    display_name="rig_type",
                    tooltip="Recommended skeleton: biped, quadruped, hexapod, octopod, avian, serpentine or aquatic; "
                    "'others' when the model is not riggable.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoSegmentNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoSegmentNode",
            display_name="Tripo: Segment Model",
            category="partner/3d/Tripo",
            description="Splits a model into parts. The part names feed Tripo: Complete Mesh Parts, "
            "Tripo: Retopology and Tripo: Convert model.",
            inputs=[IO.Custom("MODEL_TASK_ID").Input("model_task_id")],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("SEGMENT_TASK_ID").Output(display_name="segment task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.String.Output(display_name="part_names", tooltip="Comma-separated names of the parts."),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoMeshCompleteNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoMeshCompleteNode",
            display_name="Tripo: Complete Mesh Parts",
            category="partner/3d/Tripo",
            description="Completes the parts of a segmented model and repairs missing regions.",
            inputs=[
                IO.Custom("SEGMENT_TASK_ID").Input("segment_task_id"),
                IO.String.Input(
                    "part_names",
                    default="",
                    optional=True,
                    tooltip="Comma-separated part names to complete. Empty completes every part.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MODEL_TASK_ID").Output(display_name="model task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoRetopologyNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoRetopologyNode",
            display_name="Tripo: Retopology",
            category="partner/3d/Tripo",
            description="Rebuilds a low-poly mesh with clean topology from a high-poly model.",
            inputs=[
                IO.Custom("MODEL_TASK_ID,SEGMENT_TASK_ID").Input("model_task_id"),
                IO.Int.Input(
                    "face_limit",
                    default=-1,
                    min=-1,
                    max=20000,
                    tooltip="Target face count: 500-20,000 triangles or 500-10,000 quads. -1 lets Tripo choose.",
                ),
                IO.Boolean.Input(
                    "quad",
                    default=False,
                    tooltip="Quad mesh output. Tripo delivers quad meshes as FBX, so the result "
                    "arrives on the FBX output and the GLB output stays empty.",
                ),
                IO.Boolean.Input(
                    "bake",
                    default=True,
                    optional=True,
                    advanced=True,
                    tooltip="Bake the source textures onto the low-poly mesh.",
                ),
                IO.String.Input(
                    "part_names",
                    default="",
                    optional=True,
                    advanced=True,
                    tooltip="Comma-separated part names from Tripo: Segment Model. Empty processes the whole model.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MODEL_TASK_ID").Output(display_name="model task_id"),
                IO.File3DGLB.Output(display_name="GLB", tooltip="Empty when quad is enabled."),
                IO.File3DFBX.Output(display_name="FBX", tooltip="Only populated when quad is enabled."),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoSmartUVNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoSmartUVNode",
            display_name="Tripo: Smart UV",
            category="partner/3d/Tripo",
            description="Re-unwraps the UVs of a model and remaps its textures, rig and animation onto the new layout. "
            "The input must not exceed 80,000 triangles (a quad counts as two); reduce larger models with "
            "Tripo: Retopology or a face_limit first.",
            inputs=[
                IO.Custom("MODEL_TASK_ID,RIG_TASK_ID,RETARGET_TASK_ID,SEGMENT_TASK_ID").Input("model_task_id"),
                IO.Boolean.Input(
                    "bake",
                    default=True,
                    tooltip="Bake the existing textures onto the new UV layout. Off skips the bake and returns the model without its colour textures.",
                ),
            ],
            outputs=[
                *model_outputs(
                    False,
                    glb_tooltip="Empty when the source model is FBX.",
                    fbx_tooltip="Only populated when the source model is FBX, e.g. a quad mesh.",
                ),
                IO.Image.Output(display_name="UV atlas"),
            ],
            hidden=hidden_inputs(),
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def smart_segment_inputs() -> list:
    return [
        IO.Combo.Input("granularity", options=["coarse", "medium", "fine"], default="medium", optional=True),
        IO.String.Input(
            "hint",
            default="",
            multiline=True,
            optional=True,
            tooltip="Optional text naming the parts to look for, e.g. 'game character with sword and armor'.",
        ),
    ]


class TripoSmartSegmentNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoSmartSegmentNode",
            display_name="Tripo: Smart Segment",
            category="partner/3d/Tripo",
            description="Splits a model into semantically meaningful parts and names them. From an image, Tripo first "
            "generates the model. The segment task_id feeds Tripo: Complete Mesh Parts, Tripo: Retopology, "
            "Tripo: Texture model and Tripo: Convert model like a Tripo: Segment Model result.",
            inputs=[
                IO.DynamicCombo.Input(
                    "source",
                    options=[
                        IO.DynamicCombo.Option(
                            "model",
                            [
                                IO.Custom("MODEL_TASK_ID").Input(
                                    "model_task_id",
                                    tooltip="A GLB result. Quad (FBX) meshes must go through Tripo: Convert model (GLTF) first.",
                                ),
                                *smart_segment_inputs(),
                            ],
                        ),
                        IO.DynamicCombo.Option("image", [IO.Image.Input("image"), *smart_segment_inputs()]),
                    ],
                    tooltip="Segment an existing model, or generate a model from an image and segment it.",
                ),
            ],
            outputs=[
                IO.Custom("SEGMENT_TASK_ID").Output(display_name="segment task_id"),
                IO.Custom("MODEL_TASK_ID").Output(
                    display_name="model task_id", tooltip="The model that was segmented (generated from the image, or imported)."
                ),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.String.Output(display_name="part_names", tooltip="Comma-separated names of the parts."),
                IO.String.Output(display_name="parts", tooltip="Tripo's description of the parts it found."),
                IO.Image.Output(display_name="mask"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoConversionNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoConversionNode",
            display_name="Tripo: Convert model",
            category="partner/3d/Tripo",
            inputs=[
                IO.Custom("MODEL_TASK_ID,RIG_TASK_ID,RETARGET_TASK_ID,SEGMENT_TASK_ID").Input("original_model_task_id"),
                IO.Combo.Input("format", options=["GLTF", "USDZ", "FBX", "OBJ", "STL", "3MF"]),
                IO.Boolean.Input("quad", default=False, optional=True, advanced=True),
                IO.Int.Input(
                    "face_limit",
                    default=-1,
                    min=-1,
                    max=2000000,
                    optional=True,
                    advanced=True,
                ),
                IO.Int.Input(
                    "texture_size",
                    default=4096,
                    min=128,
                    max=8192,
                    optional=True,
                    advanced=True,
                ),
                IO.Combo.Input(
                    "texture_format",
                    options=["BMP", "DPX", "HDR", "JPEG", "OPEN_EXR", "PNG", "TARGA", "TIFF", "WEBP"],
                    default="JPEG",
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input("force_symmetry", default=False, optional=True, advanced=True),
                IO.Boolean.Input("flatten_bottom", default=False, optional=True, advanced=True),
                IO.Float.Input(
                    "flatten_bottom_threshold",
                    default=0.01,
                    min=0.01,
                    max=1.0,
                    optional=True,
                    advanced=True,
                    tooltip="Flattening depth used with flatten_bottom.",
                ),
                IO.Boolean.Input("pivot_to_center_bottom", default=False, optional=True, advanced=True),
                IO.Float.Input(
                    "scale_factor",
                    default=1.0,
                    min=0.01,
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "with_animation",
                    default=True,
                    optional=True,
                    advanced=True,
                    tooltip="Keep the skeleton and animation of rigged or retargeted models.",
                ),
                IO.Boolean.Input("pack_uv", default=False, optional=True, advanced=True),
                IO.Boolean.Input(
                    "bake",
                    default=True,
                    optional=True,
                    advanced=True,
                    tooltip="Bake advanced materials into the base textures for broader compatibility.",
                ),
                IO.String.Input("part_names", default="", optional=True, advanced=True),  # comma-separated list
                IO.Combo.Input(
                    "fbx_preset",
                    options=["blender", "mixamo", "3dsmax", "bake_scale"],
                    default="blender",
                    optional=True,
                    advanced=True,
                    tooltip="FBX compatibility preset. bake_scale bakes the scale transform into the geometry.",
                ),
                IO.Boolean.Input("export_vertex_colors", default=False, optional=True, advanced=True),
                IO.Combo.Input(
                    "export_orientation",
                    options=["default", "+x", "-x", "+y", "-y"],
                    default="default",
                    optional=True,
                    advanced=True,
                    tooltip="Forward axis of the exported model. default keeps Tripo's +x.",
                ),
                IO.Boolean.Input("animate_in_place", default=False, optional=True, advanced=True),
            ],
            outputs=[
                IO.File3DAny.Output(
                    display_name="model_3d",
                    tooltip="Converted model in the requested format. OBJ is delivered by Tripo as a ZIP archive "
                    "(mesh, material and textures).",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoImportModelNode(IO.ComfyNode):
    """Imports an external 3D model into Tripo, producing a MODEL_TASK_ID for post-processing nodes."""

    SUPPORTED_FORMATS = ("glb", "fbx", "obj", "stl")

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoImportModelNode",
            display_name="Tripo: Import Model",
            category="partner/3d/Tripo",
            description="Import an external 3D model (e.g. from Rodin, Hy3D or a local file) into Tripo "
            "to use it with Tripo's post-processing nodes: Texture, Rig, Convert. "
            "GLB is recommended: textures survive import only when embedded in the file. "
            "Note that texturing an imported model requires a texture prompt.",
            inputs=[
                IO.MultiType.Input(
                    "model_3d",
                    types=[IO.File3DGLB, IO.File3DFBX, IO.File3DOBJ, IO.File3DSTL, IO.File3DAny],
                    tooltip="3D model to import (GLB / FBX / OBJ / STL, up to 150 MB). "
                    "OBJ and STL files carry no embedded textures.",
                ),
            ],
            outputs=[
                IO.Custom("MODEL_TASK_ID").Output(display_name="model task_id"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _p1_textured_inputs(*, include_image_alignment: bool) -> list:
    """Inputs shown inside the 'Textured' branch of the P1 output_mode DynamicCombo."""
    inputs: list = [
        IO.Boolean.Input("pbr", default=True, tooltip="Include PBR maps. When on, base texture is forced on too."),
        IO.Combo.Input(
            "texture_quality",
            options=["standard", "detailed", "extreme"],
            default="standard",
            tooltip="detailed = HD textures, extreme = 8K Ultra textures.",
        ),
    ]
    if include_image_alignment:
        inputs.extend(
            [
                IO.Combo.Input(
                    "texture_alignment",
                    options=["original_image", "geometry"],
                    default="original_image",
                    tooltip="Prioritize visual fidelity to the source image, or alignment to the mesh geometry.",
                ),
                IO.Combo.Input(
                    "orientation",
                    options=["default", "align_image"],
                    default="default",
                    tooltip="Rotate the output to match the source image. Only applies when textured.",
                ),
            ]
        )
    inputs.append(IO.Int.Input("texture_seed", default=42, min=0, max=SEED_MAX, advanced=True))
    return inputs


def _build_p1_output_mode(*, include_image_alignment: bool) -> IO.DynamicCombo.Input:
    return IO.DynamicCombo.Input(
        "output_mode",
        options=[
            IO.DynamicCombo.Option("Geometry only", []),
            IO.DynamicCombo.Option("Textured", _p1_textured_inputs(include_image_alignment=include_image_alignment)),
        ],
        tooltip='"Geometry only" returns an untextured mesh. "Textured" adds color/PBR maps.',
    )


def _p1_common_inputs() -> list:
    """Inputs shared by all P1 nodes (placed after output_mode)."""
    return [
        IO.Int.Input(
            "face_limit",
            default=-1,
            min=-1,
            max=20000,
            optional=True,
            advanced=True,
            tooltip="Target face count, 48-20000. -1 lets Tripo pick adaptively.",
        ),
        IO.Int.Input("model_seed", default=42, min=0, max=SEED_MAX, optional=True, advanced=True),
        IO.Boolean.Input(
            "auto_size",
            default=False,
            optional=True,
            advanced=True,
            tooltip="Scale the output to approximate real-world meters.",
        ),
        IO.Boolean.Input(
            "export_uv",
            default=True,
            optional=True,
            advanced=True,
            tooltip="UV unwrap during generation. Turn off for faster geometry-only runs.",
        ),
        IO.Boolean.Input(
            "compress_geometry",
            default=False,
            optional=True,
            advanced=True,
            tooltip="Apply meshopt geometry compression (EXT_meshopt_compression). Smaller files, "
            "but ComfyUI's 3D preview cannot display them; decompress before editing.",
        ),
    ]


class TripoP1TextToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoP1TextToModelNode",
            display_name="Tripo P1: Text to Model",
            category="partner/3d/Tripo",
            description="Tripo P1 text-to-3D. Optimized for low-poly, game-ready meshes with stable topology.",
            inputs=[
                IO.String.Input("prompt", multiline=True, tooltip="Up to 1024 characters."),
                IO.String.Input("negative_prompt", multiline=True, optional=True, tooltip="Up to 255 characters."),
                _build_p1_output_mode(include_image_alignment=False),
                IO.Int.Input("image_seed", default=42, min=0, max=SEED_MAX, optional=True, advanced=True),
                *_p1_common_inputs(),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MODEL_TASK_ID").Output(display_name="model task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoP1ImageToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoP1ImageToModelNode",
            display_name="Tripo P1: Image to Model",
            category="partner/3d/Tripo",
            description="Tripo P1 image-to-3D. Optimized for low-poly, game-ready meshes.",
            inputs=[
                IO.Image.Input("image"),
                _build_p1_output_mode(include_image_alignment=True),
                IO.Boolean.Input(
                    "enable_image_autofix",
                    default=False,
                    optional=True,
                    advanced=True,
                    tooltip="Pre-process the input image for better generation quality.",
                ),
                *_p1_common_inputs(),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MODEL_TASK_ID").Output(display_name="model task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoP1MultiviewToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoP1MultiviewToModelNode",
            display_name="Tripo P1: Multiview to Model",
            category="partner/3d/Tripo",
            description="Tripo P1 multiview-to-3D from 2-4 reference images in [front, left, back, right] order. "
            "Front is required; any combination of the other three may be omitted.",
            inputs=[
                IO.Image.Input("image", tooltip="Front view (0°). Required."),
                IO.Image.Input(
                    "image_left",
                    optional=True,
                    tooltip="Left view (90°), i.e. the subject's left side.",
                ),
                IO.Image.Input("image_back", optional=True, tooltip="Back view (180°)."),
                IO.Image.Input(
                    "image_right",
                    optional=True,
                    tooltip="Right view (270°), i.e. the subject's right side.",
                ),
                _build_p1_output_mode(include_image_alignment=True),
                *_p1_common_inputs(),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MODEL_TASK_ID").Output(display_name="model task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def p_series_model_input(source: str) -> IO.DynamicCombo.Input:
    inputs: list = []
    if source == "text":
        inputs += [
            IO.String.Input("prompt", multiline=True, tooltip="Up to 1024 characters."),
            IO.String.Input("negative_prompt", multiline=True, default="", optional=True, tooltip="Up to 255 characters."),
        ]
    elif source == "image":
        inputs.append(IO.Image.Input("image"))
    else:
        inputs += [
            IO.Image.Input("image", tooltip="Front view (0°). Required."),
            IO.Image.Input("image_left", optional=True, tooltip="Left view (90°), i.e. the subject's left side."),
            IO.Image.Input("image_back", optional=True, tooltip="Back view (180°)."),
            IO.Image.Input("image_right", optional=True, tooltip="Right view (270°), i.e. the subject's right side."),
        ]
    inputs += [
        IO.Boolean.Input(
            "quad",
            default=False,
            tooltip="Quad-dominant mesh, returned as FBX on the FBX output. "
            "Off returns a triangle mesh as GLB on the GLB output.",
        ),
        IO.Int.Input(
            "face_limit",
            default=-1,
            min=-1,
            max=50000,
            tooltip="Target face count: 48-50,000, or 48-25,000 with quad. -1 lets Tripo choose. "
            "Tripo treats it as a target, so the result can exceed it.",
        ),
        IO.Combo.Input(
            "texture",
            options=["standard", "detailed", "extreme", "none"],
            default="standard",
            tooltip="Base color texture resolution: standard 2K, detailed 4K, extreme 8K. "
            "none returns an untextured mesh.",
        ),
        IO.Boolean.Input(
            "pbr",
            default=True,
            tooltip="Metallic, roughness and normal maps in addition to the base color. Ignored when texture is none.",
        ),
        IO.Int.Input(
            "model_seed",
            default=42,
            min=0,
            max=SEED_MAX,
            control_after_generate=True,
            tooltip="Seed for the geometry.",
        ),
    ]
    if source == "text":
        inputs.append(
            IO.Int.Input(
                "image_seed",
                default=42,
                min=0,
                max=SEED_MAX,
                advanced=True,
                tooltip="Seed for the image Tripo draws from the prompt before modeling.",
            )
        )
    else:
        inputs += [
            IO.Combo.Input(
                "texture_alignment",
                options=["original_image", "geometry"],
                default="original_image",
                advanced=True,
                tooltip="Match the colors of the input image, or fit the textures to the generated geometry. "
                "Ignored when texture is none.",
            ),
            IO.Combo.Input(
                "orientation",
                options=["default", "align_image"],
                default="default",
                advanced=True,
                tooltip="align_image rotates the model to the viewpoint of the input image. Ignored when texture is none.",
            ),
        ]
    if source == "image":
        inputs.append(
            IO.Boolean.Input(
                "enable_image_autofix",
                default=False,
                advanced=True,
                tooltip="Let Tripo enhance a low-resolution or low-quality image before modeling.",
            )
        )
    inputs += [
        IO.Int.Input(
            "texture_seed",
            default=42,
            min=0,
            max=SEED_MAX,
            advanced=True,
            tooltip="Seed for the textures. Ignored when texture is none.",
        ),
        IO.Boolean.Input(
            "auto_size",
            default=False,
            advanced=True,
            tooltip="Scale the model to its real-world size in meters through its scene transform. "
            "Ignored when texture is none.",
        ),
        IO.Boolean.Input(
            "export_uv",
            default=True,
            advanced=True,
            tooltip="UV unwrap an untextured mesh. Off returns it without texture coordinates. "
            "Textured meshes are always unwrapped.",
        ),
        IO.Boolean.Input(
            "compress_geometry",
            default=False,
            advanced=True,
            tooltip="Meshopt geometry compression (EXT_meshopt_compression): much smaller files, "
            "but ComfyUI's 3D preview cannot display them. Ignored for quad meshes.",
        ),
    ]
    return IO.DynamicCombo.Input(
        "model",
        options=[IO.DynamicCombo.Option("P2", inputs)],
        tooltip="Tripo P-series model.",
    )


class TripoPSeriesTextToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoPSeriesTextToModelNode",
            display_name="Tripo P2: Text to Model",
            category="partner/3d/Tripo",
            description="Generates a low-poly 3D model with clean topology from a text prompt, "
            "as a triangle mesh (GLB) or a quad-dominant mesh (FBX).",
            search_aliases=["tripo p2", "quad mesh", "low poly"],
            inputs=[p_series_model_input("text")],
            outputs=model_outputs(legacy=False),
            hidden=[*hidden_inputs(), IO.Hidden.dynprompt],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoPSeriesImageToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoPSeriesImageToModelNode",
            display_name="Tripo P2: Image to Model",
            category="partner/3d/Tripo",
            description="Generates a low-poly 3D model with clean topology from an image, "
            "as a triangle mesh (GLB) or a quad-dominant mesh (FBX).",
            search_aliases=["tripo p2", "quad mesh", "low poly"],
            inputs=[p_series_model_input("image")],
            outputs=model_outputs(legacy=False),
            hidden=[*hidden_inputs(), IO.Hidden.dynprompt],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoPSeriesMultiviewToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TripoPSeriesMultiviewToModelNode",
            display_name="Tripo P2: Multiview to Model",
            category="partner/3d/Tripo",
            description="Generates a low-poly 3D model with clean topology from a front view plus one to three of the "
            "left, back and right views, as a triangle mesh (GLB) or a quad-dominant mesh (FBX).",
            search_aliases=["tripo p2", "quad mesh", "low poly"],
            inputs=[p_series_model_input("multiview")],
            outputs=model_outputs(legacy=False),
            hidden=[*hidden_inputs(), IO.Hidden.dynprompt],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TripoExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            TripoTextToModelNode,
            TripoTextToModelNodeV2,
            TripoImageToModelNode,
            TripoImageToModelNodeV2,
            TripoMultiviewToModelNode,
            TripoP1TextToModelNode,
            TripoP1ImageToModelNode,
            TripoP1MultiviewToModelNode,
            TripoPSeriesTextToModelNode,
            TripoPSeriesImageToModelNode,
            TripoPSeriesMultiviewToModelNode,
            TripoImportModelNode,
            TripoImageToMultiviewNode,
            TripoEditMultiviewNode,
            TripoTextureNode,
            TripoTextureNodeV2,
            TripoRigCheckNode,
            TripoRigNode,
            TripoRetargetNode,
            TripoSegmentNode,
            TripoMeshCompleteNode,
            TripoRetopologyNode,
            TripoSmartUVNode,
            TripoSmartSegmentNode,
            TripoConversionNode,
        ]


async def comfy_entrypoint() -> TripoExtension:
    return TripoExtension()
