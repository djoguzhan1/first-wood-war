using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
[RequireComponent(typeof(BuildingPlace))]
public class BuildOnStart : NS
{
	[Serializable]
	public enum Trigger
	{
		OnStart,
		OnCatch
	}

	public bool activated;

	public Trigger trigger;

	public BuildOnStartVariant bot;

	public BuildOnStartVariant player;

	public bool multiplayerEnabled;

	public StorageUnit multiplayer;

	public int playerId;

	private BuildingPlace buildingPlace;

	public BuildOnStart()
	{
		trigger = Trigger.OnStart;
		multiplayerEnabled = true;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLateLoad += OnLateLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
	}

	public virtual void OnLateLoad()
	{
		buildingPlace = ((BuildingPlace)GetComponent(typeof(BuildingPlace))) as BuildingPlace;
		bool num = NetworkSolutionView.onlineMode;
		if (!num)
		{
			num = NetworkSolutionView.skirmishMode;
		}
		if (num)
		{
			num = !Players.isNeutral(playerId);
		}
		if (num)
		{
			num = !buildingPlace.buildOnlyOnce;
		}
		bool flag = num;
		if (activated && !flag && trigger == Trigger.OnStart)
		{
			waitForPlayerAndBuild();
		}
	}

	public virtual void onCatch(int playerId)
	{
		if (activated && trigger == Trigger.OnCatch)
		{
			build(playerId);
		}
	}

	private void waitForPlayerAndBuild()
	{
		if (trigger != Trigger.OnCatch)
		{
			build(playerId);
		}
	}

	private void build(int playerId)
	{
		if (NetworkSolutionMain.isMe(playerId))
		{
			StorageUnit tower = getTower();
			if (!RuntimeServices.EqualityOperator(tower, null))
			{
				activated = false;
				(Players.getMain(playerId) as PlayerMain).turretBuildingObjectViewID = NSView.getViewID();
				Players.buildTurretRPC(playerId, NSTargets.AllBuffered, NS.allocateViewID(), NSView.getViewID(), tower.branch, tower.level, towerUpgrade: false);
			}
		}
	}

	private StorageUnit getTower()
	{
		return (NetworkSolutionView.skirmishMode || NetworkSolutionView.onlineMode) ? (multiplayerEnabled ? multiplayer : null) : ((!Players.isBot(playerId)) ? player.getVariant() : bot.getVariant());
	}

	public virtual void Main()
	{
	}
}
