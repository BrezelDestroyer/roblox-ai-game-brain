--!strict
--[[
	DUO DINO SANCTUARY — DinoAnimator Module
	Clean, leak-free Luau animation controller for custom rigged Blender SkinnedMesh pets.
	Works with AnimationController + Animator (no Humanoid required!).
]]

export type AnimationName = "Idle" | "Walk" | "Watering" | "Happy_Jump" | "Sleep"

export type AnimationConfig = {
	id: string,
	looped: boolean,
	priority: Enum.AnimationPriority,
	speed: number?,
}

export type AnimationMap = { [AnimationName]: AnimationConfig }

export type DinoAnimator = {
	_model: Model,
	_animator: Animator,
	_tracks: { [AnimationName]: AnimationTrack },
	_current: AnimationName?,
	_speed: number,
	_connections: { RBXScriptConnection },
	Play: (self: DinoAnimator, name: AnimationName, fadeTime: number?, restart: boolean?) -> AnimationTrack?,
	PlayOnceAndReturn: (self: DinoAnimator, actionName: AnimationName, returnTo: AnimationName, fadeTime: number?) -> (),
	StopAll: (self: DinoAnimator, fadeTime: number?) -> (),
	IsLoaded: (self: DinoAnimator, name: AnimationName) -> boolean,
	GetLoadedNames: (self: DinoAnimator) -> { AnimationName },
	SetLooped: (self: DinoAnimator, name: AnimationName, looped: boolean) -> (),
	SetSpeed: (self: DinoAnimator, speed: number) -> (),
	GetTrack: (self: DinoAnimator, name: AnimationName) -> AnimationTrack?,
	GetCurrent: (self: DinoAnimator) -> AnimationName?,
	Destroy: (self: DinoAnimator) -> (),
}

local DinoAnimator = {}
DinoAnimator.__index = DinoAnimator

local function ensureAnimator(model: Model): Animator
	local controller = model:FindFirstChildOfClass("AnimationController")
	if not controller then
		controller = Instance.new("AnimationController")
		controller.Name = "AnimationController"
		controller.Parent = model
	end

	local animator = controller:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Name = "Animator"
		animator.Parent = controller
	end

	return animator
end

function DinoAnimator.new(model: Model, animConfigs: AnimationMap): DinoAnimator
	local self = setmetatable({}, DinoAnimator) :: any
	self._model = model
	self._animator = ensureAnimator(model)
	self._tracks = {} :: { [AnimationName]: AnimationTrack }
	self._current = nil :: AnimationName?
	self._speed = 1.0
	self._connections = {} :: { RBXScriptConnection }

	for name, cfg in pairs(animConfigs) do
		if cfg.id ~= "" and cfg.id ~= "rbxassetid://0" then
			local anim = Instance.new("Animation")
			anim.Name = name
			anim.AnimationId = cfg.id

			local ok, trackOrErr = pcall(function()
				return self._animator:LoadAnimation(anim)
			end)

			if ok and trackOrErr then
				local track: AnimationTrack = trackOrErr
				track.Looped = cfg.looped
				track.Priority = cfg.priority
				if cfg.speed then
					track:AdjustSpeed(cfg.speed)
				end
				self._tracks[name] = track
			else
				warn(string.format("[DinoAnimator] Failed to load '%s' (%s): %s", name, cfg.id, tostring(trackOrErr)))
			end

			anim:Destroy()
		end
	end

	-- Auto-cleanup when the Dino model is removed from the game
	table.insert(self._connections, model.AncestryChanged:Connect(function(_, parent)
		if parent == nil then
			self:Destroy()
		end
	end))

	return self :: DinoAnimator
end

function DinoAnimator:Play(name: AnimationName, fadeTime: number?, restart: boolean?): AnimationTrack?
	local nextTrack = self._tracks[name]
	if not nextTrack then
		warn(string.format("[DinoAnimator] Animation '%s' is not loaded (check AnimationId).", name))
		return nil
	end

	local fade: number = fadeTime or 0.25

	-- Smoothly fade out previous track if switching animations
	if self._current and self._current ~= name then
		local prevTrack = self._tracks[self._current]
		if prevTrack and prevTrack.IsPlaying then
			prevTrack:Stop(fade)
		end
	end

	if restart and nextTrack.IsPlaying then
		nextTrack:Stop(0)
	end

	if not nextTrack.IsPlaying then
		nextTrack:Play(fade)
	end
	nextTrack:AdjustSpeed(self._speed)
	self._current = name
	return nextTrack
end

function DinoAnimator:PlayOnceAndReturn(actionName: AnimationName, returnTo: AnimationName, fadeTime: number?)
	local track = self:Play(actionName, fadeTime or 0.15, true)
	if not track then
		return
	end

	local conn: RBXScriptConnection? = nil
	conn = track.Stopped:Connect(function()
		if conn then
			conn:Disconnect()
		end
		if self._current == actionName then
			self:Play(returnTo, fadeTime or 0.25)
		end
	end)
	table.insert(self._connections, conn :: RBXScriptConnection)
end

function DinoAnimator:StopAll(fadeTime: number?)
	local fade: number = fadeTime or 0.2
	for _, track in pairs(self._tracks) do
		if track.IsPlaying then
			track:Stop(fade)
		end
	end
	self._current = nil
end

function DinoAnimator:IsLoaded(name: AnimationName): boolean
	return self._tracks[name] ~= nil
end

function DinoAnimator:GetLoadedNames(): { AnimationName }
	local list: { AnimationName } = {}
	for name in pairs(self._tracks) do
		table.insert(list, name)
	end
	return list
end

function DinoAnimator:SetLooped(name: AnimationName, looped: boolean)
	local track = self._tracks[name]
	if track then
		track.Looped = looped
	end
end

function DinoAnimator:SetSpeed(speed: number)
	self._speed = speed
	for _, track in pairs(self._tracks) do
		if track.IsPlaying then
			track:AdjustSpeed(speed)
		end
	end
end

function DinoAnimator:GetTrack(name: AnimationName): AnimationTrack?
	return self._tracks[name]
end

function DinoAnimator:GetCurrent(): AnimationName?
	return self._current
end

function DinoAnimator:Destroy()
	self:StopAll(0)
	for _, conn in ipairs(self._connections) do
		conn:Disconnect()
	end
	table.clear(self._connections)
	for _, track in pairs(self._tracks) do
		track:Destroy()
	end
	table.clear(self._tracks)
end

return DinoAnimator
