using System;
using System.Collections;
using Boo.Lang;
using UnityEngine;

[Serializable]
public sealed class FwwBooCallable : ICallable
{
	private readonly Delegate _del;
	public FwwBooCallable(Delegate del) { _del = del; }
	public object Call(object[] args) { return _del != null ? _del.DynamicInvoke(args) : null; }
}

[Serializable]
public class IgnoreTime : MonoBehaviourExt
{
	private float startTime;
	private float lastTime;

	public virtual float realTimeDelta
	{
		get { return Time.realtimeSinceStartup - startTime; }
		set { }
	}

	public virtual void resetRealTimeDelta()
	{
		startTime = Time.realtimeSinceStartup;
	}

	public virtual IEnumerator WaitForSecondsIgnore(float time)
	{
		float s = Time.realtimeSinceStartup;
		float e = s + time;
		while (s < e)
		{
			s = Time.realtimeSinceStartup;
			yield return 0;
		}
	}

	public virtual IEnumerator InvokeIgnore(Action method, float time)
	{
		yield return StartCoroutine(WaitForSecondsIgnore(time));
		if (method != null) method();
	}

	public virtual IEnumerator InvokeIgnore(ICallable method, float time)
	{
		yield return StartCoroutine(WaitForSecondsIgnore(time));
		if (method != null) method.Call(new object[0]);
	}
}
