using System;
using UnityEngine;

[Serializable]
public class UnitDataNode : LocalizationSystem
{
	public UnitDataNode[] previousNodes;

	public UnitDataNode[] nextNodes;

	public virtual UnitDataBranchItem[] getNextNodes()
	{
		UnitDataBranchItem[] array = new UnitDataBranchItem[nextNodes.Length];
		int num = 0;
		int i = 0;
		UnitDataNode[] array2 = nextNodes;
		for (int length = array2.Length; i < length; i++)
		{
			UnitDataBranchItem unitDataBranchItem = null;
			UnitDataBranch unitDataBranch = array2[i] as UnitDataBranch;
			if ((bool)unitDataBranch)
			{
				Component[] array3 = unitDataBranch.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true) as Component[];
				unitDataBranchItem = array3[0] as UnitDataBranchItem;
			}
			else
			{
				unitDataBranchItem = array2[i] as UnitDataBranchItem;
			}
			array[num] = unitDataBranchItem;
			num++;
		}
		return array;
	}

	public virtual UnitDataBranchItem getPreviousNode()
	{
		int num = 0;
		int num2 = 0;
		UnitDataBranchItem unitDataBranchItem = null;
		num2 = 0;
		object result;
		while (true)
		{
			if (num2 < previousNodes.Length)
			{
				if (previousNodes[num2] != null)
				{
					unitDataBranchItem = previousNodes[num2] as UnitDataBranchItem;
					result = unitDataBranchItem;
					break;
				}
				num2++;
				continue;
			}
			result = null;
			break;
		}
		return (UnitDataBranchItem)result;
	}

	public virtual float getPreviousPosition()
	{
		int num = 0;
		int num2 = 0;
		UnitDataBranchItem unitDataBranchItem = null;
		for (num2 = 0; num2 < previousNodes.Length; num2++)
		{
			if ((bool)previousNodes[num2])
			{
				unitDataBranchItem = previousNodes[num2] as UnitDataBranchItem;
				num++;
			}
		}
		return (num != 1 || !unitDataBranchItem) ? (-3f) : unitDataBranchItem.transform.localPosition.x;
	}

	public virtual void connect(UnitDataNode node)
	{
		nextNodes = connectWith(nextNodes, node) as UnitDataNode[];
		if ((bool)node)
		{
			node.previousNodes = connectWith(node.previousNodes, this) as UnitDataNode[];
		}
	}

	public virtual Vector3 connectIsInner(int id, float size)
	{
		int num = 0;
		int num2 = 0;
		UnitDataBranchItem unitDataBranchItem = null;
		for (num2 = 0; num2 < previousNodes.Length; num2++)
		{
			if ((bool)previousNodes[num2])
			{
				unitDataBranchItem = (UnitDataBranchItem)previousNodes[num2];
				num++;
			}
		}
		Vector3 result;
		if (num == 1 && (bool)unitDataBranchItem)
		{
			int num3 = unitDataBranchItem.unitDataBranch.unitDataMain.countBranches(transform.parent);
			result = new Vector3(0f, 0f, (float)(id * num3) * size) - new Vector3(0f, 0f, size);
		}
		else
		{
			result = Vector3.zero;
		}
		return result;
	}

	private UnitDataNode[] connectWith(UnitDataNode[] source, UnitDataNode node)
	{
		int num = 0;
		int num2 = 0;
		for (num2 = 0; num2 < source.Length; num2++)
		{
			if ((bool)source[num2] && source[num2] != node)
			{
				num++;
			}
		}
		if ((bool)node)
		{
			num++;
		}
		UnitDataNode[] array = new UnitDataNode[num];
		num = 0;
		for (num2 = 0; num2 < source.Length; num2++)
		{
			if ((bool)source[num2] && source[num2] != node)
			{
				array.SetValue(source[num2], num);
				num++;
			}
		}
		if ((bool)node)
		{
			array.SetValue(node, num);
		}
		return array;
	}
}
