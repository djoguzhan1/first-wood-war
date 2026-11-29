using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class ComputerBotTrebuchet : ComputerBot
{
	public float timeout;

	public int[] current;

	public int[] limits;

	public virtual void Awake()
	{
		current = new int[3];
		limits = new int[3];
		limits[0] = 0;
		if (NetworkSolutionView.skirmishMode)
		{
			limits[1] = UnityEngine.Random.Range(0, 10);
			limits[2] = UnityEngine.Random.Range(0, 10);
		}
		else
		{
			limits[1] = UnityEngine.Random.Range(5, 10);
			limits[2] = UnityEngine.Random.Range(5, 10);
		}
	}

	public virtual int GetDecisionPrior()
	{
		return 100;
	}

	public virtual bool DoDecision()
	{
		int result;
		if (!(timeout <= Time.time))
		{
			result = 0;
		}
		else if (!playerMain.trebuchetIconReloaded)
		{
			result = 0;
		}
		else
		{
			UnitMain unitMain = null;
			BuildingMain buildingMain = null;
			Vector3 zero = Vector3.zero;
			List<Vector3> list = new List<Vector3>();
			int num = 0;
			int num2 = 0;
			num2 = enemyUnits.Count;
			for (num = 0; num < num2; num++)
			{
				unitMain = enemyUnits[num];
				if (unitMain != null && unitMain != null && unitMain.unitMover.state == UnitMover.UnitMoverState.Attack && ((unitMain.worker && unitMain.workerVillage != null && unitMain.workerVillage.getWorkerCurrentWood(unitMain) <= 10f) || !unitMain.worker) && Physics.CheckSphere(unitMain.transform.position, 10f, App.getTrebuchetPlaceLayer(bitMask: true)))
				{
					list.Add(unitMain.transform.position);
				}
			}
			num2 = enemyTowers.Count;
			for (num = 0; num < num2; num++)
			{
				buildingMain = enemyTowers[num];
				if (buildingMain != null && Physics.CheckSphere(buildingMain.transform.position, 2f, App.getTrebuchetPlaceLayer(bitMask: true)))
				{
					list.Add(buildingMain.transform.position);
				}
			}
			if (list.Count > 0)
			{
				zero = list[UnityEngine.Random.Range(0, list.Count)];
				if (difficulty == 0)
				{
					fire(zero, 1);
					result = 1;
				}
				else
				{
					if (difficulty == 1)
					{
						limits[2] = 0;
					}
					int num3 = UnityEngine.Random.Range(0, 3);
					current[num3]++;
					if (current[num3] > limits[num3])
					{
						num3 = 0;
					}
					fire(zero, num3 + 1);
					result = 1;
				}
			}
			else
			{
				result = 0;
			}
		}
		return (byte)result != 0;
	}

	private void fire(Vector3 target, int trebuchetSlotIndex)
	{
		playerMain.fireTrebuchetWorld(target, trebuchetSlotIndex);
	}
}
