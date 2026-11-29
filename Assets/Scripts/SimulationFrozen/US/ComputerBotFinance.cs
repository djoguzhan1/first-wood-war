using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class ComputerBotFinance : ComputerBot
{
	public VillageMain currentVillage;

	public int cost;

	public virtual int GetDecisionPrior()
	{
		int result = 0;
		int num = 0;
		int num2 = 0;
		collectVillages();
		if (myVillages.Length > 0)
		{
			VillageMain villageMain = null;
			int num3 = 0;
			for (num = 0; num < myVillages.Length; num++)
			{
				if (myVillages[num].level <= num3 || (myVillages[num].level >= myVillages[num].maxUpgrade && myVillages[num].maxUpgrade != 0) || !myVillages[num].canUpgrade)
				{
					continue;
				}
				villageMain = myVillages[num];
				cost = myVillages[num].getUpgradeCost();
				result = UnityEngine.Random.Range(70, 95);
				currentVillage = villageMain;
				if (!(villageMain != null) || RuntimeServices.EqualityOperator(myVillages, 0))
				{
					continue;
				}
				BuildingPlace[] buildingPlaces = villageMain.buildingPlaces;
				if (RuntimeServices.EqualityOperator(buildingPlaces, null) || buildingPlaces.Length <= 0)
				{
					continue;
				}
				foreach (BuildingPlace buildingPlace in buildingPlaces)
				{
					if (buildingPlace.playerId == playerId && !buildingPlace.canBuild(playerId))
					{
						result = UnityEngine.Random.Range(85, 95);
					}
				}
			}
		}
		return result;
	}

	public virtual bool DoDecision()
	{
		if (!(currentVillage != null) || currentVillage.playerId != playerId)
		{
			goto IL_0070;
		}
		int result;
		if (currentVillage.upgradeVillage())
		{
			result = 1;
		}
		else
		{
			if (currentVillage.level < currentVillage.maxUpgrade || currentVillage.maxUpgrade <= 0)
			{
				goto IL_0070;
			}
			result = 1;
		}
		goto IL_0071;
		IL_0071:
		return (byte)result != 0;
		IL_0070:
		result = 0;
		goto IL_0071;
	}
}
