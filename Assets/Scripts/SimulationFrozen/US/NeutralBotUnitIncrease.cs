using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using UnityEngine;

[Serializable]
[AddComponentMenu("Bots/Unit increase properties")]
public class NeutralBotUnitIncrease : NeutralBot
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024conditionTrigger_00241429 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal TriggerType _0024triggerName_00241430;

			internal BuildingUnit _0024triggedByUnit_00241431;

			internal NeutralBotUnitIncrease _0024self__00241432;

			public _0024(TriggerType triggerName, BuildingUnit triggedByUnit, NeutralBotUnitIncrease self_)
			{
				_0024triggerName_00241430 = triggerName;
				_0024triggedByUnit_00241431 = triggedByUnit;
				_0024self__00241432 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241432.triggerActive)
					{
						goto case 1;
					}
					_0024self__00241432.triggerActive = true;
					if (_0024triggerName_00241430 == TriggerType.AddUnitLifes)
					{
						_0024self__00241432.createdUnitMain.unit.health.lifes = _0024self__00241432.createdUnitMain.unit.health.lifes + _0024triggedByUnit_00241431.health.lifes;
						_0024self__00241432.createdUnitMain.lifesMax = _0024self__00241432.createdUnitMain.lifesMax + _0024triggedByUnit_00241431.health.lifes;
						_0024self__00241432.createdUnitMain.unit.damage.from = _0024self__00241432.createdUnitMain.unit.damage.from + _0024triggedByUnit_00241431.damage.from;
						_0024self__00241432.createdUnitMain.unit.damage.to = _0024self__00241432.createdUnitMain.unit.damage.to + _0024triggedByUnit_00241431.damage.to;
					}
					if (_0024triggerName_00241430 == TriggerType.AddUnitSpeed)
					{
						_0024self__00241432.createdUnitMain.unitMover.apply();
						result = (Yield(2, new WaitForSeconds(_0024triggedByUnit_00241431.movement.speedFrom)) ? 1 : 0);
						break;
					}
					goto IL_019c;
				case 2:
					_0024self__00241432.createdUnitMain.unitMover.stop();
					goto IL_019c;
				case 1:
					{
						result = 0;
						break;
					}
					IL_019c:
					_0024self__00241432.triggerActive = false;
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal TriggerType _0024triggerName_00241433;

		internal BuildingUnit _0024triggedByUnit_00241434;

		internal NeutralBotUnitIncrease _0024self__00241435;

		public _0024conditionTrigger_00241429(TriggerType triggerName, BuildingUnit triggedByUnit, NeutralBotUnitIncrease self_)
		{
			_0024triggerName_00241433 = triggerName;
			_0024triggedByUnit_00241434 = triggedByUnit;
			_0024self__00241435 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024triggerName_00241433, _0024triggedByUnit_00241434, _0024self__00241435);
		}
	}

	public StorageUnit unit;

	public Transform startPoint;

	private UnitMain createdUnitMain;

	private bool triggerActive;

	public override void OnRefresh()
	{
	}

	public override void OnInit()
	{
	}

	public override void OnCondition()
	{
		if (playerMain != null)
		{
			createUnit(startPoint, unit);
		}
	}

	public override void OnConditionTrigger(TriggerType triggerName, BuildingUnit triggedByUnit)
	{
		StartCoroutine(conditionTrigger(triggerName, triggedByUnit));
	}

	private IEnumerator conditionTrigger(TriggerType triggerName, BuildingUnit triggedByUnit)
	{
		return new _0024conditionTrigger_00241429(triggerName, triggedByUnit, this).GetEnumerator();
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
