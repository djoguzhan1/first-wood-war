using UnityEngine;

public abstract class GlobalEventsExt : MonoBehaviourExt
{
	public delegate void OnPrefsUpdateEventHandler();

	public delegate void OnLoadEventHandler();

	public delegate void OnFirstLoadEventHandler();

	public delegate void OnLateLoadEventHandler();

	public delegate void OnLoadBeginEventHandler();

	public delegate void OnLevelEndEventHandler();

	public delegate void OnLoadMenuFirstEventHandler();

	public delegate void OnLoadMenuEventHandler();

	public delegate void OnLoadMenuAfterEventHandler();

	public delegate void OnLoadMenuAfterLastEventHandler();

	public delegate void OnUpgradesUnitSelectEventHandler();

	public delegate void OnAchievementMakeEventHandler(string key);

	public delegate void OnUnitBuildEventHandler(int playerId, Component unitCommon);

	public delegate void OnUnitDieEventHandler(int ownerId, int killerId, Component unitCommon);

	public delegate void OnVillageAddEventHandler();

	public delegate void OnUnitMenuUnlockEventHandler();

	public delegate void OnSkillMenuUpEventHandler();

	public delegate void OnCameraRotationEventHandler();

	public delegate void OnNetworkSolutionLoadEventHandler();

	public delegate void OnInternetStateChangeEventHandler(bool state);

	public static event OnPrefsUpdateEventHandler OnSetKey;

	public static event OnLoadEventHandler OnLoad;

	public static event OnFirstLoadEventHandler OnFirstLoad;

	public static event OnLateLoadEventHandler OnLateLoad;

	public static event OnLoadBeginEventHandler OnLoadBegin;

	public static event OnLevelEndEventHandler OnLevelEnd;

	public static event OnLoadMenuFirstEventHandler OnLoadMenuFirst;

	public static event OnLoadMenuEventHandler OnLoadMenu;

	public static event OnLoadMenuAfterEventHandler OnLoadMenuAfter;

	public static event OnLoadMenuAfterLastEventHandler OnLoadMenuAfterLast;

	public static event OnUpgradesUnitSelectEventHandler OnUpgradesUnitSelect;

	public static event OnAchievementMakeEventHandler OnAchievementMake;

	public static event OnUnitBuildEventHandler OnUnitBuild;

	public static event OnUnitDieEventHandler OnUnitDie;

	public static event OnVillageAddEventHandler OnVillageAdd;

	public static event OnUnitMenuUnlockEventHandler OnUnitMenuUnlock;

	public static event OnSkillMenuUpEventHandler OnSkillMenuUp;

	public static event OnCameraRotationEventHandler OnCameraRotation;

	public static event OnNetworkSolutionLoadEventHandler OnNetworkSolutionLoad;

	public static event OnInternetStateChangeEventHandler OnInternetStateChange;

	public static void OnSetKeyEvent()
	{
		if (GlobalEventsExt.OnSetKey != null)
		{
			GlobalEventsExt.OnSetKey();
		}
	}

	public static void OnLoadEvent()
	{
		if (GlobalEventsExt.OnLoad != null)
		{
			GlobalEventsExt.OnLoad();
		}
	}

	public static void OnFirstLoadEvent()
	{
		if (GlobalEventsExt.OnFirstLoad != null)
		{
			GlobalEventsExt.OnFirstLoad();
		}
	}

	public static void OnLateLoadEvent()
	{
		if (GlobalEventsExt.OnLateLoad != null)
		{
			GlobalEventsExt.OnLateLoad();
		}
	}

	public static void OnLoadBeginEvent()
	{
		if (GlobalEventsExt.OnLoadBegin != null)
		{
			GlobalEventsExt.OnLoadBegin();
		}
	}

	public static void OnLevelEndEvent()
	{
		if (GlobalEventsExt.OnLevelEnd != null)
		{
			GlobalEventsExt.OnLevelEnd();
		}
	}

	public static void OnLoadMenuFirstEvent()
	{
		if (GlobalEventsExt.OnLoadMenuFirst != null)
		{
			GlobalEventsExt.OnLoadMenuFirst();
		}
	}

	public static void OnLoadMenuEvent()
	{
		if (GlobalEventsExt.OnLoadMenu != null)
		{
			GlobalEventsExt.OnLoadMenu();
		}
	}

	public static void OnLoadMenuAfterEvent()
	{
		if (GlobalEventsExt.OnLoadMenuAfter != null)
		{
			GlobalEventsExt.OnLoadMenuAfter();
		}
	}

	public static void OnLoadMenuAfterLastEvent()
	{
		if (GlobalEventsExt.OnLoadMenuAfterLast != null)
		{
			GlobalEventsExt.OnLoadMenuAfterLast();
		}
	}

	public static void OnUpgradesUnitSelectEvent()
	{
		if (GlobalEventsExt.OnUpgradesUnitSelect != null)
		{
			GlobalEventsExt.OnUpgradesUnitSelect();
		}
	}

	public static void OnAchievementMakeEvent(string key)
	{
		if (GlobalEventsExt.OnAchievementMake != null)
		{
			GlobalEventsExt.OnAchievementMake(key);
		}
	}

	public static void OnUnitBuildEvent(int playerId, Component unitCommon)
	{
		if (GlobalEventsExt.OnUnitBuild != null)
		{
			GlobalEventsExt.OnUnitBuild(playerId, unitCommon);
		}
	}

	public static void OnUnitDieEvent(int ownerId, int killerId, Component unitCommon)
	{
		if (GlobalEventsExt.OnUnitDie != null)
		{
			GlobalEventsExt.OnUnitDie(ownerId, killerId, unitCommon);
		}
	}

	public static void OnVillageAddEvent()
	{
		if (GlobalEventsExt.OnVillageAdd != null)
		{
			GlobalEventsExt.OnVillageAdd();
		}
	}

	public static void OnUnitMenuUnlockEvent()
	{
		if (GlobalEventsExt.OnUnitMenuUnlock != null)
		{
			GlobalEventsExt.OnUnitMenuUnlock();
		}
	}

	public static void OnSkillMenuUpEvent()
	{
		if (GlobalEventsExt.OnSkillMenuUp != null)
		{
			GlobalEventsExt.OnSkillMenuUp();
		}
	}

	public static void OnCameraRotationEvent()
	{
		if (GlobalEventsExt.OnCameraRotation != null)
		{
			GlobalEventsExt.OnCameraRotation();
		}
	}

	public static void OnNetworkSolutionLoadEvent()
	{
		if (GlobalEventsExt.OnNetworkSolutionLoad != null)
		{
			GlobalEventsExt.OnNetworkSolutionLoad();
		}
	}

	public static void OnInternetStateChangeEvent(bool state)
	{
		if (GlobalEventsExt.OnInternetStateChange != null)
		{
			GlobalEventsExt.OnInternetStateChange(state);
		}
	}
}
