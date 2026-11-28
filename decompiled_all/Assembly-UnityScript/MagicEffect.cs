using System;
using UnityEngine;

[Serializable]
public class MagicEffect
{
	public string uniqueId;

	public int branch;

	public int level;

	public int iconIndex;

	public PlayerResources cost;

	public PlayerResources upgradeCost;

	public float timeToReload;

	public float range;

	public int count;

	public MagicEffectType magicType;

	public float value;

	public float time;

	public float stepTime;

	private bool isEnemyTerritory;

	private bool started;

	private float startedTime;

	private float nextTime;

	private float endTime;

	private UnitMain unitMain;

	public int prefabBranchIndex;

	public int prefabUnitIndex;

	public override string prefabPath => "Prefabs/Magic/Branch" + prefabBranchIndex + "/Magic" + prefabUnitIndex;

	public MagicEffect(MagicEffect magicEffect, bool isEnemyTerritory)
	{
		if (magicEffect != null)
		{
			setProperties(magicEffect, isEnemyTerritory);
		}
	}

	public virtual string getUniqueId()
	{
		return uniqueId;
	}

	public virtual string icon()
	{
		return "magic" + iconIndex + string.Empty;
	}

	public virtual void setProperties(MagicEffect magicEffect, bool isEnemyTerritory)
	{
		uniqueId = magicEffect.uniqueId;
		branch = magicEffect.branch;
		level = magicEffect.level;
		cost = magicEffect.cost;
		upgradeCost = magicEffect.upgradeCost;
		range = magicEffect.range;
		count = magicEffect.count;
		magicType = magicEffect.magicType;
		this.isEnemyTerritory = isEnemyTerritory;
		value = magicEffect.value;
		time = magicEffect.time;
		stepTime = magicEffect.stepTime;
	}

	private float getValue()
	{
		return (!isEnemyTerritory) ? value : (value / 2f);
	}

	public virtual void start(UnitMain unitMain)
	{
		this.unitMain = unitMain;
		if ((bool)this.unitMain)
		{
			started = true;
			startedTime = Time.time;
			nextTime = Time.time + stepTime;
			endTime = Time.time + time;
			if (magicType == MagicEffectType.Slow)
			{
				this.unitMain.slow(getValue());
			}
		}
	}

	public virtual void update()
	{
		if (started)
		{
			if (magicType != MagicEffectType.Slow && !(Time.time <= nextTime))
			{
				applyMagic();
				nextTime = Time.time + stepTime;
			}
			if (!(Time.time <= endTime))
			{
				end();
			}
		}
	}

	public virtual void end()
	{
		if (started)
		{
			if (magicType == MagicEffectType.Slow)
			{
				unitMain.stopSlow();
			}
			started = false;
		}
	}

	private void applyMagic()
	{
	}
}
