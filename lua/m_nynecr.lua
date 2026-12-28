-- BlackDragonMagic: Wither and Bloom deals Necrotic damage (2026-12-28).
-- The game has no such type; NysiTweak adds it, with its own resistance, and so
-- does Morpheus Tweaks ("Radiant and Negative Energy"). The kit is installed
-- before them, so the question is asked in game: if one is there, the damage is
-- of its type, or else it is magic damage as far as the resistances go.
-- Named Necrotic in the combat log either way.
-- Opcode 402 of the sub-spells NY#SWD1 .. 3 (tpa/spells.tpa): parameter 2 is the
-- number of d6; save vs. Death for half (made here), magic resistance as before.
-- And of NY#DHX1 .. 9, a summoned creature's bond: parameter 1 is 4, the die, and no save.

local WORD, LINE = "%ny_necrotic%", "%ny_necrotic_line%"

local STATS = { NY_RESISTNECROTIC = true, MO_RESISTNEGATIVEENERGY = true }      -- NysiTweak's, Morpheus Tweaks'
local asked, resistance = false, nil
local function resistanceStat()                -- the number of its stat; nil without those mods
	if not asked then
		asked = true
		pcall(function()
			EEex_Resource_IterateUnpackedIDSEntries(EEex_Resource_LoadIDS("STATS"), function(id, line)
				if STATS[tostring(line):upper():match("^%s*(%S+)")] then resistance = id return true end
			end)
		end)
	end
	return resistance
end

function NYNECRO(effect, target)
	if effect.m_done == true or effect.m_done == 1 then return end
	effect.m_done = true
	local dice, amount = effect.m_dWFlags, 0
	local bond = effect.m_effectAmount == 4
	local side = bond and 4 or 6
	local stat = resistanceStat()
	local resisted = stat and target:getStat(stat) or 0
	if resisted >= 100 then return end
	if resisted ~= 0 then                       -- rolled here, to take the resistance off
		for i = 1, dice do amount = amount + math.random(1, side) end
		amount = math.floor(amount * (100 - resisted) / 100)
		if amount <= 0 then return end
		dice = 0
	end
	local before = target.m_baseStats.m_hitPoints
	target:applyEffect{
		effectID = 12, effectAmount = amount, numDice = dice, diceSize = dice > 0 and side or 0,
		dwFlags = stat and 0x40000000 or 0x400000,
		savingThrow = bond and 0 or 4, saveMod = 0, special = (bond and 0 or 256) + 32,        -- half on a save; the line of the log is ours
		durationType = 1,
		sourceID = effect.m_sourceId, m_sourceRes = effect.m_sourceRes:get(),
		m_sourceType = effect.m_sourceType, m_flags = 2, m_casterLevel = effect.m_casterLevel,
		m_projectileType = effect.m_projectileType, m_school = effect.m_school,
		m_slotNum = effect.m_slotNum, m_sourceFlags = effect.m_sourceFlags,
	}
	local lost = before - target.m_baseStats.m_hitPoints
	if lost <= 0 then return end
	if NYLOG_Energy then                        -- NysiTweak's combat log
		NYLOG_Energy(2, target, lost, effect.m_sourceId)
	else
		local name = target:getName()
		Infinity_DisplayString(string.format(LINE, name and name ~= "" and name or "?", lost, "^0xff9cd63e" .. WORD .. "^-"))
	end
end
