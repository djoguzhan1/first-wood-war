using System;
using UnityEngine;

[Serializable]
public class NeutralBot : NS
{
	[Serializable]
	public enum TriggerType
	{
		None,
		AddUnitLifes,
		AddUnitSpeed,
		ChangeUnitToBoss,
		UpgradeUnitToNext
	}

	[Serializable]
	public enum Condition
	{
		None,
		OnStart,
		OnceByTime,
		LoopByTime,
		OnTrigger
	}

	public string group;

	public Condition condition;

	public float conditionTime;

	public bool conditionIncludeFirst;

	public float conditionStartTime;

	public int neutralId;

	public bool reInit;

	protected Transform tr;

	protected PathPoints pp;

	protected PlayerMain playerMain;

	private bool inited;

	private float nextCreateTime;

	private bool updateCondition;

	public NeutralBot()
	{
		group = string.Empty;
		condition = Condition.OnStart;
		neutralId = 5;
		reInit = true;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLateLoad += OnLateLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
	}

	public virtual void SetPlayerId(int playerId)
	{
		neutralId = playerId;
		playerMain = Players.getMain(neutralId);
	}

	public virtual void OnTrigger()
	{
		if (condition == Condition.OnTrigger)
		{
			CallCondition();
		}
	}

	public virtual void OnUnitEnter(TriggerType triggerName, BuildingUnit unit)
	{
		if (!unit.envNeutral)
		{
			OnConditionTrigger(triggerName, unit);
		}
	}

	public virtual void OnLateLoad()
	{
		if (!NetworkSolutionView.onlineMode)
		{
			init();
			playerMain = Players.getMain(neutralId);
			if (condition == Condition.OnceByTime)
			{
				Invoke("CallCondition", conditionTime);
			}
			else if (condition == Condition.OnStart)
			{
				CallCondition();
			}
		}
	}

	public virtual void CallCondition()
	{
		if (!NetworkSolutionView.onlineMode)
		{
			OnCondition();
		}
	}

	public virtual void Update()
	{
		if (NetworkSolutionView.onlineMode || !inited || !updateCondition || App.isPaused() || condition != Condition.LoopByTime)
		{
			return;
		}
		if (!(conditionStartTime <= 0f))
		{
			nextCreateTime = Time.time + conditionStartTime;
			conditionStartTime = 0f;
		}
		if (Time.time <= nextCreateTime)
		{
			return;
		}
		bool flag = false;
		if (nextCreateTime == 0f)
		{
			flag = true;
		}
		if (conditionTime != 0f)
		{
			nextCreateTime = Time.time + conditionTime;
			if (!flag || conditionIncludeFirst)
			{
				CallCondition();
			}
		}
	}

	protected virtual void init()
	{
		if (!NetworkSolutionView.onlineMode)
		{
			pp = ((PathPoints)UnityEngine.Object.FindObjectOfType(typeof(PathPoints))) as PathPoints;
			tr = transform;
			if (group == string.Empty)
			{
				group = "PPGroup" + GetInstanceID();
			}
			inited = true;
			updateCondition = true;
			OnRefresh();
			if (reInit)
			{
				reInit = false;
				OnInit();
			}
		}
	}

	protected virtual void OnInit()
	{
	}

	protected virtual void OnRefresh()
	{
	}

	protected virtual void OnCondition()
	{
	}

	protected virtual void OnConditionTrigger(TriggerType triggerName, BuildingUnit unit)
	{
	}

	protected virtual void DrawGizmos()
	{
	}
}
