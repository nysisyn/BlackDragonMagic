-- The combat log's damage lines, written in the manner of Baldur's Gate 3:
--   Minsc takes 10 Acid damage from Nysi.
-- only the type is coloured, and the two names keep the colour of their owner.
-- The engine puts its lines in the table combatLog, in its own words; each new
-- one is rewritten here, just before it is drawn. Its other lines keep their
-- words, but share the same two rules: the name in its owner's colour (the
-- engine leaves some beige: saving throws, resistances), and the text, where it
-- was the engine's ordinary beige, in the white of the damage lines. Texts of
-- another colour (what the characters say) are left as they are.
-- (BlackDragonMagic, extras/bdm-negative-energy; the words between at signs
-- are filled in at installation, the engine's from the game's own dialog.tlk.)

local WHITE, BEIGE = "ffffff", "bed7d7"     -- colours are written blue-green-red, as in the log
local KIND = {                              -- name, colour
	physB = { "@K_CRUSHING@", "b4c4c4" }, physP = { "@K_PIERCING@", "b4c4c4" },
	physS = { "@K_SLASHING@", "b4c4c4" }, physN = { "@K_NONLETHAL@", "b4c4c4" },
	fire = { "@K_FIRE@", "1a6fff" }, cold = { "@K_COLD@", "f5bd48" },
	lightning = { "@K_LIGHTNING@", "ff946a" }, acid = { "@K_ACID@", "1edcc6" },
	poison = { "@K_POISON@", "18d05b" }, force = { "@K_FORCE@", "6262eb" },
	radiant = { "@K_RADIANT@", "3eccf2" }, necrotic = { "@K_NECROTIC@", "9cd63e" },
}
-- The engine's names of the types, as they stand in its lines
local ENGINE = {}
for _, r in ipairs({
	{ [==[@T_FIRE@]==], "fire" }, { [==[@T_PIERCING@]==], "physP" }, { [==[@T_SLASHING@]==], "physS" },
	{ [==[@T_CRUSHING@]==], "physB" }, { [==[@T_MISSILE@]==], "physP" }, { [==[@T_ELECTRICITY@]==], "lightning" },
	{ [==[@T_COLD@]==], "cold" }, { [==[@T_MAGIC@]==], "force" }, { [==[@T_ACID@]==], "acid" },
	{ [==[@T_POISON@]==], "poison" }, { [==[@T_MAGICFIRE@]==], "fire" }, { [==[@T_MAGICCOLD@]==], "cold" },
	{ [==[@T_NONLETHAL@]==], "physN" },
}) do ENGINE[r[1]:lower()] = r[2] end
-- DMGTYPE.IDS
local BYFLAG = {
	[0] = "physB", [0x10000] = "acid", [0x20000] = "cold", [0x40000] = "lightning", [0x80000] = "fire",
	[0x100000] = "physP", [0x200000] = "poison", [0x400000] = "force", [0x800000] = "physP",
	[0x1000000] = "physS", [0x2000000] = "fire", [0x4000000] = "cold", [0x8000000] = "physN",
	[0x20000000] = "radiant", [0x40000000] = "necrotic",
}

