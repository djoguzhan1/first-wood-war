using System;
using System.Collections;
using UnityEngine;

public class IgnoreTime : MonoBehaviourExt
{
	private float startTime;

	private float lastTime;

	public float realTimeDelta
	{
		get
		{
			return Time.realtimeSinceStartup - startTime;
		}
		set
		{
		}
	}

	public void resetRealTimeDelta()
	{
		startTime = Time.realtimeSinceStartup;
	}

	public IEnumerator WaitForSecondsIgnore(float time)
	{
		float startTime = Time.realtimeSinceStartup;
		float endTime = Time.realtimeSinceStartup + time;
		while (startTime < endTime)
		{
			startTime = Time.realtimeSinceStartup;
			yield return 0;
		}
	}

	public IEnumerator InvokeIgnore(Action method, float time)
	{
		yield return StartCoroutine(WaitForSecondsIgnore(time));
		method();
	}
}
