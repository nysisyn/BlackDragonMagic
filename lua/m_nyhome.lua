-- BlackDragonMagic: the beasts of the marsh and Spike Growth (2026-12-28).
-- Spike Growth (and Spike Stones) come from Icewind Dale by a mod installed after
-- this one, under a number of its own choosing: looked up in SPELL.IDS in game.
-- Opcode 402 of NY#HOME, cast once by each summoned creature on itself (its script):
-- it is given the immunity (opcode 206) to those that are there.

local NAMES = { CLERIC_SPIKE_GROWTH = true, CLERIC_SPIKE_STONES = true }
local PREFIX = { [1] = "SPPR", [2] = "SPWI", [3] = "SPIN", [4] = "SPCL" }
local found = nil
local function spikes()
	if not found then
		found = {}
		pcall(function()
			EEex_Resource_IterateUnpackedIDSEntries(EEex_Resource_LoadIDS("SPELL"), function(id, line)
				if NAMES[tostring(line):upper():match("^%s*(%S+)")] then
					local prefix = PREFIX[math.floor(id / 1000)]
					if prefix then found[#found + 1] = string.format("%s%03d", prefix, id % 1000) end
				end
			end)
		end)
	end
	return found
end

function NYHOME(effect, target)
	if effect.m_done == true or effect.m_done == 1 then return end
	effect.m_done = true
	for _, spell in ipairs(spikes()) do
		target:applyEffect{
			effectID = 206, effectAmount = -1, dwFlags = 0, res = spell, durationType = 9,
			sourceID = effect.m_sourceId, m_sourceRes = effect.m_sourceRes:get(), m_flags = 2,
		}
	end
end
