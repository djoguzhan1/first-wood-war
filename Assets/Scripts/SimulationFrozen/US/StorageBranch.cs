using System;
using UnityEngine;

[Serializable]
[AddComponentMenu("Storage/Branch")]
public class StorageBranch : MonoBehaviour
{
	public UnitDataBranchItem branchItem;

	public virtual void setValue(UnitDataBranchItem stBranch)
	{
		branchItem = stBranch;
	}

	public virtual void Main()
	{
	}
}
