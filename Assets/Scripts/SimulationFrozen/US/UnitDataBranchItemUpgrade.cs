using System;

[Serializable]
public class UnitDataBranchItemUpgrade
{
	public int count;

	public PlayerResources[] cost;

	public UnitDataNode[] nodes;

	public bool[] can;

	public virtual bool canUpgrade(int index)
	{
		return count >= index && can[index];
	}
}
