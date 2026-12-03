--!strict
--[[
	DUO DINO SANCTUARY — Cozy Dino Animation Test Panel (Client)
	Uses modern 2026 Roblox UI Styling (StyleSheet / StyleRule / StyleLink + CollectionService tags)
	and binds to Workspace.Baby_TRex_Gardener live Attributes for real-time feedback.
]]

local AnimationClipProvider = game:GetService("AnimationClipProvider")
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local DinoAnimationsConfig = require(ReplicatedStorage:WaitForChild("DinoAnimationsConfig"))

-- Pre-register local Studio KeyframeSequence clips on Client so hash IDs match Server playback 1:1
local clipsFolder = ReplicatedStorage:FindFirstChild("DinoAnimClips")
if clipsFolder then
	for _, child in ipairs(clipsFolder:GetChildren()) do
		if child:IsA("KeyframeSequence") then
			pcall(function()
				AnimationClipProvider:RegisterAnimationClip(child)
			end)
		end
	end
end

local localPlayer = Players.LocalPlayer
local playerGui = localPlayer:WaitForChild("PlayerGui")
local remotesFolder = ReplicatedStorage:WaitForChild("DinoRemotes")
local testAnimRemote = remotesFolder:WaitForChild("TestAnimAction") :: RemoteEvent

local dinoModel = Workspace:WaitForChild("Baby_TRex_Gardener", 15)
if not dinoModel or not dinoModel:IsA("Model") then
	warn("[DinoAnimTestPanel] Workspace.Baby_TRex_Gardener not found.")
	return
end

local connections: { RBXScriptConnection } = {}

local function trackConn(conn: RBXScriptConnection)
	table.insert(connections, conn)
end

