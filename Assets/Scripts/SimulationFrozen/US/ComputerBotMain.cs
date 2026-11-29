using System;
using UnityEngine;

[Serializable]
public class ComputerBotMain : MonoBehaviourExtHalf
{
	private VillageMain castle;

	public PlayerMain playerMain;

	private PlayerMain playerMainEnemy;

	private int playerId;

	public BuildingMain buildingMain;

	private bool activated;

	private bool stopped;

	private VillageMain strategyPoint;

	private bool strategyPointHigh;

	private ComputerBotArmy computerBotArmy;

	private ComputerBotFinance computerBotFinance;

	private ComputerBotTrebuchet computerBotTrebuchet;

	private ComputerBotSwitcher computerBotSwitcher;

	private ComputerBotSpecial computerBotSpecial;

	private bool checkTime;

	[NonSerialized]
	public static ComputerBotMain instance;

	private bool trebuchetEnabled;

	private bool specialEnabled;

	private float nextCheckTime;

	private Component[] pointsToBuildCols;

	public virtual void Awake()
	{
		instance = this;
	}

	public virtual void Stop()
	{
		stopped = true;
	}

	public virtual void Play()
	{
		stopped = false;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoad += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoad;
	}

	public virtual void OnLoad()
	{
		int i = 0;
		Component[] array = ((BuildingPlace[])Resources.FindObjectsOfTypeAll(typeof(BuildingPlace))) as Component[];
		for (int length = array.Length; i < length; i++)
		{
			((BuildingPlace)array[i]).computerBotMain = this;
		}
		playerMain = ((PlayerMain)GetComponent(typeof(PlayerMain))) as PlayerMain;
		playerId = playerMain.playerId;
		playerMainEnemy = Players.getMain(Players.getOtherPlayerId(playerId));
		buildingMain = Players.getBuildingMain(playerId);
		castle = ((VillageMain)playerMain.mainObject.GetComponent(typeof(VillageMain))) as VillageMain;
		computerBotArmy = ((ComputerBotArmy)GetComponent(typeof(ComputerBotArmy))) as ComputerBotArmy;
		computerBotFinance = ((ComputerBotFinance)GetComponent(typeof(ComputerBotFinance))) as ComputerBotFinance;
		computerBotTrebuchet = ((ComputerBotTrebuchet)GetComponent(typeof(ComputerBotTrebuchet))) as ComputerBotTrebuchet;
		computerBotSwitcher = ((ComputerBotSwitcher)GetComponent(typeof(ComputerBotSwitcher))) as ComputerBotSwitcher;
		computerBotSpecial = ((ComputerBotSpecial)GetComponent(typeof(ComputerBotSpecial))) as ComputerBotSpecial;
		trebuchetEnabled = true;
		if (PlayerPrefsExt.GetInt("Level1Completed", 0) == 0)
		{
			trebuchetEnabled = false;
		}
		specialEnabled = true;
		if (PlayerPrefsExt.GetInt("Level3Completed", 0) == 0)
		{
			specialEnabled = false;
		}
		int j = 0;
		Component[] components = GetComponents(typeof(ComputerBot));
		for (int length2 = components.Length; j < length2; j++)
		{
			((ComputerBot)components[j]).Init(playerMain, playerMainEnemy, buildingMain, castle);
		}
		nextCheckTime = Time.time + 5f * Time.timeScale;
		activated = true;
	}

	public override void UpdateHalf()
	{
		if (!stopped && activated && Time.timeScale != 0f)
		{
			bool check = false;
			int armyDecision = 0;
			int financeDecision = 0;
			checkTime = false;
			if (!(Time.time <= nextCheckTime))
			{
				nextCheckTime = Time.time + 2f * Time.timeScale;
				checkTime = true;
			}
			if (checkTime)
			{
				armyDecision = computerBotArmy.GetDecisionPrior();
				financeDecision = computerBotFinance.GetDecisionPrior();
				check = true;
			}
			checkDecision(armyDecision, financeDecision, check);
			checkTime = false;
		}
	}

	public virtual void onCatchPoint(VillageMain villageMain)
	{
	}

	public virtual void pointsToBuild(Component[] bps)
	{
		pointsToBuildCols = bps;
	}

	private void checkDecision(int armyDecision, int financeDecision, bool check)
	{
		if (!trebuchetEnabled || computerBotTrebuchet.DoDecision())
		{
		}
		if (computerBotSwitcher.DoDecision())
		{
		}
		if (!specialEnabled || computerBotSpecial.DoDecision())
		{
		}
		int num = 0;
		if (check)
		{
			num = Mathf.Max(financeDecision, armyDecision);
			if (num == 0)
			{
				return;
			}
		}
		if (num == financeDecision && computerBotFinance.DoDecision())
		{
			num = armyDecision;
		}
		if (num == armyDecision && !computerBotArmy.DoDecision())
		{
		}
	}
}
