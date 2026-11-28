using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class UnitInstance : UnitMainBridge
{
	public BuildingMain getPlayerIdBuildingMain;

	public UnitMain getPlayerIdUnitMain;

	public bool isTree;

	private Transform _tr;

	private Hashtable auras;

	private Hashtable aurasTime;

	private float checkAuraTime;

	public override Transform tr
	{
		get
		{
			if (_tr == null)
			{
				_tr = transform;
			}
			return _tr;
		}
	}

	public override float lifes => getPlayerIdBuildingMain ? getPlayerIdBuildingMain.lifes : ((!getPlayerIdUnitMain) ? 0f : getPlayerIdUnitMain.unit.health.lifes);

	public override float lifesMax => getPlayerIdBuildingMain ? getPlayerIdBuildingMain.lifesMax : ((!getPlayerIdUnitMain) ? 0f : getPlayerIdUnitMain.lifesMax);

	public UnitInstance()
	{
		auras = new Hashtable();
		aurasTime = new Hashtable();
	}

	public virtual BuildingUnit getBuildingUnit()
	{
		return (!getPlayerIdUnitMain) ? null : getPlayerIdUnitMain.unit;
	}

	public virtual float getWorkerCurrentWood()
	{
		return (!(getPlayerIdUnitMain != null) || !(getPlayerIdUnitMain.workerVillage != null)) ? 0f : getPlayerIdUnitMain.workerVillage.getWorkerCurrentWood(getPlayerIdUnitMain);
	}

	public virtual bool isPrior()
	{
		return (!isWorker() && !isFreeze()) ? true : false;
	}

	public virtual bool isDestroing()
	{
		return (bool)getPlayerIdUnitMain && getPlayerIdUnitMain.destroing;
	}

	public virtual bool isFreeze()
	{
		return (bool)getPlayerIdUnitMain && getPlayerIdUnitMain.unitMover.freeze;
	}

	public virtual bool isUnit()
	{
		return getPlayerIdUnitMain ? true : false;
	}

	public virtual bool isBuilding()
	{
		return getPlayerIdBuildingMain ? true : false;
	}

	public virtual bool isWorker()
	{
		return (bool)getPlayerIdUnitMain && getPlayerIdUnitMain.worker;
	}

	public virtual void updateAura(string type, float value)
	{
		if (!auras.ContainsKey(type))
		{
			auras.Add(type, value);
			aurasTime.Add(type, Time.time);
		}
	}

	public virtual void Update()
	{
		if ((isUnit() && !NetworkSolutionMain.isMe(getPlayerIdUnitMain.playerId)) || !isUnit() || isWorker() || !(Time.time >= checkAuraTime))
		{
			return;
		}
		checkAuraTime = Time.time + 2f;
		float result = default(float);
		IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(aurasTime);
		while (enumerator.MoveNext())
		{
			DictionaryEntry dictionaryEntry = (DictionaryEntry)enumerator.Current;
			float.TryParse(dictionaryEntry.Value.ToString(), out result);
			UnityRuntimeServices.Update(enumerator, dictionaryEntry);
			if (!(result + 1f >= Time.time))
			{
				object obj = dictionaryEntry.Key;
				if (!(obj is string))
				{
					obj = RuntimeServices.Coerce(obj, typeof(string));
				}
				hideAura((string)obj);
				UnityRuntimeServices.Update(enumerator, dictionaryEntry);
				auras.Remove(dictionaryEntry.Key);
				UnityRuntimeServices.Update(enumerator, dictionaryEntry);
				aurasTime.Remove(dictionaryEntry.Key);
				UnityRuntimeServices.Update(enumerator, dictionaryEntry);
				break;
			}
			object obj2 = dictionaryEntry.Key;
			if (!(obj2 is string))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(string));
			}
			showAura((string)obj2);
			UnityRuntimeServices.Update(enumerator, dictionaryEntry);
		}
	}

	public virtual void hideAura(string type)
	{
		UnitMain unitMain = getPlayerIdUnitMain;
		switch (type)
		{
		case "Speed":
			unitMain.auraSpeed = 0f;
			unitMain.unitMover.applyProperties();
			break;
		case "Damage":
			unitMain.auraDamage = 0f;
			break;
		case "Shield":
			unitMain.unit.health.shield = 0f;
			break;
		}
	}

	public virtual void showAura(string type)
	{
		float result = default(float);
		float.TryParse(auras[type].ToString(), out result);
		UnitMain unitMain = getPlayerIdUnitMain;
		switch (type)
		{
		case "Speed":
			unitMain.auraSpeed = Math.pc(unitMain.unit.movement.speedFrom, result);
			unitMain.unitMover.applyProperties();
			break;
		case "Damage":
			unitMain.auraDamage = Math.pc(unitMain.unit.damage.from, result);
			break;
		case "Shield":
			unitMain.unit.health.shield = result;
			break;
		}
	}

	public virtual int getOwner()
	{
		return isTree ? 5 : (getPlayerIdBuildingMain ? getPlayerIdBuildingMain.playerId : (getPlayerIdUnitMain ? (getPlayerIdUnitMain.unitMover.enabled ? getPlayerIdUnitMain.playerId : 0) : 0));
	}

	public virtual int getBranch()
	{
		return getPlayerIdBuildingMain ? getPlayerIdBuildingMain.towerBranch : (getPlayerIdUnitMain ? getPlayerIdUnitMain.unit.branch : 0);
	}

	public virtual int getLevel()
	{
		return getPlayerIdBuildingMain ? getPlayerIdBuildingMain.towerLevel : (getPlayerIdUnitMain ? getPlayerIdUnitMain.unit.level : 0);
	}

	public virtual UnitDataBranchType getType()
	{
		return getPlayerIdBuildingMain ? UnitDataBranchType.Tower : ((!getPlayerIdUnitMain) ? UnitDataBranchType.Any : UnitDataBranchType.Unit);
	}

	public virtual NetworkSolutionView getNSView()
	{
		return getPlayerIdBuildingMain ? getPlayerIdBuildingMain.NSView : ((!getPlayerIdUnitMain) ? null : getPlayerIdUnitMain.NSView);
	}

	public virtual void onCreate(int playerId)
	{
	}
}
