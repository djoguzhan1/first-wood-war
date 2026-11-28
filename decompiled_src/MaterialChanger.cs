using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class MaterialChanger : MonoBehaviourExt
{
	public bool includeParticles;

	public Animation[] animations;

	public MaterialChange[] items;

	public BuildingMain[] buildingMains;

	public UnitMain[] unitMains;

	public VillageEventTrigger[] villageEventTriggers;

	public NavMeshObstacle[] obstacles;

	public TurretGate turretGate;

	public virtual TurretGate getTurretGate()
	{
		return turretGate;
	}

	public virtual UnitMain getOneUnitMain()
	{
		return (RuntimeServices.EqualityOperator(unitMains, null) || unitMains.Length <= 0) ? null : unitMains[0];
	}

	public virtual void destroyObstacles()
	{
		if (!(obstacles == null))
		{
			int i = 0;
			NavMeshObstacle[] array = obstacles;
			for (int length = array.Length; i < length; i++)
			{
				array[i].radius = 0f;
				array[i].height = 0f;
				array[i].enabled = false;
			}
		}
	}

	public virtual void initUnits(int playerId, TurretInfo turretInfo)
	{
		if (!(unitMains == null))
		{
			int i = 0;
			UnitMain[] array = unitMains;
			for (int length = array.Length; i < length; i++)
			{
				array[i].playerId = playerId;
				array[i].onUnitInit(turretInfo);
			}
		}
	}

	public virtual void onCatch(int playerId)
	{
		if (!(villageEventTriggers == null))
		{
			int i = 0;
			VillageEventTrigger[] array = villageEventTriggers;
			for (int length = array.Length; i < length; i++)
			{
				array[i].onCatch(playerId);
			}
		}
	}

	public virtual void catchBuilding(int playerId)
	{
		if (!(buildingMains == null))
		{
			int i = 0;
			BuildingMain[] array = buildingMains;
			for (int length = array.Length; i < length; i++)
			{
				array[i].catchBuilding(playerId);
			}
		}
	}

	public virtual void changeUnit(int playerId)
	{
		if (!(items == null))
		{
			Material material = Resources.Load(Players.getMaterialUnit(playerId)) as Material;
			int i = 0;
			MaterialChange[] array = items;
			for (int length = array.Length; i < length; i++)
			{
				array[i].setMaterial(material);
			}
			material = null;
		}
	}

	public virtual void change(int playerId)
	{
		if (!(items == null))
		{
			Material material = Resources.Load(Players.getMaterialBuilding(playerId)) as Material;
			int i = 0;
			MaterialChange[] array = items;
			for (int length = array.Length; i < length; i++)
			{
				array[i].setMaterial(material);
			}
			material = null;
		}
	}

	public virtual void Main()
	{
	}
}
