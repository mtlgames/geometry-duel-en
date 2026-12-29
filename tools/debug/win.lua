-- Playtest cheat: the opposing master enters every battle with 0 HP, so ending the first turn wins it. For
-- play.py --script: unlike warp.lua it can stay loaded for a whole session and needs no debugger.
-- Once FIGHT.BIN is in memory, its load of that HP (0x800CC00C, lhu v1, -0x5532(v0)) becomes move v1, zero.
local mem = PCSX.getMemPtr()
local AT = 0xCC00C
L.on_frame(function()
  if mem[AT] == 0xCE and mem[AT + 1] == 0xAA and mem[AT + 2] == 0x43 and mem[AT + 3] == 0x94 then
    mem[AT], mem[AT + 1], mem[AT + 2], mem[AT + 3] = 0x21, 0x18, 0, 0
    L.log("WIN on")
  end
end)