-- Build 2026 Roblox UI StyleSheet (Cozy Neo-Stud Palette!)
local function createStyleSheet(): StyleSheet
	local sheet = Instance.new("StyleSheet")
	sheet.Name = "DinoTestPanelStyle"

	-- Cozy color & layout tokens
	sheet:SetAttribute("CreamBg", Color3.fromHex("FAF4E6"))
	sheet:SetAttribute("CardInner", Color3.fromHex("F2E8D2"))
	sheet:SetAttribute("SageHeader", Color3.fromHex("4E8B60"))
	sheet:SetAttribute("SageBtn", Color3.fromHex("6AA878"))
	sheet:SetAttribute("SageHover", Color3.fromHex("7BBC89"))
	sheet:SetAttribute("SagePress", Color3.fromHex("497D56"))
	sheet:SetAttribute("ActiveCoral", Color3.fromHex("E06D53"))
	sheet:SetAttribute("ActiveCoralHover", Color3.fromHex("EC7F66"))
	sheet:SetAttribute("LockedBg", Color3.fromHex("D9D2C5"))
	sheet:SetAttribute("CtrlBg", Color3.fromHex("E8DFC8"))
	sheet:SetAttribute("CtrlHover", Color3.fromHex("F1E9D6"))
	sheet:SetAttribute("CtrlActive", Color3.fromHex("E8B84B"))
	sheet:SetAttribute("StopBg", Color3.fromHex("C95B5B"))
	sheet:SetAttribute("StopHover", Color3.fromHex("DA6E6E"))
	sheet:SetAttribute("Espresso", Color3.fromHex("3B2B23"))
	sheet:SetAttribute("MutedText", Color3.fromHex("7E7366"))
	sheet:SetAttribute("WhiteText", Color3.fromHex("FFFDF8"))
	sheet:SetAttribute("StrokeBrown", Color3.fromHex("5C4636"))
	sheet:SetAttribute("RadiusCard", UDim.new(0, 14))
	sheet:SetAttribute("RadiusBtn", UDim.new(0, 9))
	sheet:SetAttribute("RadiusPill", UDim.new(0, 8))

	local function addRule(parent: Instance, selector: string, props: { [string]: any }): StyleRule
		local r = Instance.new("StyleRule")
		r.Selector = selector
		r:SetProperties(props)
		r.Parent = parent
		return r
	end

	-- Main Card
	local cardRule = addRule(sheet, ".DinoCard", {
		BackgroundColor3 = "$CreamBg",
		BorderSizePixel = 0,
	})
	addRule(cardRule, "::UICorner", { CornerRadius = "$RadiusCard" })
	addRule(cardRule, "::UIStroke", { Color = "$StrokeBrown", Thickness = 2.5 })

	-- Header bar
	local headerRule = addRule(sheet, ".DinoHeader", {
		BackgroundColor3 = "$SageHeader",
		BorderSizePixel = 0,
	})
	addRule(headerRule, "::UICorner", { CornerRadius = "$RadiusBtn" })

	-- Status Pill
	local statusRule = addRule(sheet, ".StatusPill", {
		BackgroundColor3 = "$CardInner",
		TextColor3 = "$Espresso",
		Font = Enum.Font.FredokaOne,
		TextSize = 14,
		BorderSizePixel = 0,
	})
	addRule(statusRule, "::UICorner", { CornerRadius = "$RadiusPill" })
	addRule(statusRule, "::UIStroke", { Color = "$StrokeBrown", Thickness = 1.5, Transparency = 0.45 })

	-- Animation Button (Ready)
	local animBtnRule = addRule(sheet, ".AnimBtn", {
		BackgroundColor3 = "$SageBtn",
		TextColor3 = "$WhiteText",
		Font = Enum.Font.FredokaOne,
		TextSize = 15,
		BorderSizePixel = 0,
		AutoButtonColor = false,
	})
	addRule(animBtnRule, "::UICorner", { CornerRadius = "$RadiusBtn" })
	addRule(animBtnRule, "::UIStroke", { Color = "$StrokeBrown", Thickness = 1.5 })
	addRule(sheet, ".AnimBtn:Hover", { BackgroundColor3 = "$SageHover" })
	addRule(sheet, ".AnimBtn:Press", { BackgroundColor3 = "$SagePress" })

	-- Animation Button (Currently Playing)
	local animActiveRule = addRule(sheet, ".AnimBtnActive", {
		BackgroundColor3 = "$ActiveCoral",
		TextColor3 = "$WhiteText",
		Font = Enum.Font.FredokaOne,
		TextSize = 15,
		BorderSizePixel = 0,
		AutoButtonColor = false,
	})
	addRule(animActiveRule, "::UICorner", { CornerRadius = "$RadiusBtn" })
	addRule(animActiveRule, "::UIStroke", { Color = "$Espresso", Thickness = 2.2 })
	addRule(sheet, ".AnimBtnActive:Hover", { BackgroundColor3 = "$ActiveCoralHover" })

	-- Animation Button (Not Uploaded Yet)
	local animLockedRule = addRule(sheet, ".AnimBtnLocked", {
		BackgroundColor3 = "$LockedBg",
		TextColor3 = "$MutedText",
		Font = Enum.Font.GothamMedium,
		TextSize = 13,
		BorderSizePixel = 0,
		AutoButtonColor = false,
	})
	addRule(animLockedRule, "::UICorner", { CornerRadius = "$RadiusBtn" })
	addRule(animLockedRule, "::UIStroke", { Color = "$MutedText", Thickness = 1.0, Transparency = 0.5 })

	-- Control / Speed Button (Off)
	local ctrlRule = addRule(sheet, ".CtrlBtn", {
		BackgroundColor3 = "$CtrlBg",
		TextColor3 = "$Espresso",
		Font = Enum.Font.FredokaOne,
		TextSize = 13,
		BorderSizePixel = 0,
		AutoButtonColor = false,
	})
	addRule(ctrlRule, "::UICorner", { CornerRadius = "$RadiusBtn" })
	addRule(ctrlRule, "::UIStroke", { Color = "$StrokeBrown", Thickness = 1.4 })
	addRule(sheet, ".CtrlBtn:Hover", { BackgroundColor3 = "$CtrlHover" })

	-- Control / Speed Button (On)
	local ctrlActiveRule = addRule(sheet, ".CtrlBtnActive", {
		BackgroundColor3 = "$CtrlActive",
		TextColor3 = "$Espresso",
		Font = Enum.Font.FredokaOne,
		TextSize = 13,
		BorderSizePixel = 0,
		AutoButtonColor = false,
	})
	addRule(ctrlActiveRule, "::UICorner", { CornerRadius = "$RadiusBtn" })
	addRule(ctrlActiveRule, "::UIStroke", { Color = "$Espresso", Thickness = 1.8 })

	-- Stop Button
	local stopRule = addRule(sheet, ".StopBtn", {
		BackgroundColor3 = "$StopBg",
		TextColor3 = "$WhiteText",
		Font = Enum.Font.FredokaOne,
		TextSize = 13,
		BorderSizePixel = 0,
		AutoButtonColor = false,
	})
	addRule(stopRule, "::UICorner", { CornerRadius = "$RadiusBtn" })
	addRule(stopRule, "::UIStroke", { Color = "$Espresso", Thickness = 1.4 })
	addRule(sheet, ".StopBtn:Hover", { BackgroundColor3 = "$StopHover" })

	return sheet
