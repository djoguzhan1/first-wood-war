using System;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class PreviewCamera : IgnoreTime
{
	public Transform[] points;

	[NonSerialized]
	public static PreviewCamera instance;

	private bool started;

	private float timer;

	private Transform moveTr;

	private ICallable callback;

	public virtual void Awake()
	{
		instance = this;
	}

	public virtual void stop()
	{
		started = false;
		if (!RuntimeServices.EqualityOperator(callback, null))
		{
			callback.Call(new object[0]);
		}
	}

	public virtual void play(Transform moveTr, ICallable callback)
	{
		timer = 0f;
		this.moveTr = moveTr;
		resetRealTimeDelta();
		this.callback = callback;
		started = true;
	}

	public virtual void Update()
	{
		if (started && !(moveTr == null))
		{
			Time.timeScale = 0f;
			Vector3 position = moveTr.position;
			moveTr.position = Spline.InterpConstantSpeed(points, timer, EasingType.Sine);
			moveTr.rotation = Spline.GetCurrentRotation(points);
			GlobalEventsExt.OnCameraRotationEvent();
			timer = realTimeDelta / 20f;
			if (!(timer < 1f))
			{
				stop();
			}
		}
	}
}
