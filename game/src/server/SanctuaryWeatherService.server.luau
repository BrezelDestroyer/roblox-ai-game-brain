--!strict
-- DUO DINO SANCTUARY — Zero-Trust Server-Authoritative 4-Weather Lighting & Mutation Service

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local WeatherConfig = require(ReplicatedStorage:WaitForChild("SanctuaryWeatherConfig"))

local remotesFolder = ReplicatedStorage:FindFirstChild("SanctuaryRemotes")
if not remotesFolder then
	remotesFolder = Instance.new("Folder")
	remotesFolder.Name = "SanctuaryRemotes"
	remotesFolder.Parent = ReplicatedStorage
end

local setWeatherRemote = remotesFolder:FindFirstChild("SetSanctuaryWeather") :: RemoteEvent?
if not setWeatherRemote then
	local re = Instance.new("RemoteEvent")
	re.Name = "SetSanctuaryWeather"
	re.Parent = remotesFolder
	setWeatherRemote = re
end

local lastRequestByUser: { [number]: number } = {}
local RATE_LIMIT_SECONDS = 0.30
local TWEEN_INFO = TweenInfo.new(1.1, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)

local function ensureEffect<T>(className: string): T
	local existing = Lighting:FindFirstChildOfClass(className)
	if existing then
		return existing :: any
	end
	local inst = Instance.new(className)
	inst.Parent = Lighting
	return inst :: any
end

local function applyWeather(weatherId: WeatherConfig.WeatherId, instant: boolean)
	local preset = WeatherConfig.Presets[weatherId]
	if not preset then
		return
	end

	ReplicatedStorage:SetAttribute("ActiveWeather", weatherId)

	local atmo = ensureEffect("Atmosphere") :: Atmosphere
	local bloom = ensureEffect("BloomEffect") :: BloomEffect
	local cc = ensureEffect("ColorCorrectionEffect") :: ColorCorrectionEffect

	if instant then
		Lighting.ClockTime = preset.ClockTime
		Lighting.Brightness = preset.Brightness
		Lighting.ExposureCompensation = preset.ExposureCompensation
		Lighting.Ambient = preset.Ambient
		Lighting.OutdoorAmbient = preset.OutdoorAmbient
		Lighting.ColorShift_Top = preset.ColorShiftTop
		Lighting.ColorShift_Bottom = preset.ColorShiftBottom
		atmo.Density = preset.AtmoDensity
		atmo.Offset = preset.AtmoOffset
		atmo.Color = preset.AtmoColor
		atmo.Decay = preset.AtmoDecay
		atmo.Glare = preset.AtmoGlare
		atmo.Haze = preset.AtmoHaze
		bloom.Intensity = preset.BloomIntensity
		bloom.Threshold = preset.BloomThreshold
		cc.Saturation = preset.Saturation
		cc.TintColor = preset.TintColor
	else
		TweenService:Create(Lighting, TWEEN_INFO, {
			ClockTime = preset.ClockTime,
			Brightness = preset.Brightness,
			ExposureCompensation = preset.ExposureCompensation,
			Ambient = preset.Ambient,
			OutdoorAmbient = preset.OutdoorAmbient,
			ColorShift_Top = preset.ColorShiftTop,
			ColorShift_Bottom = preset.ColorShiftBottom,
		}):Play()
		TweenService:Create(atmo, TWEEN_INFO, {
			Density = preset.AtmoDensity,
			Offset = preset.AtmoOffset,
			Color = preset.AtmoColor,
			Decay = preset.AtmoDecay,
			Glare = preset.AtmoGlare,
			Haze = preset.AtmoHaze,
		}):Play()
		TweenService:Create(bloom, TWEEN_INFO, {
			Intensity = preset.BloomIntensity,
			Threshold = preset.BloomThreshold,
		}):Play()
		TweenService:Create(cc, TWEEN_INFO, {
			Saturation = preset.Saturation,
			TintColor = preset.TintColor,
		}):Play()
	end

	-- Update Hero Weather Totem Crystal Core, Accent Braziers & Cozy Lanterns!
	for _, core in ipairs(CollectionService:GetTagged("WeatherHeroCore")) do
		if core:IsA("BasePart") then
			if instant then
				core.Color = preset.CrystalColor
			else
				TweenService:Create(core, TWEEN_INFO, { Color = preset.CrystalColor }):Play()
			end
		end
	end
	for _, accent in ipairs(CollectionService:GetTagged("WeatherAccentCrystal")) do
		if accent:IsA("BasePart") then
			if instant then
				accent.Color = preset.CrystalColor
			else
				TweenService:Create(accent, TWEEN_INFO, { Color = preset.CrystalColor }):Play()
			end
		end
	end
	for _, cl in ipairs(CollectionService:GetTagged("WeatherCoreLight")) do
		if cl:IsA("PointLight") then
			if instant then
				cl.Color = preset.CrystalColor
				cl.Brightness = preset.CoreLightBrightness
			else
				TweenService:Create(cl, TWEEN_INFO, {
					Color = preset.CrystalColor,
					Brightness = preset.CoreLightBrightness,
				}):Play()
			end
		end
	end
	for _, pl in ipairs(CollectionService:GetTagged("SanctuaryLanternLight")) do
		if pl:IsA("PointLight") then
			if instant then
				pl.Brightness = preset.LanternBrightness
			else
				TweenService:Create(pl, TWEEN_INFO, { Brightness = preset.LanternBrightness }):Play()
			end
		end
	end
end

(setWeatherRemote :: RemoteEvent).OnServerEvent:Connect(function(player: Player, requestedWeather: unknown)
	-- Zero-Trust Server Validation (typeof + whitelist + per-player rate limit!)
	if typeof(requestedWeather) ~= "string" then
		return
	end
	local now = os.clock()
	local last = lastRequestByUser[player.UserId]
	if last and (now - last) < RATE_LIMIT_SECONDS then
		return
	end
	if WeatherConfig.Presets[requestedWeather :: WeatherConfig.WeatherId] == nil then
		return
	end
	lastRequestByUser[player.UserId] = now
	applyWeather(requestedWeather :: WeatherConfig.WeatherId, false)
end)

Players.PlayerRemoving:Connect(function(player: Player)
	lastRequestByUser[player.UserId] = nil
end)

-- Initialize server into SunnyMeadow Golden Hour immediately
applyWeather(WeatherConfig.DefaultWeather, true)
