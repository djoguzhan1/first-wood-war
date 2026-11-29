using System;

[Serializable]
public class BuildingUnitSpecial
{
	[Serializable]
	public enum ValueType
	{
		AsDefined,
		Percent
	}

	[Serializable]
	public enum HitType
	{
		OnKill,
		OnHit
	}

	[Serializable]
	public enum UnitFilter
	{
		None,
		Branch,
		BranchAndLevel
	}

	[Serializable]
	public enum Type
	{
		Block,
		Hit,
		Healing,
		HealingFriends,
		Teleport,
		CreateUnit,
		Capture,
		BlockCapture,
		Rage,
		Resources,
		Freeze,
		AuraSpeed,
		AuraDamage,
		AuraShield
	}

	public bool specialEffectBlock;

	public SpecialItemConfig[] list;

	public SpecialItemConfig[] canBuyList;

	public BuildingUnitSpecial(BuildingUnitSpecial @params)
	{
		specialEffectBlock = @params.specialEffectBlock;
		list = @params.list;
		canBuyList = @params.canBuyList;
	}
}
