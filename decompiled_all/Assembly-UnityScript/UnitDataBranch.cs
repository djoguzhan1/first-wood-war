using System;
using UnityEngine;

[Serializable]
public class UnitDataBranch : UnitDataNode
{
	public int id;

	public int localId;

	public UnitDataMain unitDataMain;

	public bool visible;

	public int[] unitCount;

	public int maxBranchLifes;

	public int maxBranchDamage;

	public int maxBranchSpeed;

	public int maxBranchRange;

	public int maxUnitCount;

	public string branchTitle;

	public UnitDataBranchType type;

	private Vector2 platformSize;

	private Vector2 platformPadding;

	public bool innerBranch;

	public UnitDataBranch()
	{
		visible = true;
		unitCount = new int[5];
		branchTitle = string.Empty;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoad += OnLoad;
		GlobalEventsExt.OnLevelEnd += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoad;
		GlobalEventsExt.OnLevelEnd -= OnLoad;
	}

	public virtual void OnLoad()
	{
		unitCount = new int[5];
	}

	public virtual void refreshPosition()
	{
		if (!Application.isPlaying)
		{
			int num = 0;
			if (type == UnitDataBranchType.Unit)
			{
				platformSize = unitDataMain.platformSizeUnits;
				platformPadding = unitDataMain.platformPaddingUnits;
				num = 0;
			}
			if (type == UnitDataBranchType.Tower)
			{
				platformSize = unitDataMain.platformSizeTowers;
				platformPadding = unitDataMain.platformPaddingTowers;
				num = 1;
			}
			if (type == UnitDataBranchType.Magic)
			{
				platformSize = unitDataMain.platformSizeMagic;
				platformPadding = unitDataMain.platformPaddingMagic;
				num = 2;
			}
			float num2 = platformSize.y + platformPadding.y;
			float x = platformPadding.x;
			Vector3 vector = connectIsInner(localId, platformSize.y / 3f);
			if (vector != Vector3.zero)
			{
				innerBranch = true;
				transform.localPosition = vector + new Vector3(2f, 0f, 0f);
			}
			else
			{
				innerBranch = false;
				transform.position = new Vector3(0f, x * (float)num, num2 * (float)localId);
			}
		}
	}

	public virtual UnitDataBranchItem getFirstItem()
	{
		UnitDataBranchItem result = null;
		int num = 0;
		Component[] componentsInChildren = GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true);
		int length = componentsInChildren.Length;
		if (num < length)
		{
			result = (UnitDataBranchItem)componentsInChildren[num];
		}
		return result;
	}

	public virtual UnitDataBranchItem getLastItem()
	{
		UnitDataBranchItem result = null;
		int i = 0;
		Component[] componentsInChildren = GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			if (((UnitDataBranchItem)componentsInChildren[i]).transform.parent == transform)
			{
				result = (UnitDataBranchItem)componentsInChildren[i];
			}
		}
		return result;
	}

	private Color32 getColor()
	{
		return (type == UnitDataBranchType.Unit) ? new Color32(170, 0, 0, 50) : ((type == UnitDataBranchType.Tower) ? new Color32(0, 170, 170, 50) : ((type != UnitDataBranchType.Magic) ? new Color32(0, 0, 0, byte.MaxValue) : new Color32(170, 0, 170, 50)));
	}
}
