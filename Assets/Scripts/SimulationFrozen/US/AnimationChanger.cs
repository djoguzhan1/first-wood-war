using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class AnimationChanger : MonoBehaviourExt
{
	public float changeTime;

	private float nextChangeTime;

	public virtual void Start()
	{
		if (animation != null)
		{
			animation.wrapMode = WrapMode.Loop;
		}
	}

	public virtual void Update()
	{
		if (changeTime <= 0f || !(animation != null) || Time.time <= nextChangeTime)
		{
			return;
		}
		nextChangeTime = Time.time + changeTime;
		int num = UnityEngine.Random.Range(0, animation.GetClipCount());
		string text = null;
		int num2 = 0;
		IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(animation);
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is AnimationState))
			{
				obj = RuntimeServices.Coerce(obj, typeof(AnimationState));
			}
			AnimationState animationState = (AnimationState)obj;
			if (num2 == num)
			{
				text = animationState.name;
				UnityRuntimeServices.Update(enumerator, animationState);
				break;
			}
			num2++;
		}
		animation.CrossFade(text, 0.3f, PlayMode.StopSameLayer);
	}
}
