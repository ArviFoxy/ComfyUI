from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


def relief_bend_inputs() -> list[IO.Input]:
    return [
        IO.Combo.Input(
            "bend_axis",
            options=["xz", "yz"],
            tooltip="xz curls the left and right edges, yz the top and bottom edges.",
        ),
        IO.Float.Input(
            "bend_angle",
            default=60.0,
            min=1.0,
            max=360.0,
            step=1.0,
            tooltip="Arc the bend spans in degrees; 360 closes the relief into a cylinder.",
        ),
    ]


class MeshyTextToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyTextToModelNode",
            display_name="Meshy: Text to Model",
            category="partner/3d/Meshy",
            inputs=[
                IO.Combo.Input("model", options=["meshy-7.5", "meshy-7.1", "meshy-7", "meshy-6", "latest"]),
                IO.String.Input("prompt", multiline=True, default=""),
                IO.Combo.Input("style", options=["realistic"]),
                IO.DynamicCombo.Input(
                    "should_remesh",
                    options=[
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Combo.Input("topology", options=["triangle", "quad"]),
                                IO.Int.Input(
                                    "target_polycount",
                                    default=300000,
                                    min=100,
                                    max=300000,
                                    display_mode=IO.NumberDisplay.number,
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option("false", []),
                    ],
                    tooltip="When set to false, returns an unprocessed triangular mesh.",
                ),
                IO.Combo.Input("symmetry_mode", options=["auto", "on", "off"], advanced=True),
                IO.Combo.Input(
                    "pose_mode",
                    options=["", "A-pose", "T-pose"],
                    tooltip="Specify the pose mode for the generated model.",
                    advanced=True,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Boolean.Input(
                    "ultra_mode",
                    default=False,
                    tooltip="Run an extra refinement pass for higher-fidelity geometry with finer surface detail.",
                ),
                IO.Combo.Input(
                    "ultra_resolution",
                    options=["2k", "4k"],
                    tooltip="Resolution of the ultra pass: 2k runs it at 2048³, 4k at 4096³ for the finest "
                    "surface detail. 4k requires meshy-7.5, meshy-7.1 or latest. Used only when ultra_mode is enabled.",
                    optional=True,
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyRefineNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyRefineNode",
            display_name="Meshy: Refine Draft Model",
            category="partner/3d/Meshy",
            description="Refine a previously created draft model.",
            inputs=[
                IO.Combo.Input("model", options=["meshy-7.5", "meshy-7.1", "meshy-7", "meshy-6", "latest"]),
                IO.Custom("MESHY_TASK_ID,STRING").Input("meshy_task_id"),
                IO.Boolean.Input(
                    "enable_pbr",
                    default=False,
                    tooltip="Generate PBR Maps (metallic, roughness, normal) in addition to the base color.",
                    advanced=True,
                ),
                IO.String.Input(
                    "texture_prompt",
                    default="",
                    multiline=True,
                    tooltip="Provide a text prompt to guide the texturing process. "
                    "Maximum 600 characters. Cannot be used at the same time as 'texture_image'.",
                ),
                IO.Image.Input(
                    "texture_image",
                    tooltip="Only one of 'texture_image' or 'texture_prompt' may be used at the same time.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "texture_resolution",
                    options=["2k", "4k", "8k"],
                    tooltip="Base color texture resolution. Higher resolutions capture more surface detail.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyImageToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyImageToModelNode",
            display_name="Meshy: Image to Model",
            category="partner/3d/Meshy",
            inputs=[
                IO.Combo.Input("model", options=["meshy-7.5", "meshy-7.1", "meshy-7", "meshy-6", "latest"]),
                IO.Image.Input("image"),
                IO.DynamicCombo.Input(
                    "should_remesh",
                    options=[
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Combo.Input("topology", options=["triangle", "quad"]),
                                IO.Int.Input(
                                    "target_polycount",
                                    default=300000,
                                    min=100,
                                    max=300000,
                                    display_mode=IO.NumberDisplay.number,
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option("false", []),
                    ],
                    tooltip="When set to false, returns an unprocessed triangular mesh.",
                ),
                IO.Combo.Input("symmetry_mode", options=["auto", "on", "off"]),
                IO.DynamicCombo.Input(
                    "should_texture",
                    options=[
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input(
                                    "enable_pbr",
                                    default=False,
                                    tooltip="Generate PBR Maps (metallic, roughness, normal) "
                                    "in addition to the base color.",
                                ),
                                IO.String.Input(
                                    "texture_prompt",
                                    default="",
                                    multiline=True,
                                    tooltip="Provide a text prompt to guide the texturing process. "
                                    "Maximum 600 characters. Cannot be used at the same time as 'texture_image'.",
                                ),
                                IO.Image.Input(
                                    "texture_image",
                                    tooltip="Only one of 'texture_image' or 'texture_prompt' "
                                    "may be used at the same time.",
                                    optional=True,
                                ),
                                IO.Combo.Input(
                                    "texture_resolution",
                                    options=["2k", "4k", "8k"],
                                    tooltip="Base color texture resolution. "
                                    "Higher resolutions capture more surface detail.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option("false", []),
                    ],
                    tooltip="Determines whether textures are generated. "
                    "Setting it to false skips the texture phase and returns a mesh without textures.",
                ),
                IO.Combo.Input(
                    "pose_mode",
                    options=["", "A-pose", "T-pose"],
                    tooltip="Specify the pose mode for the generated model.",
                    advanced=True,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Boolean.Input(
                    "ultra_mode",
                    default=False,
                    tooltip="Run an extra refinement pass for higher-fidelity geometry with finer surface detail.",
                ),
                IO.Combo.Input(
                    "ultra_resolution",
                    options=["2k", "4k"],
                    tooltip="Resolution of the ultra pass: 2k runs it at 2048³, 4k at 4096³ for the finest "
                    "surface detail. 4k requires meshy-7.5, meshy-7.1 or latest. Used only when ultra_mode is enabled.",
                    optional=True,
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyMultiImageToModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyMultiImageToModelNode",
            display_name="Meshy: Multi-Image to Model",
            category="partner/3d/Meshy",
            inputs=[
                IO.Combo.Input("model", options=["meshy-7.5", "meshy-7.1", "meshy-7", "meshy-6", "latest"]),
                IO.Autogrow.Input(
                    "images",
                    template=IO.Autogrow.TemplatePrefix(IO.Image.Input("image"), prefix="image", min=2, max=4),
                ),
                IO.DynamicCombo.Input(
                    "should_remesh",
                    options=[
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Combo.Input("topology", options=["triangle", "quad"]),
                                IO.Int.Input(
                                    "target_polycount",
                                    default=300000,
                                    min=100,
                                    max=300000,
                                    display_mode=IO.NumberDisplay.number,
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option("false", []),
                    ],
                    tooltip="When set to false, returns an unprocessed triangular mesh.",
                ),
                IO.Combo.Input("symmetry_mode", options=["auto", "on", "off"], advanced=True),
                IO.DynamicCombo.Input(
                    "should_texture",
                    options=[
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input(
                                    "enable_pbr",
                                    default=False,
                                    tooltip="Generate PBR Maps (metallic, roughness, normal) "
                                    "in addition to the base color.",
                                ),
                                IO.String.Input(
                                    "texture_prompt",
                                    default="",
                                    multiline=True,
                                    tooltip="Provide a text prompt to guide the texturing process. "
                                    "Maximum 600 characters. Cannot be used at the same time as 'texture_image'.",
                                ),
                                IO.Image.Input(
                                    "texture_image",
                                    tooltip="Only one of 'texture_image' or 'texture_prompt' "
                                    "may be used at the same time.",
                                    optional=True,
                                ),
                                IO.Combo.Input(
                                    "texture_resolution",
                                    options=["2k", "4k", "8k"],
                                    tooltip="Base color texture resolution. "
                                    "Higher resolutions capture more surface detail.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option("false", []),
                    ],
                    tooltip="Determines whether textures are generated. "
                    "Setting it to false skips the texture phase and returns a mesh without textures.",
                ),
                IO.Combo.Input(
                    "pose_mode",
                    options=["", "A-pose", "T-pose"],
                    tooltip="Specify the pose mode for the generated model.",
                    advanced=True,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Boolean.Input(
                    "ultra_mode",
                    default=False,
                    tooltip="Run an extra refinement pass for higher-fidelity geometry with finer surface detail.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "ultra_resolution",
                    options=["2k", "4k"],
                    tooltip="Resolution of the ultra pass: 2k runs it at 2048³, 4k at 4096³ for the finest "
                    "surface detail. 4k requires meshy-7.5 or latest. Used only when ultra_mode is enabled.",
                    optional=True,
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyTextToModelSmartTopologyNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyTextToModelSmartTopologyNode",
            display_name="Meshy: Text to Model (Smart Topology)",
            category="partner/3d/Meshy",
            description="Generate a game-ready triangle mesh directly at a target face count.",
            search_aliases=["meshy t2.5", "low poly"],
            inputs=[
                IO.Combo.Input("model", options=["meshy-t2.5"]),
                IO.String.Input("prompt", multiline=True, default=""),
                IO.Int.Input(
                    "target_polycount",
                    default=15000,
                    min=100,
                    max=30000,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="Approximate number of triangles in the generated mesh.",
                ),
                IO.Combo.Input("pose_mode", options=["", "A-pose", "T-pose"], advanced=True),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
            ],
            outputs=[
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyImageToModelSmartTopologyNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyImageToModelSmartTopologyNode",
            display_name="Meshy: Image to Model (Smart Topology)",
            category="partner/3d/Meshy",
            description="Generate a game-ready triangle mesh directly at a target face count.",
            search_aliases=["meshy t2.5", "low poly"],
            inputs=[
                IO.Combo.Input("model", options=["meshy-t2.5"]),
                IO.Image.Input("image"),
                IO.Int.Input(
                    "target_polycount",
                    default=15000,
                    min=100,
                    max=30000,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="Approximate number of triangles in the generated mesh.",
                ),
                IO.DynamicCombo.Input(
                    "should_texture",
                    options=[
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input(
                                    "enable_pbr",
                                    default=False,
                                    tooltip="Generate PBR Maps (metallic, roughness, normal) "
                                    "in addition to the base color.",
                                ),
                                IO.String.Input(
                                    "texture_prompt",
                                    default="",
                                    multiline=True,
                                    tooltip="Provide a text prompt to guide the texturing process. "
                                    "Maximum 800 characters. Cannot be used at the same time as 'texture_image'.",
                                ),
                                IO.Image.Input(
                                    "texture_image",
                                    tooltip="Only one of 'texture_image' or 'texture_prompt' "
                                    "may be used at the same time.",
                                    optional=True,
                                ),
                                IO.Combo.Input("texture_resolution", options=["2k", "4k", "8k"]),
                            ],
                        ),
                        IO.DynamicCombo.Option("false", []),
                    ],
                ),
                IO.Combo.Input("pose_mode", options=["", "A-pose", "T-pose"], advanced=True),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
            ],
            outputs=[
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyRigModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyRigModelNode",
            display_name="Meshy: Rig Model",
            category="partner/3d/Meshy",
            description="Provides a rigged character in standard formats. "
            "Auto-rigging is currently not suitable for untextured meshes, non-humanoid assets, "
            "or humanoid assets with unclear limb and body structure.",
            inputs=[
                IO.Custom("MESHY_TASK_ID,STRING").Input("meshy_task_id"),
                IO.Float.Input(
                    "height_meters",
                    min=0.1,
                    max=15.0,
                    default=1.7,
                    tooltip="The approximate height of the character model in meters. "
                    "This aids in scaling and rigging accuracy.",
                ),
                IO.Image.Input(
                    "texture_image",
                    tooltip="The model's UV-unwrapped base color texture image.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "animation_type",
                    options=["biped", "quadruped"],
                    optional=True,
                    tooltip="biped for a humanoid, quadruped for a four-legged animal. Rigging Check tells which one fits.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MESHY_RIGGED_TASK_ID,STRING").Output(display_name="rig_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyAnimateModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyAnimateModelNode",
            display_name="Meshy: Animate Model",
            category="partner/3d/Meshy",
            description="Apply a specific animation action to a previously rigged character.",
            inputs=[
                IO.Custom("MESHY_RIGGED_TASK_ID,STRING").Input("rig_task_id"),
                IO.Int.Input(
                    "action_id",
                    default=0,
                    min=0,
                    max=696,
                    tooltip="Visit https://docs.meshy.ai/en/api/animation-library for a list of available values.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyTextureNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyTextureNode",
            display_name="Meshy: Texture Model",
            category="partner/3d/Meshy",
            inputs=[
                IO.Combo.Input("model", options=["meshy-7", "meshy-6", "latest"]),
                IO.Custom("MESHY_TASK_ID,STRING").Input("meshy_task_id"),
                IO.Boolean.Input(
                    "enable_original_uv",
                    default=True,
                    tooltip="Use the original UV of the model instead of generating new UVs. "
                    "When enabled, Meshy preserves existing textures from the uploaded model. "
                    "If the model has no original UV, the quality of the output might not be as good.",
                    advanced=True,
                ),
                IO.Boolean.Input("pbr", default=False, advanced=True),
                IO.String.Input(
                    "text_style_prompt",
                    default="",
                    multiline=True,
                    tooltip="Describe your desired texture style of the object using text. Maximum 600 characters."
                    "Maximum 600 characters. Cannot be used at the same time as 'image_style'.",
                ),
                IO.Image.Input(
                    "image_style",
                    optional=True,
                    tooltip="A 2d image to guide the texturing process. "
                    "Can not be used at the same time with 'text_style_prompt'.",
                ),
                IO.Combo.Input(
                    "texture_resolution",
                    options=["2k", "4k", "8k"],
                    tooltip="Base color texture resolution. Higher resolutions capture more surface detail.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyTextureMultiViewNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyTextureMultiViewNode",
            display_name="Meshy: Texture Model (Multi-View)",
            category="partner/3d/Meshy",
            description="Texture a previously created model using 1 to 4 reference views of the same object.",
            inputs=[
                IO.Combo.Input("model", options=["meshy-7"]),
                IO.Custom("MESHY_TASK_ID,STRING").Input("meshy_task_id"),
                IO.Autogrow.Input(
                    "multiview_images",
                    template=IO.Autogrow.TemplatePrefix(IO.Image.Input("image"), prefix="image", min=1, max=4),
                    tooltip="Reference views of the same object. The first image is the primary (front) view; "
                    "the order of the remaining views does not matter.",
                ),
                IO.Boolean.Input(
                    "enable_original_uv",
                    default=True,
                    tooltip="Use the original UV of the model instead of generating new UVs. "
                    "When enabled, Meshy preserves existing textures from the uploaded model. "
                    "If the model has no original UV, the quality of the output might not be as good.",
                    advanced=True,
                ),
                IO.Boolean.Input("pbr", default=False, advanced=True),
                IO.Combo.Input(
                    "texture_resolution",
                    options=["2k", "4k", "8k"],
                    tooltip="Base color texture resolution. Higher resolutions capture more surface detail.",
                ),
            ],
            outputs=[
                IO.String.Output(display_name="model_file"),  # for backward compatibility only
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyTextureN1Node(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyTextureN1Node",
            display_name="Meshy: Texture Model (N1)",
            category="partner/3d/Meshy",
            description="Texture a previously created model with Meshy N1 from 1 to 4 reference views of the same object.",
            search_aliases=["meshy n1"],
            inputs=[
                IO.Combo.Input("model", options=["meshy-n1"]),
                IO.Custom("MESHY_TASK_ID,STRING").Input("meshy_task_id"),
                IO.Image.Input(
                    "front_view",
                    tooltip="The view Meshy treats as the front. One image textures the front and leaves the back "
                    "plain; add back and side views in extra_views for a faithful back.",
                ),
                IO.Autogrow.Input(
                    "extra_views",
                    template=IO.Autogrow.TemplatePrefix(IO.Image.Input("view"), prefix="view", min=0, max=3),
                    optional=True,
                    tooltip="Further views of the same object, in any order. Together with front_view at most 4 images.",
                ),
                IO.Boolean.Input(
                    "enable_original_uv",
                    default=True,
                    tooltip="Use the original UV of the model instead of generating new UVs. "
                    "When enabled, Meshy preserves existing textures from the uploaded model. "
                    "If the model has no original UV, the quality of the output might not be as good.",
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DFBX.Output(display_name="FBX"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyImageToReliefNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyImageToReliefNode",
            display_name="Meshy: Image to Relief",
            category="partner/3d/Meshy",
            description="Turn a photo into a bas-relief model and a 16-bit depth map for 3D printing, laser engraving "
            "and CNC carving. Only the connected outputs are generated and downloaded; with no model output "
            "connected the task returns just the depth map.",
            search_aliases=["bas-relief", "depth map", "emboss"],
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip="Dark artwork on a light background is raised. Transparency is dropped before upload, "
                    "so flatten a transparent logo onto a white background first.",
                ),
                IO.DynamicCombo.Input(
                    "relief_type",
                    options=[
                        IO.DynamicCombo.Option(
                            "low",
                            [IO.Float.Input("carving_depth_mm", default=3.0, min=0.1, max=60.0, step=0.1)],
                        ),
                        IO.DynamicCombo.Option(
                            "high",
                            [IO.Float.Input("carving_depth_mm", default=6.0, min=0.1, max=60.0, step=0.1)],
                        ),
                    ],
                    tooltip="low: shallow carving for laser engraving, CNC and plaques. "
                    "high: deeper carving for 3D-printed pieces.",
                ),
                IO.Float.Input(
                    "size_mm",
                    default=60.0,
                    min=20.0,
                    max=250.0,
                    step=1.0,
                    tooltip="Length of the photo's longer side on the model, measured flat before any bend.",
                ),
                IO.Combo.Input(
                    "carving_mode",
                    options=["emboss", "engrave"],
                    tooltip="emboss raises the nearer parts of the photo, engrave cuts them in.",
                ),
                IO.DynamicCombo.Input(
                    "base",
                    options=[
                        IO.DynamicCombo.Option(
                            "plate",
                            [IO.Float.Input("base_thickness_mm", default=1.0, min=0.1, max=10.0, step=0.1)],
                        ),
                        IO.DynamicCombo.Option(
                            "none",
                            [
                                IO.Float.Input(
                                    "removal_threshold",
                                    default=0.01,
                                    min=0.01,
                                    max=1.0,
                                    step=0.01,
                                    tooltip="Depth below which the background is cut away, on the 0 to 1 depth map. "
                                    "0.3 keeps a bust whole; 0.8 breaks it into fragments.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="none cuts the background away and builds no plate.",
                ),
                IO.DynamicCombo.Input(
                    "bend",
                    options=[
                        IO.DynamicCombo.Option("off", []),
                        IO.DynamicCombo.Option("convex", relief_bend_inputs()),
                        IO.DynamicCombo.Option("concave", relief_bend_inputs()),
                    ],
                    tooltip="convex bulges the front outward, concave curves it inward.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless "
                    "of seed. Change it to request an output that was connected after the last run.",
                ),
                IO.Int.Input(
                    "mesh_resolution",
                    default=1024,
                    min=512,
                    max=2048,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="Mesh points along the photo's longer side. At 1024 the GLB is about 50 MB and the STL "
                    "about 105 MB, at 2048 about 200 MB and 420 MB; a bend doubles them.",
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "color_mapping",
                    default=False,
                    tooltip="Color the GLB, OBJ, FBX and USDZ files with the photo. STL and 3MF stay white.",
                    advanced=True,
                ),
            ],
            outputs=[
                IO.File3DGLB.Output(display_name="GLB"),
                IO.File3DSTL.Output(display_name="STL"),
                IO.File3DOBJ.Output(display_name="OBJ"),
                IO.File3DFBX.Output(display_name="FBX"),
                IO.File3DUSDZ.Output(display_name="USDZ"),
                IO.File3DAny.Output(display_name="3MF"),
                IO.Image.Output(
                    display_name="depth_map",
                    tooltip="Depth map with the full 16-bit range; Save Image (Advanced) writes it as a 16-bit PNG.",
                ),
                IO.Image.Output(display_name="preview"),
            ],
            hidden=[
                IO.Hidden.unique_id,
                IO.Hidden.dynprompt,
            ],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyEditModelNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyEditModelNode",
            display_name="Meshy: Edit Model",
            category="partner/3d/Meshy",
            description="Reshape an untextured Meshy model from a one-sentence prompt. "
            "The result is a new untextured high-poly GLB.",
            search_aliases=["meshy model edit", "meshy edit"],
            inputs=[
                IO.Custom("MESHY_TASK_ID,STRING").Input(
                    "meshy_task_id",
                    optional=True,
                    tooltip="Task id of an untextured Meshy model: Text to Model, Image or Multi-Image to Model with "
                    "texture off, or an earlier edit. Textured, Smart Topology and low-poly models are refused. "
                    "Link either this or model_3d.",
                ),
                IO.MultiType.Input(
                    IO.File3DGLB.Input(
                        "model_3d",
                        optional=True,
                        tooltip="An untextured, watertight GLB file to edit instead of a task id; Meshy refuses textured "
                        "files and files with holes. Link either this or meshy_task_id.",
                    ),
                    types=[IO.File3DAny],
                ),
                IO.Autogrow.Input(
                    "reference_images",
                    template=IO.Autogrow.TemplatePrefix(IO.Image.Input("image"), prefix="image", min=0, max=5),
                    optional=True,
                    tooltip="Up to 5 images showing what the change should look like.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    tooltip="One sentence describing a change of shape: add, remove, enlarge or reshape a part. "
                    "The whole model may change. For colour or material use Texture Model.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Not sent to Meshy. Change it to run the edit again with the same inputs.",
                ),
            ],
            outputs=[
                IO.Custom("MESHY_TASK_ID,STRING").Output(display_name="meshy_task_id"),
                IO.File3DGLB.Output(
                    display_name="GLB",
                    tooltip="Untextured high-poly GLB. Texture Model takes it as is; it is above the rigging limit, "
                    "so Rig Model refuses it.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyRiggingCheckNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MeshyRiggingCheckNode",
            display_name="Meshy: Rigging Check",
            category="partner/3d/Meshy",
            description="Ask Meshy whether a finished model can be rigged and animated, and which animation type fits, "
            "before running Rig Model.",
            search_aliases=["meshy rig check", "meshy riggable"],
            inputs=[
                IO.Custom("MESHY_TASK_ID,STRING").Input(
                    "meshy_task_id",
                    tooltip="Task id of a finished Meshy model: Text, Image or Multi-Image to Model, Texture Model or "
                    "Edit Model output.",
                ),
            ],
            outputs=[
                IO.Boolean.Output(display_name="riggable"),
                IO.Boolean.Output(
                    display_name="animatable", tooltip="Whether Animate Model can animate the model once it is rigged."
                ),
                IO.String.Output(
                    display_name="animation_type",
                    tooltip="biped, quadruped or other. Set animation_type on Rig Model to quadruped when it says so.",
                ),
                IO.String.Output(
                    display_name="reasons",
                    tooltip="Why the model cannot be rigged or animated, one reason per line. Empty when it can.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MeshyExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            MeshyTextToModelNode,
            MeshyRefineNode,
            MeshyImageToModelNode,
            MeshyMultiImageToModelNode,
            MeshyTextToModelSmartTopologyNode,
            MeshyImageToModelSmartTopologyNode,
            MeshyRigModelNode,
            MeshyAnimateModelNode,
            MeshyTextureNode,
            MeshyTextureMultiViewNode,
            MeshyTextureN1Node,
            MeshyImageToReliefNode,
            MeshyEditModelNode,
            MeshyRiggingCheckNode,
        ]


async def comfy_entrypoint() -> MeshyExtension:
    return MeshyExtension()
