using System;

[Serializable]
public class ComputerBotStart
{
	public PlayerResources resources;

	public bool armyDefaultCanBuild;

	public StorageUnit[] army;

	public ComputerBotStart(ComputerBotStart inst)
	{
		armyDefaultCanBuild = true;
		resources = new PlayerResources(inst.resources);
		armyDefaultCanBuild = inst.armyDefaultCanBuild;
		army = inst.army;
	}

	public virtual StorageUnit[] getUnits()
	{
		return armyDefaultCanBuild ? GlobalUnitList.getAllUnits() : army;
	}
}
