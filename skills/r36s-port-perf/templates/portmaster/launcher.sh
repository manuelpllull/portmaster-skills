#!/bin/bash
# Template: native aarch64 port that needs the player's game files (rtr: false). Replace PORTDIR, BINARY
# and the check file. Keep it this short. Save with LF line endings; commit as 644.

XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}

if [ -d "/opt/system/Tools/PortMaster/" ]; then
  controlfolder="/opt/system/Tools/PortMaster"
elif [ -d "/opt/tools/PortMaster/" ]; then
  controlfolder="/opt/tools/PortMaster"
elif [ -d "$XDG_DATA_HOME/PortMaster/" ]; then
  controlfolder="$XDG_DATA_HOME/PortMaster"
else
  controlfolder="/roms/ports/PortMaster"
fi

source $controlfolder/control.txt
[ -f "${controlfolder}/mod_${CFW_NAME}.txt" ] && source "${controlfolder}/mod_${CFW_NAME}.txt"
get_controls

GAMEDIR=/$directory/ports/PORTDIR
CONFDIR="$GAMEDIR/conf/"

cd $GAMEDIR
> "$GAMEDIR/log.txt" && exec > >(tee "$GAMEDIR/log.txt") 2>&1

if [ ! -f "$GAMEDIR/gamedata/CHECKFILE" ]; then
  pm_message "Copy your game files into ports/PORTDIR/gamedata (see the README)."
  sleep 5
  pm_finish
  exit 1
fi

mkdir -p "$CONFDIR"
bind_directories ~/.PORTDIR "$CONFDIR"     # only if the game writes to $HOME; delete otherwise

export LD_LIBRARY_PATH="$GAMEDIR/libs.${DEVICE_ARCH}:$LD_LIBRARY_PATH"
export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"
chmod +x "$GAMEDIR/BINARY.${DEVICE_ARCH}"

$GPTOKEYB "BINARY.${DEVICE_ARCH}" &        # add -c "./PORTDIR.gptk" only if the game needs keys
pm_platform_helper "$GAMEDIR/BINARY.${DEVICE_ARCH}"
./BINARY.${DEVICE_ARCH}

pm_finish
