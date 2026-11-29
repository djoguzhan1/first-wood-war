using System;
using Boo.Lang.Runtime;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class VillageMain : LocalizationSystem
{
	[Serializable]
	public enum SpecialKey
	{
		Damage,
		Lifes,
		Speed
	}

	public bool workersPoint;

	public int workersCount;

	private int workersCountStart;

	public VillageWorker[] workers;

	public int workersMaxWood;

	public StorageUnit workersUnit;

	public WorkerTree[] workerPlaces;

	public int level;

	public int maxUpgrade;

	public bool canUpgrade;

	public bool strategyPoint;

	public bool strategyPointHigh;

	public float timeToCatch;

	private float startTimeToCatch;

	public float platformSize;

	public VillageType type;

	public int playerId;

	public float lastPlayerId;

	private float catchTime;

	public int playerIdToCatch;

	private bool catchingInProgress;

	private float lastTimeCheckSphere;

	public bool unitPoint;

	public Transform unitPosition;

	public StorageUnit[] unitsToBuild;

	public BuildingPlace[] buildingPlaces;

	public bool manaPoint;

	public int miningMaxMana;

	public float miningTime;

	public PlayerResources miningValue;

	public PlayerResources miningValueCurrent;

	private float miningTimeCurrent;

	public bool damagePoint;

	public float damage;

	public bool lifesPoint;

	public float lifes;

	public bool speedPoint;

	public float speed;

	public string villageIcon;

	public string villageIconBig;

	public PlayerMain playerMain;

	public LinkerVillageIcon linker;

	private LinkerVillageCatch linkerPoint;

	private bool checkProgress;

	public string setTutorialTag;

	public NeutralBot onCatchTriggerBot;

	public PathSwitcher[] pathSwitchersEnableOnCatch;

	public SFXEvent sfxOnCatch;

	public MaterialChanger materialChanger;

	private bool catchInProgress;

	public VillageMain()
	{
		level = 1;
		timeToCatch = 5f;
		miningMaxMana = 50;
		miningTime = 10f;
		villageIcon = "woodBig";
		villageIconBig = "VI-SawmillVillage";
		setTutorialTag = string.Empty;
	}

	private WorkerTree getGoodWorkerTreeRandom(UnitMain unitMain)
	{
		int num = 0;
		for (int i = 0; i < workerPlaces.Length; i++)
		{
			if (workerPlaces[i] != null && workerPlaces[i].canCatch(unitMain))
			{
				num++;
			}
		}
		object result;
		if (num == 0)
		{
			result = null;
		}
		else
		{
			int num2 = UnityEngine.Random.Range(0, num);
			num = 0;
			int i = 0;
			while (true)
			{
				if (i < workerPlaces.Length)
				{
					if (workerPlaces[i] != null && workerPlaces[i].canCatch(unitMain))
					{
						if (num2 == num)
						{
							result = workerPlaces[i];
							break;
						}
						num++;
					}
					i++;
					continue;
				}
				result = null;
				break;
			}
		}
		return (WorkerTree)result;
	}

	public virtual WorkerTree getWorkerPoint(UnitMain unitMain)
	{
		object result;
		if (!RuntimeServices.EqualityOperator(workerPlaces, null))
		{
			WorkerTree goodWorkerTreeRandom = getGoodWorkerTreeRandom(unitMain);
			if (goodWorkerTreeRandom != null)
			{
				result = goodWorkerTreeRandom;
				goto IL_002c;
			}
		}
		result = null;
		goto IL_002c;
		IL_002c:
		return (WorkerTree)result;
	}

	public virtual float getWorkerCurrentWood(UnitMain unitMain)
	{
		float result;
		if (workers == null)
		{
			result = 0f;
		}
		else
		{
			int num = 0;
			VillageWorker[] array = workers;
			int length = array.Length;
			while (true)
			{
				if (num < length)
				{
					if (array[num].unitMain == unitMain)
					{
						result = array[num].woodCurrent;
						break;
					}
					num++;
					continue;
				}
				result = 0f;
				break;
			}
		}
		return result;
	}

	public virtual bool workerHit(UnitMain unitMain, float value)
	{
		int result;
		if (!(workers == null) && (RuntimeServices.EqualityOperator(workers, null) || workers.Length != 0))
		{
			int num = 0;
			VillageWorker[] array = workers;
			int length = array.Length;
			while (true)
			{
				if (num < length)
				{
					if (RuntimeServices.EqualityOperator(array[num], null) || !(array[num].unitMain == unitMain))
					{
						num++;
						continue;
					}
					array[num].woodCurrent = array[num].woodCurrent + value;
					if (!(array[num].woodCurrent < (float)array[num].woodMax))
					{
						array[num].woodCurrent = array[num].woodMax;
						result = 0;
						break;
					}
				}
				result = 1;
				break;
			}
		}
		else
		{
			result = 0;
		}
		return (byte)result != 0;
	}

	public virtual void onWorkerSet(UnitMain unitMain)
	{
		if (workers == null || (!RuntimeServices.EqualityOperator(workers, null) && workers.Length == 0))
		{
			resetWorkers();
		}
		int i = 0;
		VillageWorker[] array = workers;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i].unitMain == unitMain)
			{
				if (NetworkSolutionView.skirmishMode && Players.isBot(playerId) && !(InstanceExtension.bot.bonusk <= 0f))
				{
					playerMain.resources.mining(new PlayerResources((int)(array[i].woodCurrent * InstanceExtension.bot.bonusk), 0, 0, 0, 0));
				}
				else
				{
					playerMain.resources.mining(new PlayerResources((int)array[i].woodCurrent, 0, 0, 0, 0));
				}
				array[i].woodCurrent = 0f;
				unitMain.unitMover.orders.stopWorker();
				break;
			}
		}
	}

	public virtual void updateWorkers()
	{
		if (workers == null || (!RuntimeServices.EqualityOperator(workers, null) && workers.Length == 0))
		{
			resetWorkers();
		}
		if (playerMain == null || playerMain.getBuildingMain() == null)
		{
			return;
		}
		int i = 0;
		VillageWorker[] array = workers;
		for (int length = array.Length; i < length; i++)
		{
			if (!RuntimeServices.EqualityOperator(array[i], null) && !array[i].creating && (array[i].unitMain == null || (array[i].unitMain != null && array[i].unitMain.destroing)))
			{
				array[i].unitMain = null;
				array[i].create(this, playerMain.getBuildingMain(), unitPosition, workersMaxWood, workersUnit);
			}
		}
	}

	public virtual void addWorker(UnitMain unitMain)
	{
		if (workers == null || (!RuntimeServices.EqualityOperator(workers, null) && workers.Length == 0))
		{
			resetWorkers();
		}
		int i = 0;
		VillageWorker[] array = workers;
		for (int length = array.Length; i < length; i++)
		{
			if (!RuntimeServices.EqualityOperator(array[i], null) && array[i].unitMain == null)
			{
				array[i].init(unitMain, this, 10f);
				if (array[i].unitMain != null && array[i].unitMain.unitMover != null)
				{
					array[i].initAfter(this);
				}
				break;
			}
		}
	}

	public virtual void resetWorkers()
	{
		resetWorkersDo();
	}

	public virtual void onWorkerDie(UnitMain unitMain)
	{
		int i = 0;
		VillageWorker[] array = workers;
		for (int length = array.Length; i < length; i++)
		{
			if (!RuntimeServices.EqualityOperator(array[i], null) && array[i].unitMain != null && array[i].unitMain == unitMain)
			{
				if (array[i].unitMain.unitMover.orders.currentWorkerTree != null)
				{
					array[i].unitMain.unitMover.orders.currentWorkerTree.resetWorker();
				}
				array[i].unitMain = null;
			}
		}
	}

	private void resetWorkersDo()
	{
		if (!workersPoint || playerId <= 0 || !(unitPosition != null) || !(playerMain != null) || !(playerMain.getBuildingMain() != null))
		{
			return;
		}
		int num = 0;
		if (!RuntimeServices.EqualityOperator(workers, null))
		{
			int i = 0;
			VillageWorker[] array = workers;
			for (int length = array.Length; i < length; i++)
			{
				if (!RuntimeServices.EqualityOperator(array[i], null) && array[i].unitMain != null)
				{
					array[i].unitMain.destroy(withBonus: false);
				}
				array[i] = null;
			}
		}
		if (type == VillageType.Castle)
		{
			workersCount = 5;
		}
		workers = new VillageWorker[workersCount];
		for (num = 0; num < workersCount; num++)
		{
			workers[num] = new VillageWorker();
			workers[num].create(this, playerMain.getBuildingMain(), unitPosition, workersMaxWood, workersUnit);
		}
	}

	public virtual void OnEnable()
	{
		sfxOnCatch = ((SFXEvent)GetComponent(typeof(SFXEvent))) as SFXEvent;
		if (PathPoints._pathPoints != null)
		{
			buildingPlaces = PathPoints._pathPoints.getTowers(this);
			workerPlaces = PathPoints._pathPoints.getWorkerTrees(this);
		}
		GlobalEventsExt.OnLateLoad += OnLateLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
	}

	public virtual void OnLateLoad()
	{
		if (Device.isSlow())
		{
			int i = 0;
			Component[] componentsInChildren = GetComponentsInChildren(typeof(ParticleSystem));
			for (int length = componentsInChildren.Length; i < length; i++)
			{
				((ParticleSystem)componentsInChildren[i]).gameObject.SetActive(value: false);
			}
		}
		if (NetworkSolutionView.onlineMode)
		{
			level = 1;
			workersCount = 1;
			if (type == VillageType.Castle)
			{
				workersCount = 5;
			}
			if (type == VillageType.Village)
			{
				playerId = 0;
				lastPlayerId = 0f;
				playerIdToCatch = 0;
				if (workersPoint)
				{
					timeToCatch = 5f;
				}
			}
		}
		workersCountStart = workersCount;
		if (type != VillageType.Castle)
		{
			GameObject gameObject = null;
			gameObject = (GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/Effect/VillagePoint") as GameObject, transform.position, Quaternion.identity);
			gameObject.transform.parent = transform;
			gameObject.transform.localPosition = Vector3.zero;
			float y = 0f - transform.localPosition.y + 0.1f;
			Vector3 localPosition = gameObject.transform.localPosition;
			float num = (localPosition.y = y);
			Vector3 vector = (gameObject.transform.localPosition = localPosition);
			gameObject.transform.localScale = Vector3.one;
			linkerPoint = ((LinkerVillageCatch)gameObject.GetComponent(typeof(LinkerVillageCatch))) as LinkerVillageCatch;
			linkerPoint.setSize(platformSize);
			gameObject = (GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/Path/VillageIcon") as GameObject, transform.position, Quaternion.Euler(-90f, 0f, 0f));
			gameObject.transform.parent = App.barsPanel3D;
			UnityEngine.Object.Destroy(((UIPanel)gameObject.GetComponent(typeof(UIPanel))) as UIPanel);
			gameObject.transform.position = transform.position + new Vector3(0f, 20f, 0f);
			gameObject.transform.localScale = Vector3.one;
			linker = ((LinkerVillageIcon)gameObject.GetComponent(typeof(LinkerVillageIcon))) as LinkerVillageIcon;
			linker.onCatch = new FwwBooCallable(new __PathSwitcher_switchElement_0024callable3_0024536_61__(onCatch));
			linker.onStartCatch = new FwwBooCallable(new __PathSwitcher_switchElement_0024callable3_0024536_61__(onStartCatch));
			linker.init(canUpgrade);
			string lhs = "+";
			checkProgress = false;
			if (!(miningTime <= 0f))
			{
				checkProgress = true;
				linker.setCost(miningValue.wood);
			}
			if (damagePoint)
			{
				if (!(damage >= 0f))
				{
					lhs = "-";
				}
				linker.setCost(lhs + Mathf.Abs(damage).ToString() + "%");
				checkProgress = false;
			}
			if (lifesPoint)
			{
				if (!(lifes >= 0f))
				{
					lhs = "-";
				}
				linker.setCost(lhs + Mathf.Abs(lifes).ToString() + "%");
				checkProgress = false;
			}
			if (speedPoint)
			{
				if (!(speed >= 0f))
				{
					lhs = "-";
				}
				linker.setCost(lhs + Mathf.Abs(speed).ToString() + "%");
				checkProgress = false;
			}
			linker.setReceiver(this.gameObject);
			if (!string.IsNullOrEmpty(setTutorialTag))
			{
				linker.setReceiverTag(setTutorialTag);
			}
			linker.setIcon(villageIcon);
			linker.setLevel(level);
			gameObject = null;
		}
		startTimeToCatch = timeToCatch;
		setCatched();
		miningValue.start();
	}

	public virtual bool hasUpgrades()
	{
		return (level < maxUpgrade || maxUpgrade <= 0) && App.playerId == playerId && canUpgrade;
	}

	public virtual int getUpgradeCost()
	{
		return (level != 1) ? (300 + level * 100) : 300;
	}

	public virtual int getUpgradeValue()
	{
		return getUpgradeValue(level, workersCount);
	}

	public virtual int getUpgradeValue(int level)
	{
		return getUpgradeValue(level, workersCount);
	}

	public virtual int getUpgradeValue(int level, int workersCount)
	{
		int num = 1 * level;
		if (level == 1)
		{
			num = 0;
		}
		return (workersCount <= num) ? num : workersCount;
	}

	public virtual bool checkUpgradeVillage()
	{
		return (canUpgrade && playerMain != null && playerMain.resources.wood >= getUpgradeCost() && (level < maxUpgrade || maxUpgrade == 0)) ? true : false;
	}

	public virtual bool upgradeVillage()
	{
		int result;
		if (canUpgrade && playerMain.resources.wood >= getUpgradeCost() && (level < maxUpgrade || maxUpgrade == 0))
		{
			playerMain.resources.spent(getUpgradeCost(), PlayerResources.ResourceType.Wood);
			NSView.RPC(this as MonoBehaviour, new __VillageMain_upgradeVillage_0024callable8_0024755_69__(upgradeVillageRPC).Method, NSTargets.All);
			result = 1;
		}
		else
		{
			result = 0;
		}
		return (byte)result != 0;
	}

	[RPC]
	public virtual void upgradeVillageRPC()
	{
		level++;
		updateTimeToCatch();
		if (type == VillageType.Castle)
		{
			workersCount = 5;
		}
		else
		{
			workersCount = getUpgradeValue(level, workersCount);
		}
		object obj = workers.Clone();
		if (!(obj is VillageWorker[]))
		{
			obj = RuntimeServices.Coerce(obj, typeof(VillageWorker[]));
		}
		VillageWorker[] array = (VillageWorker[])obj;
		workers = new VillageWorker[workersCount];
		int num = 0;
		int i = 0;
		VillageWorker[] array2 = array;
		for (int length = array2.Length; i < length; i++)
		{
			if (!RuntimeServices.EqualityOperator(array[num], null))
			{
				workers[num] = array[num];
				workers[num].unitMain = array[num].unitMain;
				num++;
			}
		}
		if (workers.Length > num)
		{
			workers[num] = new VillageWorker();
		}
		updateWorkers();
		updateVillageInfo();
	}

	private void updateTimeToCatch()
	{
		timeToCatch = startTimeToCatch * (float)level;
	}

	public virtual void setCatched()
	{
		int i = 0;
		Component[] towersPoints = getTowersPoints();
		for (int length = towersPoints.Length; i < length; i++)
		{
			if ((BuildingPlace)towersPoints[i] != null)
			{
				((BuildingPlace)towersPoints[i]).onEndCatch(playerIdToCatch);
			}
		}
		if ((playerIdToCatch == 0 && playerId == 0) || (playerIdToCatch == 0 && type != VillageType.Castle) || playerIdToCatch == playerId)
		{
			return;
		}
		if (type == VillageType.Castle && playerId > 0)
		{
			playerIdToCatch = playerId;
		}
		if (playerIdToCatch > 0 && playerId > 0 && playerId != playerIdToCatch)
		{
			if (manaPoint)
			{
				Players.getMain(playerId).removeMaxMana(miningMaxMana);
			}
			if (damagePoint)
			{
				Players.getMain(playerId).removeVillage(SpecialKey.Damage);
			}
			if (lifesPoint)
			{
				Players.getMain(playerId).removeVillage(SpecialKey.Lifes);
			}
			if (speedPoint)
			{
				Players.getMain(playerId).removeVillage(SpecialKey.Speed);
			}
		}
		if (!NetworkSolutionMain.isMe(playerIdToCatch))
		{
			catchInProgress = false;
		}
		else if (!catchInProgress)
		{
			catchInProgress = true;
			NSView.RPC(this as MonoBehaviour, new __PathSwitcher_switchElement_0024callable3_0024536_61__(setCatchedRPC).Method, NSTargets.All, playerIdToCatch);
		}
	}

	[RPC]
	public virtual void setCatchedRPC(int playerId)
	{
		if (sfxOnCatch != null)
		{
			sfxOnCatch.Play();
		}
		if (!RuntimeServices.EqualityOperator(pathSwitchersEnableOnCatch, null) && pathSwitchersEnableOnCatch.Length > 0)
		{
			int i = 0;
			PathSwitcher[] array = pathSwitchersEnableOnCatch;
			for (int length = array.Length; i < length; i++)
			{
				if (array[i] != null)
				{
					array[i].switchElement(0);
					array[i].disableSwitcherFor((int)lastPlayerId);
					array[i].enableSwitcherFor(playerId);
				}
			}
		}
		updateVillageInfo();
		this.playerId = playerId;
		playerIdToCatch = this.playerId;
		playerMain = Players.getMain(this.playerId);
		if (workersPoint)
		{
			resetWorkers();
		}
		gameObject.layer = Players.getBuildingsLayerMask(this.playerId);
		if (Players.isBot(this.playerId) && (bool)App.computerBotMain)
		{
			App.computerBotMain.onCatchPoint(this);
		}
		if (!(miningTime <= 0f))
		{
			if (type == VillageType.Castle)
			{
				miningValueCurrent = Skills.getValue(this.playerId, "castle.point.wood", miningValue, SkillType.Plus);
			}
			else
			{
				miningValueCurrent = Skills.getValue(this.playerId, "village.point.wood", miningValue, SkillType.Plus);
			}
		}
		materialChanger.catchBuilding(this.playerId);
		materialChanger.onCatch(this.playerId);
		materialChanger.change(this.playerId);
		lastPlayerId = this.playerId;
		showHideBuildingZones();
		if (manaPoint)
		{
			playerMain.addMaxMana(miningMaxMana);
		}
		if (damagePoint)
		{
			playerMain.addVillage(SpecialKey.Damage, damage);
		}
		if (lifesPoint)
		{
			playerMain.addVillage(SpecialKey.Lifes, lifes);
		}
		if (speedPoint)
		{
			playerMain.addVillage(SpecialKey.Speed, speed);
		}
		if (type != VillageType.Castle)
		{
			GlobalEvents.OnPointCatched(this.playerId);
			if (onCatchTriggerBot != null)
			{
				onCatchTriggerBot.SetPlayerId(this.playerId);
				onCatchTriggerBot.OnTrigger();
			}
			Effect.play(EffectStyle.VillageCatch, gameObject, this.playerId);
			linkerPoint.setColor(this.playerId);
		}
		else
		{
			int j = 0;
			Component[] towersPoints = getTowersPoints();
			for (int length2 = towersPoints.Length; j < length2; j++)
			{
				if ((bool)(BuildingPlace)towersPoints[j])
				{
					((BuildingPlace)towersPoints[j]).onEndCatch(this.playerId);
				}
			}
		}
		catchInProgress = false;
	}

	public virtual void onVillageWindowClose()
	{
		App.Show3DPanel();
		linker.show(miningTime);
	}

	public virtual void showVillageWindow(GameObject castObject)
	{
		PlayerMain main = playerMain;
		if (main != App.playerMain)
		{
			main = Players.getMain(App.playerId);
		}
		if (!(main == null))
		{
			App.Hide3DPanel();
			linker.hide();
			StartCoroutine_Auto(main.showVillageWindow(this));
		}
	}

	public virtual void updateVillageInfo()
	{
		(Players.getMain(App.playerId) as PlayerMain).updateVillageInfo(this);
		if (linker != null)
		{
			linker.setLevel(level);
		}
	}

	public virtual void showHideBuildingZones()
	{
		int i = 0;
		Component[] towersPoints = getTowersPoints();
		for (int length = towersPoints.Length; i < length; i++)
		{
			if ((bool)(BuildingPlace)towersPoints[i])
			{
				((BuildingPlace)towersPoints[i]).onCatch(playerId);
			}
		}
		updateVillageInfo();
	}

	public virtual void checkSphere()
	{
		if (linker == null)
		{
			return;
		}
		linker.clearPlayers(playerId);
		Collider[] array = Physics.OverlapSphere(transform.position, platformSize, App.getUnitsLayer());
		int i = 0;
		Collider[] array2 = array;
		for (int length = array2.Length; i < length; i++)
		{
			UnitInstance unitInstance = ((UnitInstance)array2[i].GetComponent(typeof(UnitInstance))) as UnitInstance;
			if (unitInstance != null && !unitInstance.isWorker() && (RuntimeServices.EqualityOperator(unitInstance.getBuildingUnit(), null) || !unitInstance.getBuildingUnit().envNeutral) && linker != null)
			{
				linker.addPlayer(unitInstance.getOwner());
			}
		}
	}

	public virtual Component[] getTowersPoints()
	{
		Component[] componentsInChildren = PathPoints._pathPoints.insTowersContainer.GetComponentsInChildren(typeof(BuildingPlace));
		Component[] array = new Component[componentsInChildren.Length];
		int num = 0;
		int i = 0;
		Component[] array2 = componentsInChildren;
		for (int length = array2.Length; i < length; i++)
		{
			if ((bool)(BuildingPlace)array2[i] && this == ((BuildingPlace)array2[i]).villageMain)
			{
				array[num] = (BuildingPlace)array2[i];
			}
			num++;
		}
		return array;
	}

	public virtual void Update()
	{
		if (!Application.isPlaying)
		{
			return;
		}
		if (!(Time.time <= miningTimeCurrent) && !(miningTime <= 0f))
		{
			miningTimeCurrent = Time.time + miningTime;
			if (linker != null)
			{
				linker.onMining();
			}
			if (playerId > 0 && (bool)playerMain)
			{
				playerMain.resources.mining(miningValueCurrent);
			}
			if (!App.isMe(playerId) && (bool)App.computerBotMain)
			{
				App.computerBotMain.pointsToBuild(PathPoints._pathPoints.insTowersContainer.GetComponentsInChildren(typeof(BuildingPlace)));
			}
		}
		if (linker != null && checkProgress)
		{
			linker.setMiningProgress(miningTime, miningTimeCurrent);
		}
		if (type != VillageType.Castle && !(linker == null))
		{
			if (!(Time.time <= lastTimeCheckSphere))
			{
				lastTimeCheckSphere = Time.time + 1f;
				checkSphere();
			}
			linker.checkProgress(timeToCatch);
			if (playerMain != null)
			{
				playerMain.updateVillageInfoUpdate(this);
			}
		}
	}

	public virtual void onCatch(int playerId)
	{
		playerIdToCatch = playerId;
		setCatched();
	}

	public virtual void onStartCatch(int playerId)
	{
		int i = 0;
		Component[] towersPoints = getTowersPoints();
		for (int length = towersPoints.Length; i < length; i++)
		{
			if ((bool)(BuildingPlace)towersPoints[i])
			{
				((BuildingPlace)towersPoints[i]).onStartCatch(playerId);
			}
		}
	}
}