-- The colour the engine gives a name in the log: by the creature's major colour
local MAJOR =
  "7b71744f7da26abced41a0d32f89f1aebbbf8da2a247a0855071a9376caa75a1b89aa6f8a2b8f1d7dbf3abacbca7bd9e" ..
  "80bdcbd3c293c1a0945e7ee170947dc8c7c77e9ec78093bc54c5db00fcff94aef3bdaaaab7acac8c8a87b4b1b1d5c885" ..
  "7fdd187a73d701b133018bff38a3a5398b988b9dbd7e93be67a9d74c83c0b7cadd88aab69c75d28e5bc16174f53345d9" ..
  "53a8ed388ddf00faff0cbad478c0945ca977199149a8d331799624fcdd85c3803cd0aeb7c0a1aacdbed9a9a1b8e6e6e6" ..
  "cfcfcfababab8484843cb2f2ffea867fedba7077d8ffe3c3b7b1b160bb0fffffff8484840000ff00ff00fa0000c6c6c8" ..
  "059fe42692baff8c1c78696d5776b9406a9c088b67315e8b6a44ba7769d51c74883962863766924856674a5f94366389" ..
  "915c498179685a85901367a3626f7c4152b28d887a516240824f7bc9beb4878ba4575c699691c2526ec0988d8d4c73c7" ..
  "71887d898caa3d689779e0fdda4a86b13c6a9241647d3a56c8a026a1711de46c40e54911d57c59bd512a5765d72637ba" ..
  "65b6fa1586ed07c159803fec8223ba00d2a400a07dc0bfbe666666a5e2ff87b9d2ffb3f3d595caffe3bed6bd9fb8c2ff" ..
  "9aa2d5a2ffd286d2ab21d5eee7db2251dbbca94ee7d68fb5bdcde4d5c8ddb7cbea97afe398b9ebb9d0f37385bb667b94" ..
  "3a4a74b6c8f09cc2e85687ae3c5f87ccbdd2b2a4cbcec1d18ab1bdcb967dbfb5b6b6c4d568c9e499b1b4acccd8a6ba9f" ..
  "a7a294b4b19c8aae96bc9dab90799bc498ab6558507a6659917f748868727466888077797d78837fada765444a707c6e" ..
  "9bb39774835daa7ad11b2ccaab812f47286f2121977f7b62bcbc9e6db39fb5a59797b5a85e475e8a8481878f8846cae6" ..
  "6fc3d98eaaae3c6fc945abe4ada7a4999d8f94eaffb6ebfa5eedfbe9e0d8ead2c5d1e6cc53503e59cebeffffff94c3b9" ..
  "75e1e194dce39db2ba5e7cbe76b2bb483e9647a7abd9bfab9aa2a46596c76373b08f83837482783b4351445e977ba7c6" ..
  "679bc577a1b27aa8b8686db575726abbb6a4a4bba98895d6a3acaeadaaa967c5e654a2883294895c9cae565b5f626261"
local known = {}          -- name -> colour, from the creatures themselves
local seen = {}           -- the same, from the engine's lines
local untyped = {}        -- "name|amount" -> type, for the engine's lines that do not say it

local function nameOf(sprite)
	local ok, name = pcall(function() return sprite:getName() end)
	return ok and type(name) == "string" and name ~= "" and name or nil
end

local function colourOf(sprite)
	local ok, c = pcall(function()
		local i = tonumber(sprite.m_baseStats.m_colors:get(2)) % 256
		return MAJOR:sub(i * 6 + 1, i * 6 + 6)
	end)
	return ok and c and #c == 6 and c or nil
end

local function learn(sprite)
	local name = sprite and nameOf(sprite)
	if not name then return nil end
	known[name] = colourOf(sprite) or known[name]
	return name, known[name] or seen[name]
end

local function party()                      -- its clothes can be dyed: looked at again each time
	if not EEex_Sprite_GetInPortrait then return end
	for i = 0, 5 do
		local ok, sprite = pcall(EEex_Sprite_GetInPortrait, i)
		if ok and sprite then learn(sprite) end
	end
end

local function paint(text, colour) return "^0xff" .. colour .. text .. "^-" end

-- The line itself. `more`: what was resisted or added, already worded
local function compose(who, whoColour, amount, kind, by, byColour, more)
	local text = kind and "@L_TYPED@" or "@L_PLAIN@"
	if by then text = text .. "@L_FROM@" end
	if more then text = text .. more end
	text = text .. "."
	local out, run, colour = paint(who, whoColour), "", WHITE
	local function put(piece, c)                -- pieces of one colour go together
		if c ~= colour then
			if run ~= "" then out = out .. paint(run, colour) end
			run, colour = "", c
		end
		run = run .. piece
	end
	local at = 1
	while true do
		local a, b, token = text:find("<(%u+)>", at)
		local piece = text:sub(at, (a or 0) - 1)
		if piece ~= "" then put(piece, WHITE) end
		if not a then break end
		if token == "N" then
			put(tostring(amount), WHITE)
		elseif token == "TYPE" then
			put(kind[1], kind[2])
		else
			put(by, byColour or WHITE)
		end
		at = b + 1
	end
	return out .. paint(run, colour)
end

