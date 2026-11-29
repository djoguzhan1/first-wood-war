using System;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class ComputerBotDecision
{
	public ComputerBotArmy.Type type;

	public string cmd;

	public int index;

	public int prior;

	public int cost;

	public float time;

	public float timeout;

	public PlayerResources resources;

	public ICallable @event;

	public Component firstVar;

	public int secondVar;

	public int unitGroup;

	public StorageUnit unitObject;

	public UnitDataBranchItem unitBranch;

	public int upgradeUnitIndex;

	public int buttonIndex;

	public virtual bool canDo()
	{
		return (resources.wood >= cost) ? true : false;
	}
}