end

local function setSingleTag(inst: Instance, activeTag: string, allTags: { string })
	for _, tag in ipairs(allTags) do
		if tag == activeTag then
			if not CollectionService:HasTag(inst, tag) then
				CollectionService:AddTag(inst, tag)
			end
		else
			if CollectionService:HasTag(inst, tag) then
				CollectionService:RemoveTag(inst, tag)
			end
		end
	end
end

-- Remove any stale panel first
local existingGui = playerGui:FindFirstChild("DinoAnimTestPanel")
if existingGui then
	existingGui:Destroy()
end

local screenGui = Instance.new("ScreenGui")
screenGui.Name = "DinoAnimTestPanel"
screenGui.ResetOnSpawn = false
screenGui.IgnoreGuiInset = false
screenGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local styleSheet = createStyleSheet()
styleSheet.Parent = screenGui

local styleLink = Instance.new("StyleLink")
styleLink.StyleSheet = styleSheet
styleLink.Parent = screenGui

-- Main Panel Card (anchored right-middle so the Dino stays 100% visible!)
local EXPANDED_HEIGHT = 432
local COLLAPSED_HEIGHT = 52

local panel = Instance.new("Frame")
panel.Name = "PanelCard"
panel.AnchorPoint = Vector2.new(1, 0.5)
panel.Position = UDim2.new(1, -16, 0.5, 0)
panel.Size = UDim2.fromOffset(258, EXPANDED_HEIGHT)
panel.Parent = screenGui
CollectionService:AddTag(panel, "DinoCard")

-- Header (cozy inset sage bar)
local header = Instance.new("Frame")
header.Name = "Header"
header.Position = UDim2.fromOffset(6, 6)
header.Size = UDim2.new(1, -12, 0, 40)
header.Parent = panel
CollectionService:AddTag(header, "DinoHeader")

local titleLabel = Instance.new("TextLabel")
titleLabel.Name = "Title"
titleLabel.BackgroundTransparency = 1
titleLabel.Position = UDim2.fromOffset(12, 0)
titleLabel.Size = UDim2.new(1, -52, 1, 0)
titleLabel.Font = Enum.Font.FredokaOne
titleLabel.TextSize = 18
titleLabel.TextColor3 = Color3.fromHex("FFFDF8")
titleLabel.TextXAlignment = Enum.TextXAlignment.Left
titleLabel.Text = "Dino Anim Tester"
titleLabel.Parent = header

local collapseBtn = Instance.new("TextButton")
collapseBtn.Name = "CollapseBtn"
collapseBtn.AnchorPoint = Vector2.new(1, 0.5)
collapseBtn.Position = UDim2.new(1, -8, 0.5, 0)
collapseBtn.Size = UDim2.fromOffset(28, 28)
collapseBtn.Text = "-"
collapseBtn.Parent = header
CollectionService:AddTag(collapseBtn, "CtrlBtn")

-- Body Container (hidden when collapsed)
local body = Instance.new("Frame")
body.Name = "Body"
body.BackgroundTransparency = 1
body.Position = UDim2.fromOffset(10, 52)
body.Size = UDim2.new(1, -20, 1, -60)
body.Parent = panel

local bodyLayout = Instance.new("UIListLayout")
bodyLayout.FillDirection = Enum.FillDirection.Vertical
bodyLayout.SortOrder = Enum.SortOrder.LayoutOrder
bodyLayout.Padding = UDim.new(0, 7)
bodyLayout.Parent = body

-- Status Pill
local statusLabel = Instance.new("TextLabel")
statusLabel.Name = "StatusLabel"
statusLabel.LayoutOrder = 1
statusLabel.Size = UDim2.new(1, 0, 0, 32)
statusLabel.Text = "Aktiv: Idle | Loop: AN | 1.0x"
statusLabel.Parent = body
CollectionService:AddTag(statusLabel, "StatusPill")

-- Animation Buttons
local animButtons: { [DinoAnimationsConfig.AnimationName]: TextButton } = {}
local ANIM_TAGS = { "AnimBtn", "AnimBtnActive", "AnimBtnLocked" }

