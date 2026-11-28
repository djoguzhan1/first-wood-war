using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class PathPoint : MonoBehaviourExt
{
	public float botPointK;

	public bool waitForGroup;

	public int prevPointSize;

	public int nextPointSize;

	public Transform[] nextPoint;

	public Transform[] prevPoint;

	public Transform switcher;

	public Transform village;

	public Transform bot;

	public int id;

	public bool neutral;

	public string group;

	public float waitFrom;

	public float waitTo;

	public bool drawDotOnMinimap;

	public bool switchOrdered;

	public bool switchTeleport;

	public string setUnitTag;

	public int switcherPlayerId;

	public bool switchVillage;

	public Transform villageSwitcher;

	public bool switchNPC;

	public Transform npcSwitcher;

	public bool needToReverse;

	private int lastSwitchOrderIndex;

	public bool refreshReverse;

	public bool reverse;

	public bool wayPointsCheckedPlayer1;

	public bool wayPointsCheckedPlayer2;

	public bool insEdit;

	public PathPoint()
	{
		group = string.Empty;
		drawDotOnMinimap = true;
		setUnitTag = string.Empty;
	}

	public virtual bool wayPointChecked(int playerId)
	{
		return (playerId == 1 && wayPointsCheckedPlayer1) || ((playerId == 2 && wayPointsCheckedPlayer2) ? true : false);
	}

	public virtual void Awake()
	{
		if (switcher != null)
		{
			PathSwitcher pathSwitcher = ((PathSwitcher)switcher.GetComponent(typeof(PathSwitcher))) as PathSwitcher;
			if (pathSwitcher != null)
			{
				switcherPlayerId = pathSwitcher.playerId;
			}
		}
	}

	public virtual PathPoint getNextPathPoint(int wayIndex, bool reverse)
	{
		object result;
		if (reverse)
		{
			if (prevPoint.Length <= wayIndex)
			{
				wayIndex = prevPoint.Length - 1;
			}
			result = ((prevPoint.Length != 0) ? (((PathPoint)prevPoint[wayIndex].GetComponent(typeof(PathPoint))) as PathPoint) : null);
		}
		else
		{
			if (nextPoint.Length <= wayIndex)
			{
				wayIndex = nextPoint.Length - 1;
			}
			result = ((nextPoint.Length != 0) ? (((PathPoint)nextPoint[wayIndex].GetComponent(typeof(PathPoint))) as PathPoint) : null);
		}
		return (PathPoint)result;
	}

	public virtual void catchPoint(int playerId, bool reverse, Transform currentPointTr, Transform prevPointTr)
	{
	}

	public virtual int getSwitcherBotValue(int maxIndex)
	{
		int num = 0;
		int num2 = -1;
		refreshReverse = false;
		int result;
		if (switcher == null)
		{
			if (switchNPC && npcSwitcher != null)
			{
				NeutralBotSwitcher neutralBotSwitcher = ((NeutralBotSwitcher)npcSwitcher.GetComponent(typeof(NeutralBotSwitcher))) as NeutralBotSwitcher;
				if (neutralBotSwitcher != null)
				{
					num2 = neutralBotSwitcher.getValue(maxIndex);
				}
			}
			if (switchVillage && villageSwitcher != null)
			{
				VillageMain villageMain = ((VillageMain)villageSwitcher.GetComponent(typeof(VillageMain))) as VillageMain;
				if (villageMain != null && villageMain.playerId != 0)
				{
					refreshReverse = true;
					reverse = villageMain.playerMain.reverse;
					num = 0;
					num2 = num;
					result = num2;
					goto IL_0216;
				}
			}
			if (switchOrdered)
			{
				maxIndex = nextPoint.Length + prevPoint.Length;
				lastSwitchOrderIndex++;
				if (lastSwitchOrderIndex >= maxIndex)
				{
					lastSwitchOrderIndex = 0;
				}
				num2 = lastSwitchOrderIndex;
			}
			result = ((num2 < 0) ? UnityEngine.Random.Range(0, maxIndex) : num2);
		}
		else
		{
			PathSwitcher pathSwitcher = ((PathSwitcher)switcher.GetComponent(typeof(PathSwitcher))) as PathSwitcher;
			int num3 = 0;
			if (pathSwitcher.disabled)
			{
				result = pathSwitcher.switcherValue;
			}
			else
			{
				int num4 = 0;
				int i = 0;
				int[] switcherPathsPrior = pathSwitcher.switcherPathsPrior;
				for (int length = switcherPathsPrior.Length; i < length; i++)
				{
					num4 += switcherPathsPrior[i];
				}
				int num5 = UnityEngine.Random.Range(0, num4 + 1);
				int num6 = 0;
				num3 = 0;
				while (true)
				{
					if (num3 < pathSwitcher.switcherPathsPrior.Length)
					{
						num6 += pathSwitcher.switcherPathsPrior[num3];
						if (num6 >= num5)
						{
							result = num3;
							break;
						}
						num3++;
						continue;
					}
					result = UnityEngine.Random.Range(0, maxIndex);
					break;
				}
			}
		}
		goto IL_0216;
		IL_0216:
		return result;
	}

	public virtual int getSwitcherValue(int maxIndex)
	{
		int result;
		if (switchNPC && npcSwitcher != null)
		{
			NeutralBotSwitcher neutralBotSwitcher = ((NeutralBotSwitcher)npcSwitcher.GetComponent(typeof(NeutralBotSwitcher))) as NeutralBotSwitcher;
			if (neutralBotSwitcher != null)
			{
				result = neutralBotSwitcher.getValue(maxIndex);
				goto IL_00a6;
			}
		}
		if (!switcher)
		{
			result = UnityEngine.Random.Range(0, maxIndex);
		}
		else
		{
			int num = 0;
			PathSwitcher pathSwitcher = ((PathSwitcher)switcher.GetComponent(typeof(PathSwitcher))) as PathSwitcher;
			if ((bool)pathSwitcher)
			{
				num = pathSwitcher.switcherValue;
			}
			result = num;
		}
		goto IL_00a6;
		IL_00a6:
		return result;
	}

	public virtual void Main()
	{
	}
}
