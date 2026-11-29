using System;
using UnityEngine;

[Serializable]
public class VillageWorker
{
	public int playerId;

	public int woodMax;

	public float woodCurrent;

	public UnitMain unitMain;

	public bool createTimed;

	public bool createdTimed;

	public bool creating;

	public virtual void init(UnitMain unitMain, VillageMain villageMain, float time)
	{
		this.unitMain = unitMain;
		this.unitMain.unitMover.hide(time);
		this.unitMain.worker = true;
		this.unitMain.workerVillage = villageMain;
		this.unitMain.unitMover.orders.manualPoint1 = villageMain.unitPosition.position;
		this.unitMain.unitMover.state = UnitMover.UnitMoverState.Manual;
		woodCurrent = 0f;
		creating = false;
	}

	public virtual void initAfter(VillageMain villageMain)
	{
		unitMain.unitMover.orders.moveToTreeOnStart(villageMain);
	}

	public virtual void create(VillageMain villageMain, BuildingMain buildingMain, Transform unitPosition, int workersMaxWood, StorageUnit workersUnit)
	{
		if (!(buildingMain == null) && !creating)
		{
			playerId = buildingMain.playerId;
			woodMax = workersMaxWood;
			if (NetworkSolutionMain.isMe(playerId))
			{
				creating = true;
				buildingMain.unitCastWorker(unitPosition, workersUnit, villageMain);
			}
		}
	}
}
