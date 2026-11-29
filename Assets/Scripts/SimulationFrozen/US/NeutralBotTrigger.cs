using System;
using UnityEngine;

[Serializable]
public class NeutralBotTrigger : MonoBehaviourExt
{
	public NeutralBot.TriggerType triggerName;

	public NeutralBot bot;

	public LayerMask mask;

	public float checkRadius;

	private bool triggered;

	public NeutralBotTrigger()
	{
		triggerName = NeutralBot.TriggerType.None;
		checkRadius = 5f;
	}

	public virtual void Update()
	{
		if (checkRadius != 0f && !triggered && Physics.CheckSphere(transform.position, checkRadius, mask))
		{
			OnTrigger();
		}
	}

	public virtual void OnTrigger()
	{
		if (triggered)
		{
			return;
		}
		triggered = true;
		if (!(bot != null))
		{
			return;
		}
		Collider[] array = Physics.OverlapSphere(transform.position, checkRadius, mask);
		UnitMain unitMain = null;
		if (triggerName != NeutralBot.TriggerType.None)
		{
			int i = 0;
			Collider[] array2 = array;
			for (int length = array2.Length; i < length; i++)
			{
				unitMain = ((UnitMain)array2[i].GetComponent(typeof(UnitMain))) as UnitMain;
				if (unitMain != null && unitMain.unit.envNeutral)
				{
					triggered = false;
					return;
				}
				if (unitMain != null && !unitMain.destroing)
				{
					bot.OnUnitEnter(triggerName, unitMain.unit);
					unitMain.destroy(withBonus: false);
					break;
				}
			}
			triggered = false;
			return;
		}
		int j = 0;
		Collider[] array3 = array;
		for (int length2 = array3.Length; j < length2; j++)
		{
			unitMain = ((UnitMain)array3[j].GetComponent(typeof(UnitMain))) as UnitMain;
			if (unitMain != null && unitMain.unit.envNeutral)
			{
				return;
			}
		}
		bot.OnTrigger();
	}
}
