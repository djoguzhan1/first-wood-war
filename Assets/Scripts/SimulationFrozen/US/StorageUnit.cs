using System;
using UnityEngine;

[Serializable]
public class StorageUnit
{
	public int branch;

	public int level;

	public UnitDataBranchType type;

	public StorageUnit(BuildingUnit unitInfo)
	{
		branch = unitInfo.branch;
		level = unitInfo.level;
		type = UnitDataBranchType.Unit;
	}

	public StorageUnit(int branch, int level, int type)
	{
		this.branch = branch;
		this.level = level;
		this.type = convertType(type);
	}

	public StorageUnit(int branch, int level, UnitDataBranchType type)
	{
		this.branch = branch;
		this.level = level;
		this.type = type;
	}

	public StorageUnit(Vector3 vec)
	{
		branch = (int)vec.x;
		level = (int)vec.y;
		type = convertType(Mathf.RoundToInt(vec.z));
	}

	public virtual Vector3 ToVector3()
	{
		return new Vector3(branch, level, convertType(type));
	}

	private UnitDataBranchType convertType(int value)
	{
		UnitDataBranchType result = UnitDataBranchType.Any;
		switch (value)
		{
		case 0:
			result = UnitDataBranchType.Any;
			break;
		case 1:
			result = UnitDataBranchType.Unit;
			break;
		case 2:
			result = UnitDataBranchType.Tower;
			break;
		case 3:
			result = UnitDataBranchType.Magic;
			break;
		}
		return result;
	}

	private int convertType(UnitDataBranchType value)
	{
		int result = 0;
		switch (value)
		{
		case UnitDataBranchType.Any:
			result = 0;
			break;
		case UnitDataBranchType.Unit:
			result = 1;
			break;
		case UnitDataBranchType.Tower:
			result = 2;
			break;
		case UnitDataBranchType.Magic:
			result = 3;
			break;
		}
		return result;
	}
}
