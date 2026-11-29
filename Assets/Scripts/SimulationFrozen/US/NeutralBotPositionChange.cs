using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class NeutralBotPositionChange : MonoBehaviourExt
{
	public UITweener.Method easeType;

	public UITweener.Style style;

	public float duration;

	public Vector3 startPosition;

	public Vector3 endPosition;

	public Quaternion startRotation;

	public Quaternion endRotation;

	public NeutralBotPositionChange()
	{
		easeType = UITweener.Method.EaseInOut;
		style = UITweener.Style.PingPong;
		duration = 10f;
		startPosition = Vector3.zero;
		endPosition = Vector3.zero;
		startRotation = Quaternion.identity;
		endRotation = Quaternion.identity;
	}

	public virtual void OnEnable()
	{
		if (gameObject.isStatic)
		{
			gameObject.isStatic = false;
		}
		if (Application.isPlaying)
		{
			transform.localPosition = startPosition;
			transform.localRotation = startRotation;
			TweenPosition tweenPosition = TweenPosition.Begin(gameObject, duration, endPosition, easeType);
			tweenPosition.style = style;
			tweenPosition = null;
			TweenRotation tweenRotation = TweenRotation.Begin(gameObject, duration, endRotation, easeType);
			tweenRotation.style = style;
			tweenRotation = null;
		}
	}

	public virtual void Main()
	{
	}
}
