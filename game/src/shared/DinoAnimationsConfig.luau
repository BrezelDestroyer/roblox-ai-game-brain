--!strict
--[[
	DUO DINO SANCTUARY — Shared Animation Catalog for Baby_TRex_Gardener
	Single source of truth for both Server (validation & playback) and Client (Test Panel UI).
]]

export type AnimationName = "Idle" | "Walk" | "Watering" | "Happy_Jump" | "Sleep"

export type AnimationEntry = {
	name: AnimationName,
	label: string,
	shortIcon: string,
	id: string,
	looped: boolean,
	priority: Enum.AnimationPriority,
	defaultDuration: number,
}

local DinoAnimationsConfig = {}

DinoAnimationsConfig.ORDER = {
	"Idle",
	"Walk",
	"Watering",
	"Happy_Jump",
	"Sleep",
} :: { AnimationName }

DinoAnimationsConfig.ANIMATIONS = {
	Idle = {
		name = "Idle",
		label = "Idle (Atmen)",
		shortIcon = "1",
		id = "rbxassetid://83549947039682",
		looped = true,
		priority = Enum.AnimationPriority.Idle,
		defaultDuration = 3.0,
	},
	Walk = {
		name = "Walk",
		label = "Walk (Laufen)",
		shortIcon = "2",
		-- Note: old FBX-imported ID 130161025084419 had the -90deg Studio FBX bug; Studio uses native BabyTRex_Walk clip until republished via Animation Editor -> Load -> Publish
		id = "rbxassetid://0",
		looped = true,
		priority = Enum.AnimationPriority.Movement,
		defaultDuration = 3.0,
	},
	Watering = {
		name = "Watering",
		label = "Watering (Gießen)",
		shortIcon = "3",
		-- Note: old FBX-imported ID 125725788022289 had the -90deg Studio FBX bug; Studio uses native BabyTRex_Watering clip
		id = "rbxassetid://0",
		looped = true,
		priority = Enum.AnimationPriority.Action,
		defaultDuration = 3.5,
	},
	Happy_Jump = {
		name = "Happy_Jump",
		label = "Happy Jump (Sprung)",
		shortIcon = "4",
		-- Note: old FBX-imported ID 88900313646601 had the -90deg Studio FBX bug; Studio uses native BabyTRex_Happy_Jump clip
		id = "rbxassetid://0",
		looped = false,
		priority = Enum.AnimationPriority.Action2,
		defaultDuration = 2.2,
	},
	Sleep = {
		name = "Sleep",
		label = "Sleep (Schlafen)",
		shortIcon = "5",
		-- Note: old FBX-imported ID 127057911011780 had the -90deg Studio FBX bug; Studio uses native BabyTRex_Sleep clip
		id = "rbxassetid://0",
		looped = true,
		priority = Enum.AnimationPriority.Idle,
		defaultDuration = 3.5,
	},
} :: { [AnimationName]: AnimationEntry }

DinoAnimationsConfig.SPEED_PRESETS = { 0.25, 0.5, 1.0, 1.5 }
DinoAnimationsConfig.MIN_SPEED = 0.1
DinoAnimationsConfig.MAX_SPEED = 2.5

function DinoAnimationsConfig.IsValidName(value: unknown): boolean
	if typeof(value) ~= "string" then
		return false
	end
	return DinoAnimationsConfig.ANIMATIONS[value :: AnimationName] ~= nil
end

function DinoAnimationsConfig.HasUploadedId(name: AnimationName): boolean
	local entry = DinoAnimationsConfig.ANIMATIONS[name]
	return entry ~= nil and entry.id ~= "" and entry.id ~= "rbxassetid://0"
end

return DinoAnimationsConfig