for index, name in ipairs(DinoAnimationsConfig.ORDER) do
	local entry = DinoAnimationsConfig.ANIMATIONS[name]
	local btn = Instance.new("TextButton")
	btn.Name = "Btn_" .. name
	btn.LayoutOrder = 10 + index
	btn.Size = UDim2.new(1, 0, 0, 36)
	btn.Text = string.format("%s · %s", entry.shortIcon, entry.label)
	btn.Parent = body
	CollectionService:AddTag(btn, "AnimBtn")
	animButtons[name] = btn

	trackConn(btn.Activated:Connect(function()
		testAnimRemote:FireServer({
			action = "Play",
			animName = name,
		})
	end))
end

-- Controls Row: Loop + Auto-Cycle + Stop
local controlsRow = Instance.new("Frame")
controlsRow.Name = "ControlsRow"
controlsRow.LayoutOrder = 30
controlsRow.BackgroundTransparency = 1
controlsRow.Size = UDim2.new(1, 0, 0, 34)
controlsRow.Parent = body

local controlsLayout = Instance.new("UIListLayout")
controlsLayout.FillDirection = Enum.FillDirection.Horizontal
controlsLayout.SortOrder = Enum.SortOrder.LayoutOrder
controlsLayout.Padding = UDim.new(0, 6)
controlsLayout.Parent = controlsRow

local loopBtn = Instance.new("TextButton")
loopBtn.Name = "LoopBtn"
loopBtn.LayoutOrder = 1
loopBtn.Size = UDim2.new(0.37, -4, 1, 0)
loopBtn.Text = "Loop: AN"
loopBtn.Parent = controlsRow
CollectionService:AddTag(loopBtn, "CtrlBtnActive")

local autoBtn = Instance.new("TextButton")
autoBtn.Name = "AutoBtn"
autoBtn.LayoutOrder = 2
autoBtn.Size = UDim2.new(0.39, -4, 1, 0)
autoBtn.Text = "Auto: AUS"
autoBtn.Parent = controlsRow
CollectionService:AddTag(autoBtn, "CtrlBtn")

local stopBtn = Instance.new("TextButton")
stopBtn.Name = "StopBtn"
stopBtn.LayoutOrder = 3
stopBtn.Size = UDim2.new(0.24, 0, 1, 0)
stopBtn.Text = "Stop"
stopBtn.Parent = controlsRow
CollectionService:AddTag(stopBtn, "StopBtn")

-- Speed Row: 0.5x | 1.0x | 1.5x
local speedRow = Instance.new("Frame")
speedRow.Name = "SpeedRow"
speedRow.LayoutOrder = 40
speedRow.BackgroundTransparency = 1
speedRow.Size = UDim2.new(1, 0, 0, 32)
speedRow.Parent = body

local speedLayout = Instance.new("UIListLayout")
speedLayout.FillDirection = Enum.FillDirection.Horizontal
speedLayout.SortOrder = Enum.SortOrder.LayoutOrder
speedLayout.Padding = UDim.new(0, 6)
speedLayout.Parent = speedRow

local speedButtons: { { speed: number, button: TextButton } } = {}
local CTRL_TAGS = { "CtrlBtn", "CtrlBtnActive" }

