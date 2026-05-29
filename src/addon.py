import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

geometry = api.Geometry(
    "my_model",
    api.FormatVersion.v1_12_0
)
root_b = api.Bone("root")
geometry.add_bone(root_b)

bone_b = api.Bone("cube", root_b)
geometry.add_bone(bone_b)

cube = api.Cube()
bone_b.add_cube(cube)

geometry.build(twisted)

twisted.build()
