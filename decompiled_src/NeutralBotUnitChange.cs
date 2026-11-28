using System;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;

[Serializable]
[AddComponentMenu("Bots/Unit change")]
public class NeutralBotUnitChange : NeutralBot
{
	public StorageUnit unit;

	public Transform startPoint;

	public int kForOne;

	private bool triggerActive;

	public override void OnRefresh()
	{
	}

	public override void OnInit()
	{
	}

	public override void OnCondition()
	{
	}

	public override void OnConditionTrigger(TriggerType triggerName, BuildingUnit triggedByUnit)
	{
		conditionTrigger(triggerName, triggedByUnit);
	}

	private void conditionTrigger(TriggerType triggerName, BuildingUnit triggedByUnit)
	{
		if (triggerActive)
		{
			return;
		}
		triggerActive = true;
		if (triggerName == TriggerType.ChangeUnitToBoss)
		{
			int num = Mathf.CeilToInt(triggedByUnit.unitK / kForOne);
			if (num <= 0)
			{
				num = 1;
			}
			for (int i = 0; i < num; i++)
			{
				createUnit(startPoint, unit);
			}
		}
		if (triggerName == TriggerType.UpgradeUnitToNext)
		{
			BuildingUnit nextUnit = GlobalUnitList.getNextUnit(triggedByUnit.getUniqueId());
			if (!RuntimeServices.EqualityOperator(nextUnit, null))
			{
				createUnit(startPoint, nextUnit);
			}
		}
		triggerActive = false;
	}

	public virtual void createUnit(Transform startPoint, BuildingUnit unit)
	{
		if (App.playerId == 1)
		{
			buildUnit(GlobalUnitList.convertToUID(unit.branch, unit.level), startPoint);
		}
	}

	public virtual void createUnit(Transform startPoint, StorageUnit unit)
	{
		if (App.playerId == 1)
		{
			buildUnit(GlobalUnitList.convertToUID(unit.branch, unit.level), startPoint);
		}
	}

	private void buildUnit(string unitUID, Transform startPoint)
	{
		UnitDataBranchItem unitItemData = GlobalUnitList.getUnitItemData(unit.branch, unit.level);
		BuildingUnit buildingUnit = GlobalUnitList.getUnit(unit.branch, unit.level);
		GlobalUnitList.onUnitBuild(unitItemData, neutralId);
		NSView.RPC(this as MonoBehaviour, new __NeutralBotRadius_buildUnit_0024callable21_0024229_61__(buildUnitRPC).Method, NSTargets.All, NS.allocateViewID(), unitUID);
	}

	[RPC]
	public virtual void buildUnitRPC(NetworkSolutionViewID viewID, string unitUID)
	{
		BuildingUnit buildingUnit = GlobalUnitList.getUnit(unitUID);
		if (buildingUnit != null && buildingUnit.cost != null)
		{
			BuildingUnit buildingUnit2 = new BuildingUnit(buildingUnit);
			buildingUnit2.cost = buildingUnit.cost;
			buildingUnit2.cost.start();
			buildUnit(viewID, buildingUnit2);
		}
	}

	private void buildUnit(NetworkSolutionViewID viewID, BuildingUnit buildingUnit)
	{
		if (startPoint != null)
		{
			UnitCreator.createUnit(viewID, startPoint, neutralId, buildingUnit);
		}
	}

	public override void DrawGizmos()
	{
		init();
		if (!(tr == null))
		{
			Gizmos.color = Color.red;
			float a = 0.5f;
			Color color = Gizmos.color;
			float num = (color.a = a);
			Color color2 = (Gizmos.color = color);
			Gizmos.DrawSphere(tr.position, 3f);
		}
	}

	public virtual void Main()
	{
	}
}