for idx, preset in ipairs(DinoAnimationsConfig.SPEED_PRESETS) do
	local sBtn = Instance.new("TextButton")
	sBtn.Name = "Speed_" .. tostring(preset)
	sBtn.LayoutOrder = idx
	sBtn.Size = UDim2.new(1 / #DinoAnimationsConfig.SPEED_PRESETS, -5, 1, 0)
	sBtn.Text = string.format("%gx", preset)
	sBtn.Parent = speedRow
	CollectionService:AddTag(sBtn, if preset == 1.0 then "CtrlBtnActive" else "CtrlBtn")
	table.insert(speedButtons, { speed = preset, button = sBtn })

	trackConn(sBtn.Activated:Connect(function()
		testAnimRemote:FireServer({
			action = "SetSpeed",
			speed = preset,
		})
	end))
end

-- Footer Hint
local hintLabel = Instance.new("TextLabel")
hintLabel.Name = "HintLabel"
hintLabel.LayoutOrder = 50
hintLabel.BackgroundTransparency = 1
hintLabel.Size = UDim2.new(1, 0, 0, 26)
hintLabel.Font = Enum.Font.GothamMedium
hintLabel.TextSize = 11
hintLabel.TextColor3 = Color3.fromHex("7E7366")
hintLabel.TextWrapped = true
hintLabel.Text = "Tipp: 0.25x = Ultra-Slow-Mo zum Pruefen"
hintLabel.Parent = body

-- Parse LoadedAnims CSV into lookup table
local function getLoadedSet(): { [string]: boolean }
	local loadedSet: { [string]: boolean } = {}
	local raw = dinoModel:GetAttribute("LoadedAnims")
	if typeof(raw) == "string" and raw ~= "" then
		for token in string.gmatch(raw, "[^,]+") do
			loadedSet[token] = true
		end
	end
	return loadedSet
end

local function refreshUI()
	local current = tostring(dinoModel:GetAttribute("CurrentAnim") or "Stopped")
	local isAuto = dinoModel:GetAttribute("AutoCycle") == true
	local isLoop = dinoModel:GetAttribute("AnimLoop") == true
	local rawSpeed = dinoModel:GetAttribute("AnimSpeed")
	local speed = if typeof(rawSpeed) == "number" then rawSpeed else 1.0
	local loadedSet = getLoadedSet()

	statusLabel.Text = string.format(
		"Aktiv: %s | Loop: %s | %gx",
		current,
		if isLoop then "AN" else "AUS",
		speed
	)

	for _, name in ipairs(DinoAnimationsConfig.ORDER) do
		local entry = DinoAnimationsConfig.ANIMATIONS[name]
		local btn = animButtons[name]
		local isLoaded = loadedSet[name] == true

		if not isLoaded then
			btn.Text = string.format("%s · %s (ID fehlt)", entry.shortIcon, entry.name)
			btn.Active = false
			setSingleTag(btn, "AnimBtnLocked", ANIM_TAGS)
		elseif current == name then
			btn.Text = string.format("▶ %s · %s", entry.shortIcon, entry.label)
			btn.Active = true
			setSingleTag(btn, "AnimBtnActive", ANIM_TAGS)
		else
			btn.Text = string.format("%s · %s", entry.shortIcon, entry.label)
			btn.Active = true
			setSingleTag(btn, "AnimBtn", ANIM_TAGS)
		end
	end

	loopBtn.Text = if isLoop then "Loop: AN" else "Loop: AUS"
	setSingleTag(loopBtn, if isLoop then "CtrlBtnActive" else "CtrlBtn", CTRL_TAGS)

	autoBtn.Text = if isAuto then "Auto: AN" else "Auto: AUS"
	setSingleTag(autoBtn, if isAuto then "CtrlBtnActive" else "CtrlBtn", CTRL_TAGS)

	for _, item in ipairs(speedButtons) do
		local isMatch = math.abs(speed - item.speed) < 0.05
		setSingleTag(item.button, if isMatch then "CtrlBtnActive" else "CtrlBtn", CTRL_TAGS)
	end
end

-- Wire control button events
trackConn(loopBtn.Activated:Connect(function()
	local isLoop = dinoModel:GetAttribute("AnimLoop") == true
	testAnimRemote:FireServer({
		action = "SetLoop",
		looped = not isLoop,
	})
end))

trackConn(autoBtn.Activated:Connect(function()
	testAnimRemote:FireServer({
		action = "ToggleAuto",
	})
end))

trackConn(stopBtn.Activated:Connect(function()
	testAnimRemote:FireServer({
		action = "Stop",
	})
end))

local isCollapsed = false
trackConn(collapseBtn.Activated:Connect(function()
	isCollapsed = not isCollapsed
	body.Visible = not isCollapsed
	panel.Size = if isCollapsed then UDim2.fromOffset(258, COLLAPSED_HEIGHT) else UDim2.fromOffset(258, EXPANDED_HEIGHT)
	collapseBtn.Text = if isCollapsed then "+" else "-"
end))

-- Listen to server-replicated Attributes
for _, attrName in ipairs({ "CurrentAnim", "AutoCycle", "AnimLoop", "AnimSpeed", "LoadedAnims" }) do
	trackConn(dinoModel:GetAttributeChangedSignal(attrName):Connect(refreshUI))
end

-- Cleanup all connections if GUI is destroyed
trackConn(screenGui.Destroying:Connect(function()
	for _, conn in ipairs(connections) do
		conn:Disconnect()
	end
	table.clear(connections)
end))

screenGui.Parent = playerGui
refreshUI()
