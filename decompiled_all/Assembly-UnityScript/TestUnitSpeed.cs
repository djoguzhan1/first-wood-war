using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class TestUnitSpeed : MonoBehaviour
{
	public float currentSpeed;

	public float speedFrom;

	public float speedTo;

	public float skillSpeedValue;

	public float skillSpeedSlowValue;

	public float lifesMax;

	public float lifes;

	public TestUnitSpeed()
	{
		skillSpeedValue = 20f;
		skillSpeedSlowValue = 50f;
		lifesMax = 100f;
		lifes = 100f;
	}

	public virtual void OnEnable()
	{
		Update();
	}

	public virtual void Update()
	{
		currentSpeed = UnityEngine.Random.Range(speedFrom, speedTo);
		currentSpeed = getValue(skillSpeedValue, currentSpeed, SkillType.Plus);
		float num = currentSpeed;
		float num2 = num * getLifesProc() / 100f;
		float num3 = num - num2;
		if (!(num3 <= 0f))
		{
			float num4 = getValue(skillSpeedSlowValue, num3, SkillType.Minus);
			currentSpeed = num2 + (num3 - num4);
		}
		else
		{
			currentSpeed = num2;
		}
	}

	public virtual float getLifesProc()
	{
		return (lifesMax != 0f) ? (lifes * 100f / lifesMax) : 0f;
	}

	public virtual int getValue(float value, float val, SkillType skillType)
	{
		float num = Mathf.CeilToInt(val / 100f * value);
		return (skillType != SkillType.Minus) ? ((int)(val + num)) : ((int)(val - num));
	}

	public virtual void Main()
	{
	}
}
