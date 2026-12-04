--!strict
-- DUO DINO SANCTUARY — Cozy 2026 UI Styling Weather Bar + Client-Side Weather Crystal Float

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local WeatherConfig = require(ReplicatedStorage:WaitForChild("SanctuaryWeatherConfig"))
local remotesFolder = ReplicatedStorage:WaitForChild("SanctuaryRemotes")
local setWeatherRemote = remotesFolder:WaitForChild("SetSanctuaryWeather") :: RemoteEvent

local localPlayer = Players.LocalPlayer
local playerGui = localPlayer:WaitForChild("PlayerGui")

-- 1) Build Cozy 2026 StyleSheet Weather Switcher Bar at Top-Center (ZERO overlap with Bottom-Right Dino Panel!)
local screenGui = Instance.new("ScreenGui")
screenGui.Name = "SanctuaryWeatherBarGui"
screenGui.ResetOnSpawn = false
screenGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local sheet = Instance.new("StyleSheet")
sheet.Name = "SanctuaryWeatherStyles"
sheet.Parent = screenGui

local function addRule(selector: string, props: { [string]: any })
	local r = Instance.new("StyleRule")
	r.Selector = selector
	r:SetProperties(props)
	r.Parent = sheet
end

addRule(".WeatherTray", {
	BackgroundColor3 = Color3.fromHex("#FAF4E6"),
	BackgroundTransparency = 0.06,
	BorderSizePixel = 0,
})
addRule(".WeatherTray UIStroke", {
	Color = Color3.fromHex("#D4B88C"),
	Thickness = 2,
})
addRule(".WeatherBtn", {
	BackgroundColor3 = Color3.fromHex("#EDE3CE"),
	TextColor3 = Color3.fromHex("#4B3321"),
	FontFace = Font.fromEnum(Enum.Font.FredokaOne),
	TextSize = 15,
	AutoButtonColor = false,
	BorderSizePixel = 0,
})
addRule(".WeatherBtn:Hover", {
	BackgroundColor3 = Color3.fromHex("#E2D2B4"),
})
addRule(".WeatherBtnActive", {
	BackgroundColor3 = Color3.fromHex("#E06D53"),
	TextColor3 = Color3.fromHex("#FFFBF2"),
	FontFace = Font.fromEnum(Enum.Font.FredokaOne),
	TextSize = 15,
	AutoButtonColor = false,
	BorderSizePixel = 0,
})
addRule(".WeatherBtnActive:Hover", {
	BackgroundColor3 = Color3.fromHex("#EB7E65"),
})

local link = Instance.new("StyleLink")
link.StyleSheet = sheet
link.Parent = screenGui

local tray = Instance.new("Frame")
tray.Name = "WeatherTray"
tray.AnchorPoint = Vector2.new(0.5, 0)
tray.Position = UDim2.new(0.5, 0, 0, 12)
tray.Size = UDim2.fromOffset(440, 44)
tray.Parent = screenGui
CollectionService:AddTag(tray, "WeatherTray")

local trayCorner = Instance.new("UICorner")
trayCorner.CornerRadius = UDim.new(0, 14)
trayCorner.Parent = tray

local trayStroke = Instance.new("UIStroke")
trayStroke.Parent = tray

local pad = Instance.new("UIPadding")
pad.PaddingLeft = UDim.new(0, 8)
pad.PaddingRight = UDim.new(0, 8)
pad.PaddingTop = UDim.new(0, 6)
pad.PaddingBottom = UDim.new(0, 6)
pad.Parent = tray

local layout = Instance.new("UIListLayout")
layout.FillDirection = Enum.FillDirection.Horizontal
layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
layout.VerticalAlignment = Enum.VerticalAlignment.Center
layout.Padding = UDim.new(0, 8)
layout.Parent = tray

local buttonsById: { [WeatherConfig.WeatherId]: TextButton } = {}

for _, weatherId in ipairs(WeatherConfig.Order) do
	local preset = WeatherConfig.Presets[weatherId]
	local btn = Instance.new("TextButton")
	btn.Name = "Btn_" .. weatherId
	btn.Size = UDim2.new(0, 98, 1, 0)
	btn.Text = preset.ShortLabel
	btn.Parent = tray
	CollectionService:AddTag(btn, "WeatherBtn")

	local bc = Instance.new("UICorner")
	bc.CornerRadius = UDim.new(0, 10)
	bc.Parent = btn

	btn.Activated:Connect(function()
		setWeatherRemote:FireServer(weatherId)
	end)

	buttonsById[weatherId] = btn
end

local function syncActiveWeatherUI()
	local active = (ReplicatedStorage:GetAttribute("ActiveWeather") or WeatherConfig.DefaultWeather) :: WeatherConfig.WeatherId
	for wid, btn in pairs(buttonsById) do
		if wid == active then
			CollectionService:RemoveTag(btn, "WeatherBtn")
			CollectionService:AddTag(btn, "WeatherBtnActive")
		else
			CollectionService:RemoveTag(btn, "WeatherBtnActive")
			CollectionService:AddTag(btn, "WeatherBtn")
		end
	end
end

ReplicatedStorage:GetAttributeChangedSignal("ActiveWeather"):Connect(syncActiveWeatherUI)
syncActiveWeatherUI()
screenGui.Parent = playerGui

-- 2) Smooth Zero-Network Client-Side Floating & Rotating Animation for Hero Weather Crystal Core!
local coreBaseCFs: { [BasePart]: CFrame } = {}
for _, core in ipairs(CollectionService:GetTagged("WeatherHeroCore")) do
	if core:IsA("BasePart") then
		coreBaseCFs[core] = core.CFrame
	end
end

local elapsed = 0
RunService.RenderStepped:Connect(function(dt: number)
	elapsed += dt
	for core, baseCF in pairs(coreBaseCFs) do
		if core.Parent then
			local bob = math.sin(elapsed * 1.8) * 0.65
			core.CFrame = baseCF * CFrame.new(0, bob, 0) * CFrame.Angles(0, elapsed * 0.75, 0)
		end
	end
end)
