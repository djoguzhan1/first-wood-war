using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class Transition : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024autoStopYield_00241874 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal float _0024duration_00241875;

			internal Transition _0024self__00241876;

			public _0024(float duration, Transition self_)
			{
				_0024duration_00241875 = duration;
				_0024self__00241876 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241876.StartCoroutine_Auto(_0024self__00241876.WaitForSecondsIgnore(_0024duration_00241875 / 2f))) ? 1 : 0);
					break;
				case 2:
					if (!RuntimeServices.EqualityOperator(@event, null))
					{
						@event.Call(new object[0]);
					}
					@event = null;
					result = (Yield(3, _0024self__00241876.StartCoroutine_Auto(_0024self__00241876.WaitForSecondsIgnore(_0024duration_00241875 / 2f))) ? 1 : 0);
					break;
				case 3:
					stop();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024duration_00241877;

		internal Transition _0024self__00241878;

		public _0024autoStopYield_00241874(float duration, Transition self_)
		{
			_0024duration_00241877 = duration;
			_0024self__00241878 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024duration_00241877, _0024self__00241878);
		}
	}

	[NonSerialized]
	private static bool stateActive;

	[NonSerialized]
	private static GameObject transitionGO;

	[NonSerialized]
	private static Transition _transition;

	[NonSerialized]
	private static ParticleSystem ps;

	[NonSerialized]
	private static ParticleSystem.Particle[] points;

	[NonSerialized]
	private static bool started;

	[NonSerialized]
	private static float timer;

	[NonSerialized]
	private static float duration;

	[NonSerialized]
	private static bool timerForward = true;

	[NonSerialized]
	public static ICallable @event;

	public virtual void Start()
	{
		_transition = this;
	}

	public static bool play(TransitionStyle style, float duration)
	{
		return play(style, duration, autoDestruct: false);
	}

	public static bool play(TransitionStyle style, float duration, bool autoDestruct)
	{
		Time.timeScale = 1f;
		int result;
		if (stateActive)
		{
			result = 0;
		}
		else
		{
			stateActive = true;
			transitionGO = (GameObject)UnityEngine.Object.Instantiate(Resources.Load("Transition/" + style.ToString()) as GameObject, Vector3.zero, Quaternion.identity);
			ParticleSystem particleSystem = ((ParticleSystem)transitionGO.GetComponentInChildren(typeof(ParticleSystem))) as ParticleSystem;
			if (particleSystem != null)
			{
				ps = particleSystem;
				ps.Play();
				ps.startLifetime = duration;
			}
			if (autoDestruct)
			{
				autoStop(duration);
			}
			result = 1;
		}
		return (byte)result != 0;
	}

	private static void autoStop(float duration)
	{
		_transition.StartCoroutine(_transition.autoStopYield(duration));
	}

	public virtual IEnumerator autoStopYield(float duration)
	{
		return new _0024autoStopYield_00241874(duration, this).GetEnumerator();
	}

	public static void stop()
	{
		if (stateActive)
		{
			stateActive = false;
			started = false;
			if ((bool)transitionGO)
			{
				UnityEngine.Object.Destroy(transitionGO, 1f);
			}
			Time.timeScale = App.currentGameSpeed;
		}
	}
}
