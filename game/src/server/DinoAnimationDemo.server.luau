--!strict
--[[
	DUO DINO SANCTUARY — Quick Studio Showcase Script for Baby_TRex_Gardener
	Drop this Script inside your imported `Workspace.Baby_TRex_Gardener` Model,
	paste your 5 published Roblox Animation IDs below, and press F5 (Play)!
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DinoAnimator = require(ReplicatedStorage:WaitForChild("DinoAnimator"))

local dinoModel = script.Parent
assert(dinoModel and dinoModel:IsA("Model"), "Place this Script inside the Baby_TRex_Gardener Model!")

-- Replace the remaining 0s with your published Animation Asset IDs from Roblox Animation Editor:
local ANIMATIONS: DinoAnimator.AnimationMap = {
	Idle = {
		id = "rbxassetid://83549947039682",
		looped = true,
		priority = Enum.AnimationPriority.Idle,
	},
	Walk = {
		id = "rbxassetid://130161025084419",
		looped = true,
		priority = Enum.AnimationPriority.Movement,
	},
	Watering = {
		id = "rbxassetid://0",
		looped = true,
		priority = Enum.AnimationPriority.Action,
	},
	Happy_Jump = {
		id = "rbxassetid://0",
		looped = false,
		priority = Enum.AnimationPriority.Action2,
	},
	Sleep = {
		id = "rbxassetid://0",
		looped = true,
		priority = Enum.AnimationPriority.Idle,
	},
}

local controller = DinoAnimator.new(dinoModel, ANIMATIONS)

-- Demo cycle: plays every animation smoothly back-to-back in Playtest!
task.spawn(function()
	while dinoModel.Parent ~= nil do
		controller:Play("Idle", 0.25)
		task.wait(3.0)

		controller:Play("Walk", 0.2)
		task.wait(3.0)

		controller:Play("Watering", 0.25)
		task.wait(3.5)

		controller:Play("Happy_Jump", 0.12)
		task.wait(2.2)

		controller:Play("Sleep", 0.35)
		task.wait(3.5)
	end
end)
