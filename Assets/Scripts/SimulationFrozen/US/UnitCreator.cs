using System;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class UnitCreator : MonoBehaviourExt
{
	public static void createUnitRPC(NetworkSolutionViewID viewID, BuildingUnit buildingUnit, int playerId, Vector3 pos, Quaternion rot, Transform startPoint, VillageMain villageMain)
	{
		App.unitsCount++;
		UnitMain unitMain = null;
		UnitInstance unitInstance = null;
		GameObject gameObject = UnitsPull.Instantiate(buildingUnit.uniqueId, buildingUnit.prefabPath);
		if (gameObject != null)
		{
			gameObject.transform.position = pos;
			gameObject.transform.rotation = rot;
			gameObject.transform.parent = App.unitsPanel;
			gameObject.name = "ArmyUnit" + App.unitsCount + "Player" + playerId;
			(((NetworkSolutionView)gameObject.GetComponent(typeof(NetworkSolutionView))) as NetworkSolutionView).setViewID(viewID);
			if (Tutorial.instance != null && playerId == 1 && buildingUnit.branch == 0 && buildingUnit.level == 0)
			{
				gameObject.tag = "TutorialFirstPlayerUnit";
			}
			unitMain = ((UnitMain)gameObject.GetComponent(typeof(UnitMain))) as UnitMain;
			unitInstance = ((UnitInstance)gameObject.GetComponent(typeof(UnitInstance))) as UnitInstance;
			unitMain.reset(new FwwBooCallable(new __UnitCreator_createUnitRPC_0024callable32_002432_52__(AfterReset)), unitMain, unitInstance, playerId, buildingUnit, villageMain, startPoint);
			UnityEngine.Object.Destroy(((UIPanel)gameObject.GetComponent(typeof(UIPanel))) as UIPanel);
		}
		gameObject = null;
	}

	private static void AfterReset(UnitMain unitMain, UnitInstance unitInstance, int playerId, BuildingUnit buildingUnit, VillageMain villageMain, Transform startPoint)
	{
		unitMain.onCreate(playerId, buildingUnit);
		unitInstance.onCreate(playerId);
		unitMain.unitMover.lastInit();
		if (villageMain != null)
		{
			villageMain.addWorker(unitMain);
		}
		if (startPoint != null)
		{
			unitMain.unitMover.search.currentPoint = startPoint;
		}
		GlobalEvents.OnUnitBuild(playerId, unitMain as UnitCommon);
	}

	public static void createUnit(NetworkSolutionViewID viewID, Vector3 spawnPoint, Vector3 offset, int roadId, int playerId, BuildingUnit buildingUnit, NetworkSolutionViewID villageViewID)
	{
		Vector3 pos = spawnPoint + offset;
		Quaternion identity = Quaternion.identity;
		buildingUnit.offset = offset;
		buildingUnit.roadId = roadId;
		VillageMain villageMain = null;
		NetworkSolutionView networkSolutionView = NetworkSolutionMain.Find(villageViewID) as NetworkSolutionView;
		if (networkSolutionView != null)
		{
			villageMain = ((VillageMain)networkSolutionView.GetComponent(typeof(VillageMain))) as VillageMain;
		}
		createUnitRPC(viewID, buildingUnit, playerId, pos, identity, null, villageMain);
	}

	public static void createUnit(NetworkSolutionViewID viewID, Transform spawnPoint, int playerId, BuildingUnit buildingUnit)
	{
		Vector3 position = spawnPoint.position;
		Quaternion identity = Quaternion.identity;
		buildingUnit.offset = Vector3.zero;
		buildingUnit.roadId = 0;
		createUnitRPC(viewID, buildingUnit, playerId, position, identity, spawnPoint, null);
	}
}