-- The engine's sentences, turned into patterns: { pattern, order of what it holds }
local function sentence(text, more)
	local order, pattern, at = {}, "^", 1
	while true do
		local a, b, token = text:find("<(%u+)>", at)
		pattern = pattern .. text:sub(at, (a or 0) - 1):gsub("%p", "%%%0")
		if not a then break end
		order[#order + 1] = token
		pattern = pattern .. ((token == "AMOUNT" or token == "RESISTED") and "(%d+)" or "(.-)")
		at = b + 1
	end
	return { pattern .. "$", order, more }
end
local SENTENCES = {
	sentence([==[@S_RESISTED@]==], "@L_RESISTED@"),
	sentence([==[@S_BONUS@]==], "@L_BONUS@"),
	sentence([==[@S_FROM@]==]),
}
local TAKEN = "^" .. ([==[@S_TAKEN@]==]):gsub("%p", "%%%0") .. " %((%d+)%)$"

-- A line of the log, rewritten; nil for any other line
function NYLOG_Rewrite(line)
	if type(line) ~= "string" then return nil end
	local start, colour, who, tint, rest = line:match("^(%s*)%^0x%x%x(%x%x%x%x%x%x)([^%^]+)%^%-: ?%^0x%x%x(%x%x%x%x%x%x)(.*)$")
	if not colour then return nil end
	if colour == BEIGE then colour = known[who] or seen[who] or BEIGE else seen[who] = colour end
	local body = rest:match("^(.-)%^%-%s*$") or rest
	for _, s in ipairs(SENTENCES) do
		local found = { body:match(s[1]) }
		if #found == #s[2] and #found > 0 then
			local v = {}
			for i, token in ipairs(s[2]) do v[token] = found[i] end
			local kind = v.TYPE and ENGINE[v.TYPE:lower()]
			if v.AMOUNT and kind then
				local more = s[3] and v.RESISTED and s[3]:gsub("#", v.RESISTED) or nil
				return compose(who, colour, v.AMOUNT, KIND[kind], v.DAMAGER, v.DAMAGER and (known[v.DAMAGER] or seen[v.DAMAGER]), more)
			end
		end
	end
	local amount = body:match(TAKEN)
	if amount then return compose(who, colour, amount, KIND[untyped[who .. "|" .. amount]]) end
	-- (": Death" stays in one piece: Infinity UI++'s bestiary reads it)
	if tint == BEIGE then return start .. paint(who, colour) .. "^0xff" .. WHITE .. ": " .. rest end
	return start .. paint(who, colour) .. ": ^0xff" .. tint .. rest
end

-- Morpheus Tweaks' Radiant and Necrotic damage, whose script writes its own line
function NYLOG_Energy(kind, target, lost, sourceID)
	local who, colour = learn(target)
	local by, byColour
	if sourceID and sourceID ~= -1 and sourceID ~= target.m_id and EEex_GameObject_Get then
		local ok, source = pcall(EEex_GameObject_Get, sourceID)
		if ok and source then by, byColour = learn(source) end
	end
	Infinity_DisplayString(compose(who or "?", colour or WHITE, lost, KIND[kind == 1 and "radiant" or "necrotic"], by, byColour))
end

-- Looks at the end of the log each time it has changed
local lastCount, lastText, lastBut1 = 0, nil, nil
function NYLOG_Scan()
	local log = combatLog
	if type(log) ~= "table" then return end
	local count = #log
	if count == lastCount and log[count] == lastText and log[count - 1] == lastBut1 then return end
	party()
	for i = math.max(1, count - 60), count do
		local old = log[i]
		local new = NYLOG_Rewrite(old)
		if new then
			log[i] = new
			if rgBestiaryLogLastText == old then rgBestiaryLogLastText = new end      -- Infinity UI++ follows the log too
		end
	end
	lastCount, lastText, lastBut1 = count, log[count], log[count - 1]
end
local function scan() pcall(NYLOG_Scan) end

if EEex_Sprite_AddLoadedListener then
	pcall(EEex_Sprite_AddLoadedListener, function(sprite) pcall(learn, sprite) end)
end

-- Who struck, and of what type: before the engine writes its line
if IEX_Sprite_AddDamageListener then
	pcall(IEX_Sprite_AddDamageListener, function(c)
		pcall(function()
			local who = learn(c.target)
			if c.source then learn(c.source) end
			if who then untyped[who .. "|" .. tostring(c.damage)] = BYFLAG[c.damageType] end
		end)
	end)
end

-- When to look: as the log is about to be drawn, and at each tick of the game
if EEex_Menu_AddMainFileLoadedListener and EEex_Menu_AddBeforeUIItemRenderListener then
	EEex_Menu_AddMainFileLoadedListener(function()
		for _, name in ipairs({ "worldMessageBox", "rgworldMessageBox", "rgWorldMessageBoxUnlocked" }) do
			local before = EEex_Menu_BeforeUIItemRenderListeners and EEex_Menu_BeforeUIItemRenderListeners[name]
			pcall(EEex_Menu_AddBeforeUIItemRenderListener, name, function(item)
				scan()
				if type(before) == "function" then return before(item) end
			end)
		end
	end)
end
if IEX_AddListener then
	IEX_AddListener("EngineTickDone", scan)
elseif EEex_Opcode_AddListsResolvedListener then
	EEex_Opcode_AddListsResolvedListener(scan)
end
