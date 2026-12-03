--!strict
--[[
	DUO DINO SANCTUARY — Server-Authoritative Dino Animation Test Controller
	Lives inside Workspace.Baby_TRex_Gardener.
	Validates all Test Panel RemoteEvent requests (Zero-Trust: typeof, whitelist, NaN, range, rate-limit)
	and replicates live playback state via Model Attributes!
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local DinoAnimator = require(ReplicatedStorage:WaitForChild("DinoAnimator"))
local DinoAnimationsConfig = require(ReplicatedStorage:WaitForChild("DinoAnimationsConfig"))

local dinoModel = script.Parent
assert(dinoModel and dinoModel:IsA("Model"), "Place DinoAnimationPlayer inside Workspace.Baby_TRex_Gardener!")

-- Ensure RemoteEvent folder exists cleanly
local remotesFolder = ReplicatedStorage:FindFirstChild("DinoRemotes")
if not remotesFolder then
	remotesFolder = Instance.new("Folder")
	remotesFolder.Name = "DinoRemotes"
	remotesFolder.Parent = ReplicatedStorage
end

local testAnimRemote = remotesFolder:FindFirstChild("TestAnimAction")
if not testAnimRemote then
	local ev = Instance.new("RemoteEvent")
	ev.Name = "TestAnimAction"
	ev.Parent = remotesFolder
	testAnimRemote = ev
end
local remoteEvent = testAnimRemote :: RemoteEvent

-- Build animation map from shared catalog
local animMap: DinoAnimator.AnimationMap = {}
for _, name in ipairs(DinoAnimationsConfig.ORDER) do
	local entry = DinoAnimationsConfig.ANIMATIONS[name]
	animMap[name] = {
		id = entry.id,
		looped = entry.looped,
		priority = entry.priority,
	}
end

-- In Studio Playtest: prefer clean native Blender->Roblox KeyframeSequences (ReplicatedStorage.DinoAnimClips)
local AnimationClipProvider = game:GetService("AnimationClipProvider")
local clipsFolder = ReplicatedStorage:FindFirstChild("DinoAnimClips")
if clipsFolder then
	for _, name in ipairs(DinoAnimationsConfig.ORDER) do
		local kfs = clipsFolder:FindFirstChild("BabyTRex_" .. name)
		if kfs and kfs:IsA("KeyframeSequence") then
			local ok, tempId = pcall(function()
				return AnimationClipProvider:RegisterAnimationClip(kfs)
			end)
			if ok and typeof(tempId) == "string" then
				animMap[name].id = tempId
			else
				warn("[DinoAnimationPlayer] RegisterAnimationClip failed for " .. name .. ": " .. tostring(tempId))
			end
		end
	end
end

local controller = DinoAnimator.new(dinoModel, animMap)

-- Server-authoritative state
local autoCycleEnabled: boolean = false
local currentSpeed: number = 1.0
local currentAnim: DinoAnimationsConfig.AnimationName? = nil
local loopOverrides: { [DinoAnimationsConfig.AnimationName]: boolean } = {}
local lastActionByUser: { [number]: number } = {}
local RATE_LIMIT_SECONDS = 0.08

for _, name in ipairs(DinoAnimationsConfig.ORDER) do
	loopOverrides[name] = DinoAnimationsConfig.ANIMATIONS[name].looped
end

local function buildLoadedCsv(): string
	local loaded: { string } = {}
	for _, name in ipairs(DinoAnimationsConfig.ORDER) do
		if controller:IsLoaded(name) then
			table.insert(loaded, name)
		end
	end
	return table.concat(loaded, ",")
end

local function syncAttributes()
	dinoModel:SetAttribute("CurrentAnim", currentAnim or "Stopped")
	dinoModel:SetAttribute("AutoCycle", autoCycleEnabled)
	dinoModel:SetAttribute("AnimSpeed", currentSpeed)
	if currentAnim then
		dinoModel:SetAttribute("AnimLoop", loopOverrides[currentAnim])
	else
		dinoModel:SetAttribute("AnimLoop", false)
	end
	dinoModel:SetAttribute("LoadedAnims", buildLoadedCsv())
end

local function playAnimation(name: DinoAnimationsConfig.AnimationName, fade: number?, restart: boolean?)
	if not controller:IsLoaded(name) then
		return
	end
	local looped = loopOverrides[name]
	controller:SetLooped(name, looped)
	controller:Play(name, fade or 0.2, restart)
	currentAnim = name
	syncAttributes()
end

-- Start cleanly in Idle (manual control active by default so user can click any animation!)
if controller:IsLoaded("Idle") then
	playAnimation("Idle", 0.1, false)
else
	syncAttributes()
end

-- Zero-Trust RemoteEvent handler
local remoteConn = remoteEvent.OnServerEvent:Connect(function(player: Player, payload: unknown)
	-- Per-player debounce / rate limit
	local now = os.clock()
	local last = lastActionByUser[player.UserId]
	if last and (now - last) < RATE_LIMIT_SECONDS then
		return
	end
	lastActionByUser[player.UserId] = now

	if typeof(payload) ~= "table" then
		return
	end

	local data = payload :: { [string]: unknown }
	local action = data.action
	if typeof(action) ~= "string" then
		return
	end

	if action == "Play" then
		local animName = data.animName
		if not DinoAnimationsConfig.IsValidName(animName) then
			return
		end
		local validName = animName :: DinoAnimationsConfig.AnimationName
		if not controller:IsLoaded(validName) then
			return
		end
		autoCycleEnabled = false
		playAnimation(validName, 0.2, true)
	elseif action == "Stop" then
		autoCycleEnabled = false
		controller:StopAll(0.2)
		currentAnim = nil
		syncAttributes()
	elseif action == "ToggleAuto" then
		autoCycleEnabled = not autoCycleEnabled
		syncAttributes()
	elseif action == "SetLoop" then
		local desiredLoop = data.looped
		if typeof(desiredLoop) ~= "boolean" then
			return
		end
		if currentAnim and controller:IsLoaded(currentAnim) then
			loopOverrides[currentAnim] = desiredLoop
			controller:SetLooped(currentAnim, desiredLoop)
			-- Replay immediately if turning loop back ON after a one-shot finished
			local track = controller:GetTrack(currentAnim)
			if desiredLoop and track and not track.IsPlaying then
				controller:Play(currentAnim, 0.15, true)
			end
		end
		syncAttributes()
	elseif action == "SetSpeed" then
		local rawSpeed = data.speed
		if typeof(rawSpeed) ~= "number" then
			return
		end
		-- Reject NaN, inf, and out-of-range values
		if rawSpeed ~= rawSpeed or rawSpeed < DinoAnimationsConfig.MIN_SPEED or rawSpeed > DinoAnimationsConfig.MAX_SPEED then
			return
		end
		currentSpeed = math.round(rawSpeed * 100) / 100
		controller:SetSpeed(currentSpeed)
		syncAttributes()
	end
end)

local playerRemovingConn = Players.PlayerRemoving:Connect(function(player: Player)
	lastActionByUser[player.UserId] = nil
end)

-- Optional Auto-Cycle background loop (only advances when user toggles Auto-Cycle ON)
local cycleThread = task.spawn(function()
	local cycleIndex = 0
	while dinoModel.Parent ~= nil do
		if autoCycleEnabled then
			local loadedList: { DinoAnimationsConfig.AnimationName } = {}
			for _, name in ipairs(DinoAnimationsConfig.ORDER) do
				if controller:IsLoaded(name) then
					table.insert(loadedList, name)
				end
			end

			if #loadedList > 0 then
				cycleIndex = (cycleIndex % #loadedList) + 1
				local nextName = loadedList[cycleIndex]
				playAnimation(nextName, 0.25, true)
				local duration = DinoAnimationsConfig.ANIMATIONS[nextName].defaultDuration
				local elapsed = 0
				while elapsed < duration and autoCycleEnabled and dinoModel.Parent ~= nil do
					task.wait(0.1)
					elapsed += 0.1
				end
			else
				task.wait(0.5)
			end
		else
			task.wait(0.15)
		end
	end
end)

-- Leak-free cleanup on model removal
dinoModel.AncestryChanged:Connect(function(_, parent)
	if parent == nil then
		remoteConn:Disconnect()
		playerRemovingConn:Disconnect()
		task.cancel(cycleThread)
		controller:Destroy()
	end
end)
