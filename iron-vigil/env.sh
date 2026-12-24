# Tool locations on the build machine; override before sourcing if yours differ.
_S=${TOOLS:-/tmp/claude-0/s/690573811639/scratchpad}
export ANDROID_HOME=${ANDROID_HOME:-$_S/sdk} GODOT_CPP=${GODOT_CPP:-/home/user/godotengine/godot-cpp}
export B=$_S/blender/blender-5.2.6-linux-x64/blender GD=$_S/gd/godot IV=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd) W=${IVWORK:-$_S/iv}
export DISPLAY=${DISPLAY:-:99} VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
export W; mkdir -p "$W"
